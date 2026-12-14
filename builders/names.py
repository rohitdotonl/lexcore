"""Fit a binary proper-name decision on the already pinned EWT training sentences."""
from collections import Counter
import math
import random

from lexcore.capitalization import WORDS, features


def tokens(lines):
    text = ""
    for row in lines:
        if row.startswith("# text = "):
            text = row[9:].strip()
            terms = WORDS.findall(text)
            folded = [t.lower() for t in terms]
        elif not row.strip():
            text = ""
        elif text and row[0].isdigit():
            number, word, _, tag, *_ = row.split("\t")
            if (number.isdecimal() and tag in ("PROPN", "NOUN", "VERB", "ADJ", "ADV")
                    and len(word) >= 3 and word in terms and 3 <= len(terms) <= 100
                    and folded.count(word.lower()) == 1):
                yield word, terms, terms.index(word), text, tag == "PROPN"


def train(lines, hints):
    rows = [(features(terms, i, hints), proper)
            for word, terms, i, _, proper in tokens(lines) if word != word.lower()]
    counts = Counter(k for keys, _ in rows for k in keys)
    weights = {k: 0.0 for k, n in counts.items() if n >= 4}
    for epoch in range(7):
        random.Random(1233 + epoch).shuffle(rows)
        for keys, proper in rows:
            logit = sum(weights.get(k, 0) for k in keys)
            delta = (proper - 1 / (1 + math.exp(-logit))) * .05 / (epoch + 1) ** .65
            for k in keys:
                if k in weights:
                    weights[k] += delta
    return {k: round(v, 4) for k, v in weights.items()}
