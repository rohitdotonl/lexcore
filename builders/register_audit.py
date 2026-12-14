"""Measure sentence-style reranking against the same fixed reserved IDs."""
import argparse
import csv
from hashlib import file_digest
from io import TextIOWrapper
from pathlib import Path
from zipfile import ZipFile
from collections import Counter
from unittest.mock import patch

from lexcore import LexCore, example_review, register
from .dwug_audit import DIGEST
from . import wic_audit
from .register import samples
from .context_audit import predict
from .grammar_audit import held_out


def audit(reader, bucket):
    model = reader.sense_model
    if not model or not model.register_weights or not reader._vectors() or not reader.grammar_weights:
        raise ValueError("Install --senses and rebuild the local register model")
    with LexCore(reader.directory, use_senses=False) as baseline:
        with patch.dict(example_review.LINKS, clear=True):
            rows = list(held_out(baseline, bucket))
    counts = Counter()
    for word, _, labels, cases in rows:
        for target, sentence in cases.items():
            with patch.object(model, "register_weights", {}):
                before = predict(reader, word, sentence)
            after = predict(reader, word, sentence)
            if model.disabled:
                raise RuntimeError("Offline model failed during evaluation")
            counts["cases"] += 1
            counts["before"] += before == target
            counts["after"] += after == target
            if before != after:
                result = "gain" if after == target else "loss" if before == target else "neither"
                counts[result] += 1
                counts[labels[target] + "_" + result] += 1
    return counts


def periods(reader, path):
    """Check the style signal alone, without using publication dates for ranking."""
    weights = reader.sense_model.register_weights
    counts = Counter()
    with path.open("rb") as stream:
        if file_digest(stream, "sha256").hexdigest() != DIGEST:
            raise ValueError("Expected DWUG EN 3.0.0")
        with ZipFile(stream) as data:
            for name in data.namelist():
                if not name.startswith("dwug_en/data/") or not name.endswith("/uses.csv"):
                    continue
                with data.open(name) as raw, TextIOWrapper(raw, encoding="utf-8") as lines:
                    for row in csv.DictReader(lines, delimiter="\t", quoting=csv.QUOTE_NONE):
                        group = row["grouping"]
                        text = row["context"]
                        features = register.features(row["lemma"], text)
                        score = sum(weights.get(k, 0) for k in features)
                        counts[group + "_rows"] += 1
                        counts[group + "_modern"] += score < -2 and not register.EARLY.search(text)
    return counts


def nonoverlapping_rows(reader, path):
    """Filter WiC pairs with either sentence appearing in register training."""
    seen = {tuple(wic_audit.normalize(line)) for _, line, _ in samples(reader)}
    for row in wic_audit.cases(path, "test"):
        if not any(tuple(wic_audit.normalize(text)) in seen for text in row[2:4]):
            yield row


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--bucket", type=int, choices=(0, 1))
    mode.add_argument("--periods", type=Path, help="Local DWUG EN archive")
    mode.add_argument("--wic", type=Path, help="Exclude exact training overlaps from the WiC test")
    args = parser.parse_args()
    with LexCore() as engine:
        if not engine.sense_model or not engine.sense_model.register_weights:
            parser.error("Rebuild the local model with --senses")
        if args.wic:
            rows = list(nonoverlapping_rows(engine, args.wic))
            with patch.object(engine.sense_model, "register_weights", {}):
                print("before", wic_audit.audit(engine, rows), flush=True)
            print("after", wic_audit.audit(engine, rows))
            if engine.sense_model.disabled:
                raise RuntimeError("Offline model failed during evaluation")
        elif args.periods:
            print(periods(engine, args.periods))
        else:
            print(args.bucket, audit(engine, args.bucket))
