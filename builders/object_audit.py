"""Evaluate direct-object evidence on pinned English UD annotations."""
import argparse
from collections import Counter
from hashlib import file_digest
from pathlib import Path

from lexcore import LexCore, objects
from .objects import samples
from .pos_audit import SPLITS


def audit(model, path):
    with path.open("rb") as raw:
        if file_digest(raw, "sha256").hexdigest() not in SPLITS.values():
            raise ValueError("Expected a pinned English development or test file")
    counts = Counter()
    with path.open(encoding="utf-8") as lines:
        for words, i, target in samples(lines):
            value = objects.score(model, words, i)
            counts["verbs"] += 1
            counts["correct"] += (value > 0) == target
            if abs(value) >= 2:
                counts["confident"] += 1
                counts["confident_correct"] += (value > 0) == target
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", type=Path)
    args = parser.parse_args()
    with LexCore(use_syntax=True, use_senses=False) as reader:
        if len(reader.syntax_model or ()) < 4:
            parser.error("Rebuild the grammar model with --syntax")
        for path in args.files:
            print(path.name, audit(reader.syntax_model, path))
