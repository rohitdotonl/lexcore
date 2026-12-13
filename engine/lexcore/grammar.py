"""Local grammar evidence for choosing between parts of speech."""
import json
import math
import re

VERSION = 1
PARTS = ("noun", "verb", "adj", "adv")
WORDS = re.compile("[a-z']+")


def features(word, sentence, hint):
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
        if version != VERSION or signature != source or not isinstance(weights, dict):
            return {}
        if all(isinstance(row, list) and len(row) == len(PARTS) and
               all(type(n) in (int, float) and math.isfinite(n) and abs(n) < 100 for n in row)
               for row in weights.values()):
            return weights
    except (OSError, ValueError, TypeError, OverflowError, RecursionError):
        pass
    return {}


def adjustments(db, weights, word, sentence, groups):
    """Limit evidence to eight points so explicit cues can still win."""
    if not weights or len(set(groups).intersection(PARTS)) < 2:
        return {}

    def hint(term):
        row = db.execute("select pos from usage_hints where key=?", (term,)).fetchone()
        return row[0] if row else None

    rows = [weights[f] for f in features(word, sentence, hint) if f in weights]
    if not rows:
        return {}
    scores = dict(zip(PARTS, map(sum, zip(*rows))))
    top = max(scores[p] for p in groups if p in scores)
    return {p: max(-8, 3 * (v - top)) for p, v in scores.items() if p in groups}
