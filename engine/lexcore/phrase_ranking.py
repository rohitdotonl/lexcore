"""Group expression entries and rank their readings in a sentence."""
import re

from . import contextual, register
from .spelling import (
    DETERMINERS, PARTICLES, PREPOSITIONS, TAIL_PREPOSITIONS, allows_gap, inflections_in,
    intervening_adverb, literal_use, named_object, object_gap, particle_boundary,
)
from .text import LOW_PRIORITY


def group_expression(groups):
    """Combine overlapping expression labels and identical glosses across sources."""
    main = next(
        (p for p in ("idiom", "phrasal", "phrase", "collocation") if p in groups), None
    )
    if not main:
        return
    merged = []
    seen = {}
    for pos in (main, *list(groups)):
        if pos not in groups or pos not in {
            main,
            "phrase",
            "collocation",
            "verb",
            "adj",
            "adv",
            "noun",
        }:
            continue
        if main == "phrasal" and pos in {"noun", "adj", "adv"}:
            continue
        for sense, entry in groups.pop(pos):
            gloss = sense["definition"].casefold().removeprefix("to ").rstrip(".")
            if gloss in seen:
                previous = seen[gloss]
                for field in ("examples", "synonyms", "antonyms", "tags"):
                    previous[field] = list(
                        dict.fromkeys(previous[field] + sense[field])
                    )
            else:
                seen[gloss] = sense
                merged.append((sense, entry))
    groups[main] = merged


def gap_priority(pos, sense):
    if "separable" in sense["tags"]:
        return 0
    if pos in ("verb", "phrasal") and {"transitive", "ambitransitive"}.intersection(sense["tags"]):
        return 1
    return 2


def phrase_target(db, phrase, text):
    """Mark one particle verb, preserving the original verb tense."""
    head, _, tail = phrase.partition(" ")
    particle, _, prep = tail.partition(" ")
    if (particle not in PARTICLES or (prep and prep not in TAIL_PREPOSITIONS)
            or not head.isalpha() or contextual.RESERVED.search(text)):
        return "", False
    words = list(contextual.TARGET.finditer(text))
    if not 5 <= len(words) <= 100:
        return "", False
    forms = {head} | inflections_in(db, head, [token[0].casefold() for token in words])
    hits = []
    parts = [w[0].casefold() for w in words]
    for i, token in enumerate(words):
        if not i or parts[i] != particle:
            continue
        last = i
        if prep:
            last += 1
            if last < len(parts) and intervening_adverb(db, parts[last]):
                last += 1
            if last >= len(parts) or parts[last] != prep:
                continue
            if any(not re.fullmatch(r"[ \t]+", text[words[k].end():words[k + 1].start()])
                   for k in range(i, last)):
                continue
        # Match the same object spans as expression lookup. Preserve the
        # inflected verb and object in the text passed to the offline model.
        for j in range(i - 1, max(-1, i - 6), -1):
            if not re.fullmatch(r"[ \t]+", text[words[j].end():words[j + 1].start()]):
                break
            verb = words[j][0].casefold()
            if verb not in forms:
                continue
            if literal_use(head, parts[j + 1:j + 7]):
                continue
            gap = parts[j + 1:i]
            if prep and len(gap) == 1 and intervening_adverb(db, gap[0]):
                gap = []
            if gap:
                rest = text[token.end():].lstrip(" \t")
                following = re.search(r"[a-z]+(?:['-][a-z]+)*|[.!?;:,\n]", rest.casefold())
                token_after = following[0] if following else ""
                if tail in PREPOSITIONS and token_after in DETERMINERS:
                    continue
                boundary = particle_boundary(token_after, *parts[i + 2:i + 3])
                named = named_object(db, [m[0] for m in words[j + 1:i]], tail, boundary)
                if not (named or object_gap(db, gap)) or not allows_gap(
                        db, phrase, gap, boundary=boundary, named=named):
                    continue
            hits.append((words[j].start(), words[last].end(), bool(gap)))
    if len(hits) != 1:
        return "", False
    start, end, gap = hits[0]
    return text[:start] + "*" + text[start:end] + "*" + text[end:], gap


def reconsider_older_phrase(model, line, pairs, eligible):
    """Require a decisive comparison before replacing an older phrase reading."""
    first = pairs[0]
    if (not eligible or first[0].get("inflection") or register.EARLY.search(line)
            or not contextual.OLDER_USAGE.intersection(first[0]["tags"])):
        return
    # Keep the original scores on abstention, including a short or invalid reply.
    trial = [(dict(sense), entry) for sense, entry in [first, *eligible]]
    if not contextual.refine_line(model, trial, line):
        return
    winner, runner = trial[0][0], trial[1][0]
    if winner["id"] == first[0]["id"] or winner["contextScore"] - runner["contextScore"] < 12:
        return
    promoted = next(pair for pair in eligible if pair[0]["id"] == winner["id"])
    promoted[0]["contextScore"] = winner["contextScore"]
    pairs.remove(promoted)
    pairs.insert(0, promoted)


def phrase_example(pairs, text):
    """Recover an example's own reading when followed from a dictionary page."""
    # Lemma omits final sentence punctuation from double-click context.
    def clean(line):
        return " ".join(line.split()).rstrip(".!?")

    target = clean(text)
    matches = [pair for pair in pairs if any(clean(line) == target for line in pair[0].get("examples", ()))]
    if len(matches) == 1 and not matches[0][0].get("inflection"):
        return matches[0]
    return None


def rank_phrase(db, model, phrase, text, ordered):
    """Only compare eligible readings within the current verb group."""
    pos, pairs = ordered[0]
    if pos not in ("verb", "phrasal") or len(pairs) < 2:
        return
    line, gap = phrase_target(db, phrase, text)
    if not line:
        return
    if match := phrase_example(pairs, text):
        pairs.remove(match)
        pairs.insert(0, match)
        return
    eligible = [(s, entry) for s, entry in pairs
                if (not gap or gap_priority(pos, s) <= 1)
                and not s.get("inflection") and not LOW_PRIORITY.intersection(s["tags"])]
    if not eligible:
        return
    if not gap and eligible[0][0] is not pairs[0][0]:
        reconsider_older_phrase(model, line, pairs, eligible)
        return
    if contextual.refine_line(model, eligible, line):
        selected = {s["id"] for s, _ in eligible}
        pairs[:] = eligible + [pair for pair in pairs if pair[0]["id"] not in selected]
