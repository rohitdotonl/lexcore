"""Fit direct-object evidence from the same pinned EWT input as the POS model."""
from collections import Counter
import math
import random

from lexcore import objects, syntax


def samples(lines):
    rows = []
    words = []
    for line in lines:
        if not line.strip():
            yield from sentence(rows, words)
            rows, words = [], []
        elif line.split("\t", 1)[0].isdecimal():
            row = line.split("\t")
            rows.append((len(words), row))
            words.extend(syntax.terms(row[1]))
    yield from sentence(rows, words)


def sentence(rows, words):
    for i, row in rows:
        if row[3] != "VERB" or not row[1].isascii() or not row[1].isalpha():
            continue
        deps = {child[7] for _, child in rows if child[6] == row[0]}
        # A passive can represent a transitive verb without a surface object.
        obj = bool(deps & {"obj", "nsubj:pass", "aux:pass", "iobj"})
        if not obj and deps & {"ccomp", "xcomp", "csubj"}:
            continue
        yield words, i, obj


def train(lines, hints):
    rows = [(objects.features(ws, i, hints), target) for ws, i, target in samples(lines)]
    counts = Counter(key for keys, _ in rows for key in keys)
    weights = {k: 0 for k, n in counts.items() if n >= 8}
    for epoch in range(7):
        random.Random(45 + epoch).shuffle(rows)
        for keys, target in rows:
            score = sum(weights.get(k, 0) for k in keys)
            delta = (target - 1 / (1 + math.exp(-score))) * 0.08 / (epoch + 1) ** 0.6
            for key in keys:
                if key in weights:
                    weights[key] += delta
    return {k: round(v, 4) for k, v in weights.items()}
