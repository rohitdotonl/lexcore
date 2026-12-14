"""Pairwise agreement on CoarseWSD-20 test contexts, with no sense mapping."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from statistics import mean
from zipfile import ZipFile

from lexcore import LexCore

from .context_audit import first_reading

ROOT = "bert-disambiguation-d8728bc5f0bbd2a14cdeb19aa71844fb89a31cb6/data/CoarseWSD-20/"
DIGEST = "e10959dce9818b96b3deb0119bf8775fea8d5dcbe5c6a5cf1f0ee09f67cffda2"


def cases(archive):
    rows = defaultdict(lambda: defaultdict(list))
    digest = sha256()
    with ZipFile(archive) as data:
        for name in sorted(data.namelist()):
            if not name.startswith(ROOT) or not name.endswith(("test.data.txt", "test.gold.txt")):
                continue
            raw = data.read(name)
            digest.update(raw)
            if name.endswith("test.data.txt"):
                word = name.split("/")[-2]
                sentences = raw.decode().splitlines()
                labels = data.read(name.replace(".data.", ".gold.")).decode().splitlines()
                for row, label in zip(sentences, labels, strict=True):
                    _, sentence = row.split("\t", 1)
                    rows[word][label].append(sentence)
    if digest.hexdigest() != DIGEST:
        raise ValueError("Expected the pinned upstream CoarseWSD-20 test files")
    for word, classes in rows.items():
        sample = []
        for label, lines in classes.items():
            ordered = sorted(lines, key=lambda line: sha256(line.encode()).digest())
            sample.extend((label, line) for line in ordered[:20])
        yield word, sample


def agreement(predictions):
    """Every missing prediction counts as an error on all its pairs."""
    total = Counter()
    correct = Counter()
    for (left, a), (right, b) in combinations(predictions, 2):
        same = left == right
        total[same] += 1
        if a and b and (a == b) == same:
            correct[same] += 1
    return correct[True] / total[True], correct[False] / total[False]


def audit(engine, rows):
    scores = []
    count = missing = 0
    for word, sample in rows:
        predictions = []
        for label, sentence in sample:
            sense = first_reading(engine, word, sentence).get("id")
            count += 1
            missing += not sense
            predictions.append((label, sense))
        scores.append(agreement(predictions))
        print(word, len(sample), *[round(x, 4) for x in scores[-1]], flush=True)
    same, different = map(mean, zip(*scores))
    print(
        "words",
        len(scores),
        "contexts",
        count,
        "missing",
        missing,
        "same",
        same,
        "different",
        different,
        "balanced",
        (same + different) / 2,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--without-senses", action="store_true")
    args = parser.parse_args()
    with LexCore(use_senses=not args.without_senses) as reader:
        if not args.without_senses and not reader.sense_model:
            parser.error("Install --senses or specify --without-senses")
        audit(reader, cases(args.archive))
        if reader.sense_model and reader.sense_model.disabled:
            raise RuntimeError("Model unavailable during evaluation")
