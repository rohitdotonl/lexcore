"""Local grammar evidence for choosing between parts of speech."""
import json
import math
import re

from . import discovery

VERSION = 2
PARTS = ("noun", "verb", "adj", "adv")
WORDS = re.compile("[a-z']+")


def features(word, sentence, hint, span=None):
    if span is not None:
        from . import contextual
        sentence, span = contextual.focus_window(sentence, span)
        index = contextual.token_index(WORDS, sentence.casefold(), span)
        words = WORDS.findall(sentence.casefold())
        if len(words) < 3 or index < 0:
            return ()
    else:
        words = WORDS.findall(sentence.casefold())
        if len(words) < 3 or words.count(word) != 1:
            return ()
        index = words.index(word)
    padded = ["^", "^", *words, "$", "$"]
    a, b, _, c, d = padded[index:index + 5]

    def tag(term):
        return hint(term) or next((s for s in ("ing", "ed", "ly", "s") if term.endswith(s)), "?")

    left2, left, right, right2 = map(tag, (a, b, c, d))
    return (f"l{b}", f"r{c}", f"A{left2}", f"B{left}", f"C{right}", f"D{right2}",
            f"P{left}/{right}", f"S{left2}/{left}", f"T{right}/{right2}",
            f"s{b[-3:]}", f"t{c[-3:]}")


def load(path, signature):
    try:
        if path.stat().st_size > 1_000_000:
            return {}
        version, source, weights = json.loads(path.read_text())
        if version != VERSION or not discovery.accepts(signature, source) or not isinstance(weights, dict):
            return {}
        if all(isinstance(row, list) and len(row) == len(PARTS) and
               all(type(n) in (int, float) and math.isfinite(n) and abs(n) < 100 for n in row)
               for row in weights.values()):
            return weights
    except (OSError, ValueError, TypeError, OverflowError, RecursionError):
        pass
    return {}


def adjustments(db, weights, word, sentence, groups, span=None):
    """Limit evidence to eight points so explicit cues can still win."""
    if not weights or len(set(groups).intersection(PARTS)) < 2:
        return {}

    def hint(term):
        row = db.execute("select pos from usage_hints where key=?", (term,)).fetchone()
        return row[0] if row else None

    rows = [weights[f] for f in features(word, sentence, hint, span=span) if f in weights]
    if not rows:
        return {}
    scores = dict(zip(PARTS, map(sum, zip(*rows))))
    top = max(scores[p] for p in groups if p in scores)
    return {p: max(-8, 3 * (v - top)) for p, v in scores.items() if p in groups}


def preferred_usage(pos, before, after):
    """Only infer a likely pattern when a local neighbour gives a clue."""
    if pos == "verb":
        if after in {"a", "an", "the", "his", "her", "my", "its", "our", "their", "your",
                     "me", "you", "him", "it", "us", "them", "this", "that", "those",
                     "these", "some", "someone", "something"}:
            return "transitive", "intransitive"
        if (after in {"", "at", "in", "from", "with", "on", "into", "by", "for", "of",
                      "through", "out", "without", "to", "about"}
                and before not in {"be", "been", "was", "were", "being", "is", "are"}):
            return "intransitive", "transitive"
    if pos == "noun":
        if before in {"a", "an", "one", "each", "every", "another"}:
            return "countable", "uncountable"
        if before in {"much", "little", "some", "more", "less", "any", "enough"}:
            return "uncountable", "countable"
    return None


def refine_usage(groups, word, sentence, span=None):
    """Rerank only competing, explicitly labelled readings after POS selection."""
    if span is not None:
        from . import contextual
        sentence, span = contextual.focus_window(sentence, span)
        index = contextual.token_index(WORDS, sentence.casefold(), span)
        terms = WORDS.findall(sentence.casefold())
        if len(terms) < 3 or index < 0:
            return
    else:
        terms = WORDS.findall(sentence.casefold())
        if len(terms) < 3 or terms.count(word) != 1:
            return
        index = terms.index(word)
    before = terms[index - 1] if index else ""
    after = terms[index + 1] if index + 1 < len(terms) else ""
    for pos, pairs in groups:
        preference = preferred_usage(pos, before, after)
        if not preference or len(pairs) < 2:
            continue
        wanted, opposite = preference
        if not any(wanted in s["tags"] and opposite not in s["tags"] for s, _ in pairs):
            continue
        for sense, _ in pairs:
            tags = sense["tags"]
            if opposite in tags and wanted not in tags:
                sense["contextScore"] = round(sense["contextScore"] - 3, 3)
        pairs.sort(key=lambda pair: -pair[0]["contextScore"])
