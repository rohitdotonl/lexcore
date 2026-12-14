"""Optional direct-object evidence for close verb readings."""

from .syntax import terms

LABELS = {"transitive", "intransitive"}


def features(words, index, hints):
    """Local words and coarse tags, without the target verb's identity."""
    b, c = (["^"] * 2 + words[:index])[-2:]
    d, f, g, j, k = (words[index + 1:] + ["$"] * 5)[:5]
    y, z, right, second, third, fourth, fifth = [
        hints.get(w, "?" if w.isalpha() else w) for w in (b, c, d, f, g, j, k)
    ]
    return (
        "1", "b" + b, "c" + c, "d" + d, "f" + f, "g" + g, "cd" + c + "/" + d, "df" + d + "/" + f,
        "t" + right, "t2" + second, "t3" + third, "y" + y, "z" + z, "yz" + y + z,
        "zl" + z + right, "lm" + right + second, "mn" + second + third, "no" + third + fourth,
        "op" + fourth + fifth, "lmn" + right + second + third, "zlm" + z + right + second,
        "cd2" + c + right, "dl" + d + second, "su" + words[index][-2:],
        "ds" + d[-3:], "fs" + f[-3:], "ps" + c[-2:],
    )


def score(model, words, index):
    return sum(model[3].get(k, 0) for k in features(words, index, model[0]))


def refine(model, pairs, word, evidence, span=None):
    """Use a strong signal only when the two leaders make opposite claims."""
    if not model or len(model) < 4 or len(pairs) < 2:
        return
    first, second = pairs[0][0], pairs[1][0]
    if first["contextScore"] - second["contextScore"] >= 12:
        return
    top, other = LABELS.intersection(first["tags"]), LABELS.intersection(second["tags"])
    if len(top) != 1 or len(other) != 1 or top == other:
        return
    if span is not None:
        from . import contextual, syntax
        evidence, span = contextual.focus_window(evidence, span)
        idx = contextual.token_index(syntax.WORD, evidence.casefold(), span)
        words = terms(evidence)
        if len(words) < 3 or idx < 0:
            return
    else:
        words = terms(evidence)
        if len(words) < 3 or words.count(word) != 1:
            return
        idx = words.index(word)
    value = score(model, words, idx)
    if abs(value) < 2 or (value > 0) != ("transitive" in other):
        return
    for sense, _ in pairs:
        if LABELS.intersection(sense["tags"]) == top:
            sense["contextScore"] = round(sense["contextScore"] - 12, 4)
    pairs.sort(key=lambda pair: -pair[0]["contextScore"])
