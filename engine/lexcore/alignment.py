"""Conservative evidence for linking two glosses of a single part of speech."""
import re
from collections import Counter

GENERIC = set("""
make made making kind type form act state quality process action part take means through
other manner group result someone object place way relating pertaining able consisting
associated cause become produce particular using give given doing many include without
having considered called related known different same first second used especially
""".split())


def roots(terms):
    # Only for scoring glosses. Never synthesize a word form or a displayed sentence.
    return {re.sub(r"(?<=.{4})(?:es|s|ing|ed)$", "", t)
            for t in terms if t not in GENERIC}


def align(senses, candidates, keywords, word):
    """Return a unique, supported target for each supplemental definition."""
    if not candidates:
        return {}
    glosses = [roots(keywords(s["definition"], word)) for s, _ in senses]
    synonyms = [set(t.casefold() for t in s["synonyms"]) for s, _ in senses]
    counts = Counter(t for gloss in glosses for t in gloss)
    links = {}
    for j, (_, text, _, peers, _, tokens) in enumerate(candidates):
        source = roots(tokens)
        if not source:
            continue
        scores = []
        for i, target in enumerate(glosses):
            common = target & source
            unique = sum(counts[t] == 1 for t in common)
            peer = bool(synonyms[i].intersection(peers))
            exact = text.casefold().rstrip(".") == senses[i][0]["definition"].casefold().rstrip(".")
            if not exact and not (
                (unique and len(common) >= 2 and 3 * len(common) >= min(len(target), len(source)))
                or (unique and peer)
            ):
                continue
            score = 100 if exact else unique * 2 + len(common) + 2 * peer
            scores.append((score, i))
        scores.sort(reverse=True)
        if scores and (len(scores) == 1 or scores[0][0] >= scores[1][0] + 2):
            links[j] = scores[0][1]
    return links
