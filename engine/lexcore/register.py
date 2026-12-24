"""Distinguish contemporary prose from examples attached to older meanings."""
import json
import math
import re

from . import discovery

VERSION = 1
OLDER = frozenset({"archaic", "obsolete"})
TOKENS = re.compile(r"[a-zA-Zſ']+|\d+|[^\s\w]")
EARLY = re.compile(r"ſ|\b(?:thou|thee|thy|thine|hath|doth|shalt|wilt|didst)\b", re.ASCII | re.I)


def features(word, line):
    terms = TOKENS.findall(line)
    words = [t.lower() if t.lower() != word else "_" for t in terms]
    keys = ["bias", "len" + str(min(6, len(words) // 5))]
    keys.extend("s" + t for t in words)
    keys.extend("big" + a + " " + b for a, b in zip(words, words[1:]))
    keys.extend("end" + t[-3:] for t in words if len(t) > 4)
    if any(t[:1].isupper() and t.lower() != word for t in terms[1:]):
        keys.append("upper")
    if any(t.isdigit() for t in terms):
        keys.append("digits")
    if any("ſ" in t or "vv" in t or t.endswith(("eth", "est")) for t in terms):
        keys.append("old")
    return tuple(dict.fromkeys(keys))


def load(path, signature):
    try:
        if path.stat().st_size > 1_000_000:
            return {}
        version, source, weights = json.loads(path.read_text(encoding="utf-8"))
        if version == VERSION and discovery.accepts(signature, source) and isinstance(weights, dict) and all(
            type(v) in (int, float) and math.isfinite(v) and abs(v) < 100 for v in weights.values()
        ):
            return weights
    except (OSError, ValueError, TypeError, OverflowError, RecursionError):
        pass
    return {}


def refine(model, pairs, word, evidence, excluded):
    """Preserve clear leaders, explicit older wording and mixed usage labels."""
    if len(pairs) < 2 or not OLDER.intersection(pairs[0][0]["tags"]):
        return
    first, second = pairs[0][0], pairs[1][0]
    gap = first["contextScore"] - second["contextScore"]
    if (not 0 <= gap < 15 or second.get("inflection") or excluded.intersection(second["tags"])
            or EARLY.search(evidence)):
        return
    weights = getattr(model, "register_weights", None)
    if not isinstance(weights, dict) or not weights:
        return
    if sum(weights.get(k, 0) for k in features(word, evidence)) >= -2:
        return
    for sense, _ in pairs:
        if OLDER.intersection(sense["tags"]):
            sense["contextScore"] = round(sense["contextScore"] - 15, 4)
    pairs.sort(key=lambda pair: -pair[0]["contextScore"])
