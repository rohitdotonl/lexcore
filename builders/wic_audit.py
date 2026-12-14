"""External same-sense diagnostic. Supply the authors' WiC 1.0 archive locally."""
import argparse
from collections import Counter
import hashlib
from pathlib import Path
import re
from unittest.mock import patch
from zipfile import ZipFile

from lexcore import LexCore, core, ranking

SHA256 = "f1a2fb67d903c5b9b1180f1035d4228f7c0254e8f5f868d556235457046bd4b2"


def cases(path, split):
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != SHA256:
            raise ValueError("Expected the original WiC 1.0 archive with test labels")
    with ZipFile(path) as data:
        rows = data.read(f"{split}/{split}.data.txt").decode().splitlines()
        labels = data.read(f"{split}/{split}.gold.txt").decode().splitlines()
    for row, label in zip(rows, labels, strict=True):
        word, tag, _, first, second = row.split("\t")
        yield word, {"N": "noun", "V": "verb"}[tag], first, second, {"T": True, "F": False}[label]


def normalize(text):
    return re.findall(r"\w+", text.casefold())


def predict(engine, word, pos, first, second):
    excluded = [normalize(first), normalize(second)]
    overlap = False

    def masked(db, key, category, pairs, context, model=None):
        nonlocal overlap
        for sense, _ in pairs:
            examples = sense["examples"]
            sense["examples"] = [line for line in examples if normalize(line) not in excluded]
            overlap |= len(examples) != len(sense["examples"])
        ranking.order(db, key, category, pairs, context, model)

    def resolve(sentence):
        result = engine.lookup(word, pos=pos, context=sentence, exact=True, limit=1)
        if result.get("groups"):
            return result["groups"][0]["senses"][0]["id"]

    with patch.object(core, "order", masked):
        a, b = resolve(first), resolve(second)
    return (a == b if a and b else None), overlap


def audit(engine, rows):
    counts = Counter()
    for word, pos, first, second, same in rows:
        answer, overlap = predict(engine, word, pos, first, second)
        kind = "same" if same else "different"
        counts["pairs"] += 1
        counts[kind] += 1
        counts["masked_pairs"] += overlap
        counts["missing"] += answer is None
        counts["correct"] += answer == same
        counts[kind + "_correct"] += answer == same
    return dict(counts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--split", choices=("dev", "test"), default="dev")
    parser.add_argument("--without-senses", action="store_true", help="Disable optional sentence reranking")
    args = parser.parse_args()
    with LexCore(use_senses=not args.without_senses) as engine:
        print(args.split, engine.data_profile, audit(engine, cases(args.archive, args.split)))
