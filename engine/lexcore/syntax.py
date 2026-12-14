"""Optional English part-of-speech classifier. Uses local coefficients only."""

import json
import re
from hashlib import sha256

from . import contextual
from .grammar import PARTS

LEGACY = "a197e1f1be169af5e61289ffa10d07ac349eae944b6036c5e4ae0de8e3d1eb95"
DIGEST = "a9f640ed2a0dfc08a4d777641dae4cd8c654b26a28c59da5c967a5dd65ba6334"
NAMES = "4710c7ee394b3e7ffd1ac555924a8c3e7a10b95f6a1d9c9b3968ddab0fead04f"


def load(path):
    try:
        if path.stat().st_size > 3_000_000:
            return None
        data = path.read_bytes()
    except OSError:
        return None
    return json.loads(data) if sha256(data).hexdigest() in (DIGEST, NAMES, LEGACY) else None


WORD = re.compile("[a-z]+|[.,:;!?]|[0-9]+")


def terms(text):
    return ["#" if w.isdigit() else w for w in WORD.findall(text.casefold())]


def features(wds, i, hints):
    """Window of five tokens, neighbouring tags, suffixes and lexical pairs."""
    a, b, w, c, d = (["^", "^"] + wds + ["$", "$"])[i : i + 5]

    def tag(w):
        return hints.get(w, w if not w.isalpha() else "~" + w[-2:])

    s, t, u, v = map(tag, (a, b, c, d))
    return (
        "w" + w,
        "a" + a,
        "b" + b,
        "c" + c,
        "d" + d,
        "bc" + b + "/" + c,
        "ab" + a + "/" + b,
        "cd" + c + "/" + d,
        "ab:" + s + "/" + t,
        "bc:" + t + "/" + u,
        "cd:" + u + "/" + v,
        "t:" + t,
        "u:" + u,
        "s:" + s,
        "v:" + v,
        "1" + w[-1:],
        "2" + w[-2:],
        "3" + w[-3:],
        "4" + w[-4:],
        "p" + w[:2],
        "t2" + t + "/" + w[-2:],
        "u2" + u + "/" + w[-2:],
        "bs" + b + "/" + w[-1:],
        "sc" + w[-1:] + "/" + c,
        "bw" + b + "/" + w,
        "wc" + w + "/" + c,
        "tw" + t + "/" + w,
        "wu" + w + "/" + u,
    )


def scores_for(model, word, ws, index=None):
    hints, weights = model[:2]
    if index is None:
        if ws.count(word) != 1:
            return {}
        index = ws.index(word)
    elif not 0 <= index < len(ws):
        return {}
    keys = features(ws, index, hints)
    return dict(zip(PARTS, map(sum, zip(*(weights[k] for k in keys if k in weights)))))


MODIFIERS = {
    "a", "an", "the", "this", "that", "these", "those", "its", "my", "our", "your", "their",
    "his", "her", "very", "too", "so", "rather", "quite", "pretty", "more", "most", "extremely",
}


def participle(model, word, context, groups, levels):
    """An inflection gloss can lack topic words that a full adjective gloss contains."""
    if (not model or "verb" not in groups or word in model[0] or not word.endswith(("ed", "ing"))
            or any(pos in levels for pos in ("adj", "noun", "adv"))
            or not groups["verb"][0][0].get("inflection")):
        return False
    words = terms(context)
    if not 3 <= len(words) <= 120 or words.count(word) != 1:
        return False
    scores = scores_for(model, word, words)
    if not scores:
        return False
    i = words.index(word)
    if i and words[i - 1] in MODIFIERS:
        return False
    runner = max(value for pos, value in scores.items() if pos != "verb")
    return scores["verb"] - runner >= 1


def preferred_with_margin(model, word, context, evidence, groups, grammar_scores=None, span=None):
    """Return (best_pos, margin_over_second) where margin is None for hard rules or single-POS."""
    if (word in {"may", "can", "will", "would", "shall", "could", "might", "should", "must"}
            and "verb" in groups and context.rstrip().endswith("?")
            and re.match(r"^\s*" + word + r"\s+(?:i|we|they|you|he|she|it)\s+", context, re.I)
            and (span or contextual.unique_span(word, context)) == re.search(r"\S+", context).span()):
        return "verb", None
    if not model or not word.isascii() or not word.isalpha() or len(set(groups) & set(PARTS)) < 2:
        return None, None
    target_index = None
    if span is not None:
        context, span = contextual.focus_window(context, span)
        target_index = contextual.token_index(WORD, context.casefold(), span)
        if target_index < 0:
            return None, None
        words = terms(context)
        word = words[target_index]
    else:
        if context != evidence:
            changes = [x for x, y in zip(terms(context), terms(evidence)) if x != y and y == word]
            if len(changes) != 1:
                return None, None
            word = changes[0]
        if len(contextual.TARGET.findall(context)) > 80:
            anchor = contextual.unique_span(word, context)
            if anchor is None:
                return None, None
            context, _ = contextual.focus_window(context, anchor)
        words = terms(context)
    if not 3 <= len(words) <= 120:
        return None, None
    scores = scores_for(model, word, words, index=target_index)
    if not scores:
        return None, None
    best = max(scores, key=scores.get)
    if best not in groups:
        return None, None
    # When adjective and adverb lead, check whether removing an intensifier
    # exposes stronger evidence for an adverb following a verb.
    if best == "adj" and "adv" in groups and scores["adv"] == sorted(scores.values())[-2]:
        i = target_index if target_index is not None else words.index(word)
        if (
            i >= 2
            and words[i - 1] in {"very", "really", "extremely", "quite", "fairly", "rather"}
            and model[0].get(words[i - 2]) == "VERB"
        ):
            reduced = scores_for(model, word, words[: i - 1] + words[i:], index=(i - 1) if target_index is not None else None)
            if (
                reduced
                and reduced["adv"] == max(reduced.values())
                and reduced["adv"] - reduced["adj"] > scores["adj"] - scores["adv"]
            ):
                return "adv", None
    # Lean more on dictionary sentence patterns when the treebank saw
    # the spelling fewer than three times. Its lexical hint is then absent.
    if grammar_scores:
        familiar = word in model[0]
        weight = 0.1 if familiar else 0.65
        # For an unfamiliar spelling, let the suffix and neighbouring tags
        # challenge a noun default. Leave explicit form links alone.
        if (not familiar and best != "noun" and grammar_scores.get("noun") == 0
                and not any(pairs[0][0].get("inflection") for pairs in groups.values())):
            weight = 0.3
        scores = {
            pos: value + weight * grammar_scores.get(pos, 0)
            + (0 if familiar else 0.25 * groups[pos][0][0].get("contextScore", 0))
            for pos, value in scores.items() if pos in groups
        }
    else:
        scores = {pos: value for pos, value in scores.items() if pos in groups}
    ranked = sorted(scores.items(), key=lambda item: -item[1])
    best = ranked[0][0]
    margin = (ranked[0][1] - ranked[1][1]) if len(ranked) >= 2 else None
    return best, margin


def preferred(model, word, context, evidence, groups, grammar_scores=None, span=None):
    return preferred_with_margin(model, word, context, evidence, groups, grammar_scores, span=span)[0]
