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
FORMS = dict(went="go", mice="mouse", took="take", feet="foot", geese="goose",
             bought="buy", swam="swim", children="child", wrote="write")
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
    forms = dict(FORMS)
    if full:
        forms["teeth"] = "tooth"
    for word, expected in forms.items():
        key = engine.lookup(word).get("key")
        yield "Irregular forms", f"{word} → {expected}", key == expected, key
    sounds = [(word, "", pattern) for word, pattern in IPA.items()]
    if full:
        sounds.extend([("read", "I read yesterday.", "ɛ"), ("read", "I read daily.", "i"),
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
