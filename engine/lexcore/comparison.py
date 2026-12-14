"""Select a comparison reading from a linked word, abstaining on weak ties."""

from .core import LOW_PRIORITY
from .ranking import tokens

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
        if alt.get("inflection") or AVOID.intersection(alt["tags"]) or word in alt.get("antonyms", []):
            continue
        definition = alt["definition"].casefold().rstrip(".")
        if definition == sense["definition"].casefold().rstrip(".") or definition.startswith(
            ("synonym of ", "alternative form of ", "alternative spelling of ", "plural of ")
        ):
            continue
        target = tokens(definition) - GENERIC
        gloss = target - tokens(term)
        overlap = len(query & gloss)
        related = neighbours(alt)
        reciprocal = word in related
        shared = bool((links & related) - {term, word})
        cross = int(word in target) + int(term in source)
        if not (overlap or cross == 2 or (cross and len(readings) == 1)):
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
