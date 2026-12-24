"""Link British and American spellings and keep their pronunciations apart."""
import difflib
import re

from .entries import decoded_entries, entry_rows
from .text import keywords, normalized


REGIONAL = {
    "vapour": "vapor",
    "rigour": "rigor",
    "splendour": "splendor",
    "savour": "savor",
    "behaviourally": "behaviorally",
    "colourful": "colorful",
    "humourless": "humorless",
    "labouring": "laboring",
    "woollen": "woolen",
    "skilful": "skillful",
    "skilfully": "skillfully",
    "pyjamas": "pajamas",
    "haemoglobin": "hemoglobin",
    "foetus": "fetus",
    "anaesthetic": "anesthetic",
    "anaesthesia": "anesthesia",
    "leukaemia": "leukemia",
    "encyclopaedia": "encyclopedia",
    "sceptic": "skeptic",
    "sceptically": "skeptically",
    "pretence": "pretense",
    "omelette": "omelet",
    "armoury": "armory",
    "diarrhoea": "diarrhea",
    "meagre": "meager",
    "tranquillity": "tranquility",
    "sulphur": "sulfur",
    "modernise": "modernize",
    "modernisation": "modernization",
    "colourless": "colorless",
    "scepticism": "skepticism",
    "paediatric": "pediatric",
    "paediatrician": "pediatrician",
    "orthopaedic": "orthopedic",
    "oesophagus": "esophagus",
    "labourer": "laborer",
    "ageing": "aging",
    "cosiness": "coziness",
    "cosy": "cozy",
    "harbour": "harbor",
    "neighbourly": "neighborly",
    "yoghurt": "yogurt",
    "plough": "plow",
    "aeroplane": "airplane",
    "colour": "color",
    "favour": "favor",
    "favourite": "favorite",
    "honour": "honor",
    "humour": "humor",
    "labour": "labor",
    "neighbour": "neighbor",
    "behaviour": "behavior",
    "centre": "center",
    "theatre": "theater",
    "metre": "meter",
    "litre": "liter",
    "defence": "defense",
    "offence": "offense",
    "travelling": "traveling",
    "travelled": "traveled",
    "catalogue": "catalog",
    "dialogue": "dialog",
    "anaemia": "anemia",
    "grey": "gray",
    "jewellery": "jewelry",
    "aluminium": "aluminum",
    "programme": "program",
    "tyre": "tire",
    "analyse": "analyze",
    "cheque": "check",
    "chequered": "checkered",
    "millimetre": "millimeter",
    "moustache": "mustache",
    "organiser": "organizer",
    "socialisation": "socialization",
    "socialise": "socialize",
    "sympathise": "sympathize",
    "tumour": "tumor",
    "unauthorised": "unauthorized",
    "utilisation": "utilization",
    "vigour": "vigor",
    "organise": "organize",
    "organisation": "organization",
    "realise": "realize",
    "recognise": "recognize",
    "criticise": "criticize",
    "prioritise": "prioritize",
    "traveller": "traveler",
    "kilometre": "kilometer",
    "centimetre": "centimeter",
    "flavour": "flavor",
    "odour": "odor",
    "rumour": "rumor",
    "licence": "license",
    "apologise": "apologize",
    "normalise": "normalize",
    "emphasise": "emphasize",
    "optimise": "optimize",
    "customise": "customize",
    "specialise": "specialize",
    "neighbourhood": "neighborhood",
    "manoeuvre": "maneuver",
    "counsellor": "counselor",
    "fulfil": "fulfill",
    "labelled": "labeled",
    "cancelled": "canceled",
    "enrolment": "enrollment",
    "marvellous": "marvelous",
    "sceptical": "skeptical",
}

# A spelling pattern can suggest a lookup, never prove equivalence.
SUFFIX_PAIR = re.compile(r"i([sz])(e[drs]?|ing|ations?|able|ers?|ability|ational(?:ly)?|ingly)$")

FIXED_PARTNERS = {word: (partner, label)
                  for uk, us in REGIONAL.items()
                  for word, partner, label in ((uk, us, "US"), (us, uk, "UK"))}


def spelling_redirect(sense, spelling):
    return bool(
        re.search(
            r"\b(?:spelling|alternative form) of " + re.escape(spelling) + r"\b",
            sense["definition"],
            re.IGNORECASE,
        )
    )


def spelling_candidate(word):
    match = SUFFIX_PAIR.search(word)
    if not match or match.start() < 2 or not word.isalpha():
        return "", ""
    replacement, region = ("z", "US") if match[1] == "s" else ("s", "UK")
    return word[:match.start(1)] + replacement + match[2], region


def linked_parts(entries, other, partner):
    """Only inherit from a direct spelling reference to a substantive entry."""
    usable = {entry["pos"] for entry in other
              if any(not sense.get("inflection") and "alt-of" not in sense["tags"]
                     and not re.search(r"\b(spelling|form) of\b", sense["definition"], re.I)
                     for sense in entry["senses"])}
    allowed = set()
    for entry in entries:
        pos = entry["pos"]
        if pos not in {"noun", "adj", "verb", "adv"} or pos not in usable:
            continue
        for sense in entry["senses"]:
            text = sense["definition"].casefold().rstrip(".")
            if not text.endswith(" of " + partner):
                continue
            if not spelling_redirect(sense, partner):
                continue
            if re.search(r"\b(?:nonstandard|obsolete|dated|archaic|rare|misspelling|dialectal)\b", text):
                continue
            # An unqualified -ize pointer to -ise need not be a US spelling.
            if spelling_candidate(partner)[1] == "US":
                if not re.search(r"\b(?:american|us)\b", text):
                    continue
            if (text.startswith(("alternative spelling of ", "alternative form of "))
                    or re.search(r"\b(?:uk|british|american|us)\b", text)):
                # A spelling example cannot identify which homonym it illustrates.
                if sense["examples"] and sum(len(e["senses"]) for e in other if e["pos"] == pos) != 1:
                    continue
                allowed.add(pos)
    return allowed


def spelling_pair(db, source, entries):
    fixed = FIXED_PARTNERS.get(source)
    partner, region = fixed or spelling_candidate(source)
    if not partner:
        return "", "", []
    other = decoded_entries(entry_rows(db, partner))
    if fixed:
        return partner, region, other
    parts = linked_parts(entries, other, partner) | linked_parts(other, entries, source)
    # Distinct etymologies can share spelling and part of speech but differ
    # in pronunciation and meaning (e.g. unionize and un-ionize).
    parts = {p for p in parts if all(sum(e["pos"] == p for e in rows) == 1
                                     for rows in (entries, other))}
    if not parts:
        return "", "", []
    return partner, region, [entry for entry in other if entry["pos"] in parts]


def qualified_readings(senses, alternatives, partner):
    """A pointer with a gloss should not import unrelated homographs."""
    selected = []
    for sense, _ in senses:
        if not spelling_redirect(sense, partner):
            continue
        tail = re.split(r"\b" + re.escape(partner) + r"\b", sense["definition"], flags=re.I)[-1]
        if tail.strip() in {"", "."}:
            return alternatives
        terms = keywords(tail, partner)
        scores = [len(terms & keywords(other["definition"], partner)) for other, _ in alternatives]
        best = max(scores, default=0)
        if not best or scores.count(best) != 1:
            return []
        pair = alternatives[scores.index(best)]
        if pair not in selected:
            selected.append(pair)
    return selected


def counterpart_entry(entry, sense, entries):
    same_pos = [other for other in entries if other["pos"] == entry["pos"]]
    if not same_pos:
        return None

    definition = sense["definition"]
    gloss = re.sub(r"[^\w ]", "", definition.casefold())
    for other in same_pos:
        for value in other["senses"]:
            candidate = value["definition"]
            if candidate == definition:
                return other
            if normalized(entry["spelling"]) in {"check", "cheque"} and (
                "bank to pay money" in definition and "bank to pay money" in candidate
            ):
                return other
            clean = re.sub(r"[^\w ]", "", candidate.casefold())
            if (
                min(len(gloss), len(clean)) >= 32
                and difflib.SequenceMatcher(None, gloss, clean).ratio() >= 0.93
            ):
                return other

    if spelling_redirect(sense, same_pos[0]["spelling"]):
        if len(same_pos) == 1:
            return same_pos[0]
        documented = [
            other for other in same_pos if other["sounds"] or other["recordings"]
        ]
        if len(documented) == 1:
            return documented[0]

    incoming = [
        other
        for other in same_pos
        if any(spelling_redirect(value, entry["spelling"]) for value in other["senses"])
    ]
    if len(incoming) == 1:
        other = incoming[0]
        if (
            entry["sounds"]
            or entry["recordings"]
            or not (other["sounds"] or other["recordings"])
        ):
            return other
    if (
        len(same_pos) == 1
        and entry["etymology"]
        and entry["etymology"] == same_pos[0]["etymology"]
    ):
        return same_pos[0]
    return None


def regional_variants(raw):
    """Keep minor vowel variants together. Avoid mixing stress shifts or consonant changes."""
    variants = list(dict.fromkeys(raw.split(", ")))
    if not all(re.fullmatch(r"/[^/,]+/", v) for v in variants):
        return []
    skeletons = {re.sub("[aeiouæɑɒəɛɪɔʊʌɜɝɚːˌ]", "", v) for v in variants}
    return variants if len(skeletons) == 1 else []


def attested_ipa(raw, sounds):
    """Resolve an ambiguous supplement only by agreement with this reading."""
    known = {ipa.replace(".", "").replace("͡", "") for ipa in sounds.values()}
    matches = {ipa for ipa in raw.split(", ") if re.fullmatch(r"/[^/,]+/", ipa)
               and ipa.replace(".", "").replace("͡", "") in known}
    return matches.pop() if len(matches) == 1 else ""


def offence_stress(gloss, row):
    # Cambridge's offence pronunciation page distinguishes scoring from
    # wrongdoing. The generic recording is not labelled for the sports senses.
    if gloss.startswith(("A strategy and tactics employed when in position to score",
                         "The portion of a team dedicated to scoring")):
        row.update(ipa="/ˈɒfɛns/" if row["region"] == "UK" else "/ˈɑːfɛns/",
                   recording="", ipaSource="reviewed")
    elif not row["ipa"] and gloss.startswith(("A crime or sin.", "An affront, injury",
                                              "The state of being offended")):
        row.update(ipa="/əˈfɛns/", ipaSource="reviewed")


def pronunciation_rows(entry, counterpart, variant_region):
    regions = []
    for region in ("UK", "US"):
        if counterpart and region == variant_region:
            spelling = counterpart["spelling"]
            sources = (counterpart, entry)
        else:
            spelling = entry["spelling"]
            sources = (entry, counterpart) if counterpart else (entry,)
        # A recording and its transcription must come from the same lexical entry.
        # When borrowing from a linked spelling, only use dialect-labeled data.
        choices = []
        for source in sources:
            sounds = source["sounds"]
            ipa = sounds.get(region, "")
            same_spelling = source["spelling"] == spelling
            if same_spelling and not ipa and not (sounds.get("UK") or sounds.get("US")):
                ipa = sounds.get("", "")
            recording = source.get("recordings", {}).get(region, "")
            choices.append((ipa, recording))
        ipa, recording = max(
            choices, key=lambda choice: (bool(choice[1]), bool(choice[0]))
        )
        regions.append(
            {"region": region, "spelling": spelling, "ipa": ipa, "recording": recording}
        )
    return regions


def form_regions(db, form, lemma, groups):
    """Keep pronunciation of the inflection separate from that of its lemma."""
    entries = decoded_entries(entry_rows(db, form))
    extra = dict(db.execute("select region,ipa from ipa where word=?", (form,)))
    ambiguous = len({tuple(sorted(e["sounds"].items())) for e in entries if e["sounds"]}) > 1
    for group in groups:
        if not group["senses"]:
            continue
        sources = [entry for entry in entries if entry["pos"] == group["pos"]
                   and lemma in entry.get("commonLemmas", ())]
        if len(sources) != 1:
            continue
        source = sources[0]
        regions = pronunciation_rows(source, None, "")
        for row in regions:
            if row["ipa"]:
                row["ipaSource"] = source.get("provider") or "wiktionary"
            elif not ambiguous and (variants := regional_variants(extra.get(row["region"], ""))):
                row.update(ipa=variants[0], ipaSource="ipa-dict")
                if len(variants) > 1:
                    row["ipaAlternatives"] = variants[1:]
        group["formRegions"] = regions
