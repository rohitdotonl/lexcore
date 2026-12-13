"""Editorial regression cases. Score the first result, not any matching sense."""
from collections import defaultdict
import os
import re
from lexcore import LexCore


COMMON = {
    "water": ("noun", "compound|liquid"),
    "book": ("noun", "paper|written|pages"),
    "apple": ("noun", "fruit"),
    "dog": ("noun", "canis|canine"),
    "house": ("noun", "abode|dwelling|residence"),
    "school": ("noun", "education|teaching"),
    "happy": ("adj", "joy|pleasure|well-being|content"),
    "write": ("verb", "letters|literary|words"),
    "quickly": ("adv", "speed|rapid"),
    "light": ("noun", "radiation|vision|visible"),
    "music": ("noun", "sound|auditory"),
    "time": ("noun", "occasion|progression|duration"),
}
CONTEXT = [
    ("bank", "river", "water|river"),
    ("bank", "deposited cash", "financial|money"),
    ("bass", "a freshwater fish", "fish"),
    ("bass", "low voice", "low"),
    ("charge", "a battery", "battery"),
    ("book", "reserve a seat", "reserve"),
]
# Check the part of speech too, especially when two readings share vocabulary.
SENTENCES = [
    ("draft", "I will draft the report.", "verb", "outline|first version"),
    ("fine", "We will fine drivers for speeding.", "verb", "punishment|penalty"),
    ("charge", "The judge will charge him with fraud.", "verb", "accus"),
    ("wound", "The clock fell and caused a wound.", "noun", "injury"),
    ("light", "The light in the suitcase went out.", "noun", "lightbulb|illumination|visible|radiation|vision"),
    ("light", "The suitcase was light enough to lift.", "adj", "weight"),
    ("light", "The lamp was our only source of light.", "noun", "illumination|visible|radiation"),
    ("fine", "He paid a fine for speeding.", "noun", "penalty|punishment"),
    ("spring", "She drank from a mountain spring.", "noun", "water"),
    ("spring", "The flowers bloom in spring.", "noun", "season"),
    ("spring", "The mattress has a broken spring.", "noun", "elastic.*device|elastic mechanical"),
    ("draft", "I sent the first draft of my essay.", "noun", "written work"),
    ("charge", "The judge dismissed the charge.", "noun", "crime|criminal law"),
    ("charge", "There is a service charge on the bill.", "noun", "price|money"),
    ("bow", "He tied a bow in the ribbon.", "noun", "knot|ribbons"),
    ("wound", "The wound healed quickly.", "noun", "injury"),
]
FORMS = dict(went="go", mice="mouse", took="take", feet="foot", geese="goose",
             bought="buy", swam="swim", children="child", wrote="write")
PAIRED_SPELLINGS = [
    ("millimetre", "millimeter"),
    ("moustache", "mustache"),
    ("organiser", "organizer"),
    ("socialisation", "socialization"),
    ("socialise", "socialize"),
    ("sympathise", "sympathize"),
    ("tumour", "tumor"),
    ("unauthorised", "unauthorized"),
    ("utilisation", "utilization"),
    ("vigour", "vigor"),
    ("organise", "organize"),
    ("organisation", "organization"),
    ("realise", "realize"),
    ("recognise", "recognize"),
    ("criticise", "criticize"),
    ("prioritise", "prioritize"),
    ("traveller", "traveler"),
    ("kilometre", "kilometer"),
    ("centimetre", "centimeter"),
    ("flavour", "flavor"),
    ("odour", "odor"),
    ("rumour", "rumor"),
    ("licence", "license"),
    ("apologise", "apologize"),
    ("normalise", "normalize"),
    ("emphasise", "emphasize"),
    ("optimise", "optimize"),
    ("customise", "customize"),
    ("specialise", "specialize"),
    ("neighbourhood", "neighborhood"),
    ("manoeuvre", "maneuver"),
    ("counsellor", "counselor"),
    ("fulfil", "fulfill"),
    ("labelled", "labeled"),
    ("cancelled", "canceled"),
    ("enrolment", "enrollment"),
    ("marvellous", "marvelous"),
    ("sceptical", "skeptical"),
]
IPA = {"dictionary": "dɪk", "free": "i", "happy": "hæ|ha|hɑ"}


def evaluate(engine):
    full = engine.data_profile == "enriched"

    def top(word, context=""):
        groups = engine.lookup(word, context=context, limit=1).get("groups") or []
        if not groups or not groups[0]["senses"]:
            return "", ""
        return groups[0]["pos"], groups[0]["senses"][0]["definition"].casefold()

    for word, (pos, pattern) in COMMON.items():
        actual, gloss = top(word)
        yield "Common words", word, actual == pos and re.search(pattern, gloss), (actual, gloss)
    contexts = list(CONTEXT)
    if full:
        contexts.extend([("lead", "She will lead the team.", "authority"),
                         ("lead", "The lead pipes are old.", "metal element")])
    for word, clue, pattern in contexts:
        _, gloss = top(word, clue)
        yield "Meaning in context", f"{word} ({clue})", re.search(pattern, gloss), gloss
    sentences = list(SENTENCES)
    if full:
        sentences.append(("wound", "She wound the clock.", "verb", "of wind"))
    for word, sentence, expected, pattern in sentences:
        pos, gloss = top(word, sentence)
        yield "Sentence readings", sentence, pos == expected and re.search(pattern, gloss), (pos, gloss)
    forms = dict(FORMS)
    if full:
        forms["teeth"] = "tooth"
    for word, expected in forms.items():
        key = engine.lookup(word).get("key")
        yield "Irregular forms", f"{word} → {expected}", key == expected, key
    if full:
        # Each spelling must return the same regional pair for the first reading.
        for uk, us in PAIRED_SPELLINGS:
            for word in (uk, us):
                rows = engine.lookup(word, limit=1)["regions"]
                actual = {row["region"]: row["spelling"] for row in rows if row["ipa"]}
                yield "Regional spelling and IPA", word, actual == {"UK": uk, "US": us}, actual
    sounds = [(word, "", pattern) for word, pattern in IPA.items()]
    if full:
        sounds.extend([("read", "I read yesterday.", "ɛ"), ("read", "I read daily.", "i"),
                       ("wound", "She wound the clock.", "aʊ"),
                       ("wound", "The wound healed quickly.", "u"),
                       ("took", "", "ʊ|ɵ"), ("book", "", "ʊ|ɵ"), ("time", "", "aɪ")])
    for word, clue, pattern in sounds:
        regions = {r["region"]: r["ipa"] for r in engine.pronounce(word, context=clue)["regions"]}
        for region in ("UK", "US"):
            ipa = regions.get(region, "")
            yield "Pronunciation", f"{clue or word} ({region})", re.search(pattern, ipa), ipa


def report(engine):
    scores = defaultdict(list)
    for group, case, passed, observed in evaluate(engine):
        scores[group].append(bool(passed))
        if not passed:
            print(f"FAIL {case} observed {observed!r}")
    rows = [f"## Content benchmark ({engine.data_profile})", "", "| Category | Passed |", "|---|---:|"]
    for group, results in scores.items():
        rows.append(f"| {group} | {sum(results)}/{len(results)} |")
    print(*rows, sep="\n")
    if path := os.getenv("GITHUB_STEP_SUMMARY"):
        with open(path, "a") as output:
            print(*rows, sep="\n", file=output)
    return bool(scores) and all(all(results) for results in scores.values())


if __name__ == "__main__":
    with LexCore() as engine:
        if not report(engine):
            raise SystemExit("Content regression detected")
