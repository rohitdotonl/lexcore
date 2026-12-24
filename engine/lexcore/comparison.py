"""Select a comparison reading from a linked word, abstaining on weak ties."""

from .explanations import circular
from .regional import FIXED_PARTNERS, spelling_candidate
from .sentences import example_quality
from .spelling import frequency
from .ranking import tokens
from .text import LOW_PRIORITY

# Common definition frames alone do not distinguish readings.
GENERIC = frozenset(
    [
        "unit",
        "others",
        "lacking",
        "inclined",
        "someone",
        "something",
        "often",
        "usually",
        "person",
        "people",
        "action",
        "fact",
        "state",
        "relating",
        "being",
        "manner",
        "used",
        "having",
        "cause",
        "pertaining",
        "certain",
        "particular",
        "kind",
        "type",
        "place",
        "thing",
        "process",
        "way",
        "especially",
        "one",
        "similar",
        "such",
        "other",
        "said",
        "given",
        "quality",
        "become",
        "make",
        "like",
        "etc",
        "act",
        "made",
    ]
)
AVOID = LOW_PRIORITY | {"derogatory", "offensive", "vulgar", "slur", "proscribed"}


def neighbours(sense):
    return {x.casefold() for x in sense["synonyms"] + sense.get("peers", [])}


def select(word, sense, term, readings):
    """Require evidence for the meaning in addition to the headword link."""
    if term in sense.get("antonyms", []):
        return None
    source = tokens(sense["definition"]) - GENERIC
    query = source - tokens(word)
    links = neighbours(sense)
    candidates = []
    for alt in readings:
        if (alt.get("inflection") or alt.get("baseWord") or alt.get("reference")
                or AVOID.intersection(alt["tags"]) or word in alt.get("antonyms", [])):
            continue
        definition = alt["definition"].casefold().rstrip(".")
        if definition in (word, sense["definition"].casefold().rstrip(".")) or definition.startswith(
            ("synonym of ", "alternative form of ", "alternative spelling of ", "plural of ")
        ):
            continue
        target = tokens(definition) - GENERIC
        gloss = target - tokens(term)
        overlap = len(query & gloss)
        related = neighbours(alt)
        reciprocal = word in related
        common = (links & related) - {term, word}
        shared = bool(common)
        cross = int(word in target) + int(term in source)
        # A reciprocal link with corroboration can bridge differently worded
        # glosses, e.g. deceive / lead astray share "mislead".
        linked = reciprocal and shared and (cross or query & related or gloss & links)
        if not (overlap or cross == 2 or (cross and len(readings) == 1) or linked):
            continue
        if not (
            reciprocal
            or cross == 2
            or (overlap >= 2 and (shared or 2 * overlap >= min(len(query), len(gloss))))
        ):
            continue
        score = 2 * overlap + 2 * reciprocal + shared + cross
        candidates.append((score, alt))
    candidates.sort(key=lambda item: -item[0])
    if not candidates or (len(candidates) > 1 and candidates[0][0] == candidates[1][0]):
        return None
    return candidates[0][1]


def variants(db, word):
    """Group spelling partners and words with a shared attested lemma."""
    forms = {word, spelling_candidate(word)[0]}
    if word in FIXED_PARTNERS:
        forms.add(FIXED_PARTNERS[word][0])
    forms.update(x for x, in db.execute("SELECT lemma FROM forms WHERE form=?", (word,)))
    return forms - {""}


def comparisons(engine, word, pos, sense, forms):
    """Rank only meaning-matched candidates. Keep dictionary order on ties."""
    db = engine.db
    seen = variants(db, word) | set(forms)
    terms = {}
    for label in (sense["synonyms"] + sense.get("peers", []))[:32]:
        term = sense["relationTargets"].get(label, label).casefold()
        if term not in seen and term not in terms:
            terms[term] = frequency(db, term)
    candidates = []
    for term in sorted(terms, key=terms.get, reverse=True)[:16]:
        if not db.execute("SELECT 1 FROM entries WHERE key=? LIMIT 1", (term,)).fetchone():
            continue
        family = variants(db, term)
        if family & seen:
            continue
        other = engine.lookup(term, pos=pos, exact=True, example_limit=1)
        if other.get("key") != term:
            continue
        readings = [s for group in other["groups"] for s in group["senses"]]
        best = select(word, sense, term, readings)
        if best is None:
            continue
        clean = any(not any(example_quality(line, best["exampleSources"], display=True)[:2])
                    for line in best["examples"])
        clear = len(best["definition"]) <= 160 and not circular(term, best["definition"])
        familiar = terms[term] >= 300
        rank = (familiar, clear, clean, terms[term])
        candidates.append((rank, family, term, best))

    if any("slang" not in best["tags"] for _, _, _, best in candidates):
        candidates = [row for row in candidates if "slang" not in row[3]["tags"]]
    candidates.sort(key=lambda row: row[0], reverse=True)
    definitions = set()
    for rank, family, term, best in candidates:
        definition = best["definition"].casefold().rstrip(".")
        if family & seen or definition in definitions:
            continue
        if not rank[0] and candidates[0][0][0]:
            continue
        definitions.add(definition)
        seen.update(family)
        yield term, best
