"""Use only evidence already attached to this reading. Never write example text."""

import re

from .ranking import tokens

GENERIC = set("""
able after again all also always any around back before being can come could day did
does down even every first get give good got great have here him how its just know
last like little long make many may more most must new now old one other out over
people person really said say see some someone something still take than then there
these thing think through time too two use used using very want way well went what
when where which who why will would year
""".split())
LINK = re.compile(r"\b(?:because|although|instead of|so that|even though|such as|rather than)\b", re.I)


def cue_strength(word, sense, line):
    """Prefer a concrete clue outside the answer, without rewarding length alone."""
    content = tokens(line) - tokens(word) - GENERIC
    clues = tokens(sense["definition"] + " " + " ".join(sense.get("synonyms", ()))) - GENERIC
    # Exclude inflections of the answer from lexical overlap.
    overlap = {t for t in content & clues if not t.startswith(word.lower())}
    return (2 * min(2, len(overlap)) + (len(content) >= 4)
            + bool(LINK.search(line)) - (len(line.split()) > 20))


def usage_examples(sense, pattern, combinations):
    """Quote contiguous, attested phrases. Do not invent a usage rule from one example."""
    notes = {}
    tags = set(sense["tags"])
    for line in sense["examples"]:
        source = sense["exampleSources"][line]
        if source == "lexcore-ai" or len(line) > 160 or "\n" in line:
            continue
        match = pattern.search(line)
        if not match:
            continue
        for phrase in combinations[:20]:
            if len(phrase.split()) < 2 or not pattern.search(phrase):
                continue
            found = re.search(r"(?<![\w-])" + re.escape(phrase) + r"(?![\w-])", line, re.I)
            if found:
                notes.setdefault("collocation", (found[0], line, source))
                break
        if tags.intersection(("countable", "uncountable")):
            det = re.search(r"\b(an?|one|two|three|several|many|much|little|some|any) +$",
                            line[:match.start()], re.I)
            if det:
                notes.setdefault("determiner", (line[det.start():match.end()], line, source))
        prep = re.match(r" +(of|for|in|on|at|with|from|into|about|against|over|by|to)\b",
                        line[match.end():], re.I)
        if prep:
            notes.setdefault("following word", (match[0] + prep[0], line, source))
    result = []
    seen = set()
    for kind in ("collocation", "determiner", "following word"):
        if kind in notes:
            phrase, line, source = notes[kind]
            if phrase.casefold() not in seen:
                result.append(dict(kind=kind, phrase=phrase, sentence=line, source=source))
                seen.add(phrase.casefold())
    return result


def contrasts(sense, readings):
    """Pair explicit, mutually exclusive labels, leaving unlabelled uses alone."""
    axes = (("countable", "uncountable"), ("transitive", "intransitive"),
            ("attributive", "predicative"), ("formal", "informal"))
    tags = set(sense["tags"])
    if sense.get("inflection") or tags.intersection({"usually", "sometimes", "often"}):
        return []
    result = []
    for axis in axes:
        own = tags.intersection(axis)
        if len(own) != 1 or ("transitive" in axis and "ambitransitive" in tags):
            continue
        for other in readings:
            theirs = set(other["tags"])
            if (other.get("inflection") or other.get("id") == sense.get("id")
                    or theirs.intersection({"often", "sometimes", "usually", "obsolete", "archaic"})
                    or ("transitive" in axis and "ambitransitive" in theirs)
                    or theirs.intersection(axis) != set(axis) - own):
                continue
            result.append(dict(label=next(iter(own)), otherLabel=next(iter(set(axis) - own)),
                               otherSenseId=other["id"], definition=other["definition"],
                               source=other["source"]))
            break
    return result
