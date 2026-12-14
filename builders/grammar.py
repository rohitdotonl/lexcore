"""Fit a small context classifier from local enriched dictionary examples."""
from collections import Counter
import hashlib
import json
import math
import os
from pathlib import Path
import random
import re
from tempfile import TemporaryDirectory
import zlib

from lexcore import LexCore, core, data_path, grammar


def partition(word):
    return hashlib.sha256(word.encode()).digest()[0] % 10


def samples(engine):
    excluded = set(engine.study_words())
    for key, raw in engine.db.execute("select key,entry from entries order by key,rowid"):
        if len(key) < 3 or not key.isascii() or not key.isalpha() or key in excluded:
            continue
        entry = json.loads(zlib.decompress(raw))
        pos = entry["pos"]
        if pos not in grammar.PARTS:
            continue
        for sense in entry["senses"]:
            if sense.get("inflection"):
                continue
            for line in sense["examples"]:
                if (4 <= len(line.split()) <= 24 and line.endswith((".", "?", "!"))
                        and not core.EXAMPLE_METADATA.match(line.strip())
                        and not core.RELATION_ANNOTATION.fullmatch(line.strip())
                        and not re.search(r"\[|…|\n", line)
                        and grammar.WORDS.findall(line.casefold()).count(key) == 1):
                    yield partition(key), key, pos, line


def fit(engine):
    hints = dict(engine.db.execute("select key,pos from usage_hints"))
    train = []
    for split, key, pos, line in samples(engine):
        if split >= 2:
            train.append((grammar.features(key, line, hints.get), grammar.PARTS.index(pos)))
    counts = Counter(token for features, _ in train for token in features)
    weights = {t: [0.] * len(grammar.PARTS) for t, n in counts.items() if n >= 35}
    for epoch in range(4):
        random.Random(82 + epoch).shuffle(train)
        for features, target in train:
            rows = [weights[t] for t in features if t in weights]
            if not rows:
                continue
            values = [math.exp(sum(column)) for column in zip(*rows)]
            total = sum(values)
            delta = [((i == target) - v / total) * (.05 / (epoch + 1))
                     for i, v in enumerate(values)]
            for row in rows:
                for i, change in enumerate(delta):
                    row[i] += change
    return {t: [round(x, 5) for x in row] for t, row in weights.items()}


def build(directory):
    directory = Path(directory)
    target = directory / "grammar.json"
    with LexCore(directory) as engine:
        if engine.data_profile != "enriched" or engine.grammar_weights:
            return
        weights = fit(engine)
        with TemporaryDirectory(dir=directory) as tmp:
            file = Path(tmp) / target.name
            file.write_text(json.dumps([grammar.VERSION, engine._signature, weights], separators=(",", ":")))
            if not weights or grammar.load(file, engine._signature) != weights:
                raise ValueError("Invalid grammar weights")
            os.replace(file, target)


if __name__ == "__main__":
    build(data_path())
