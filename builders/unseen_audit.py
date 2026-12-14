"""A local, word-disjoint transfer check using an unused part of WiC 1.0."""
import argparse
from collections import defaultdict
import hashlib
from pathlib import Path

from lexcore import LexCore
from . import mcl_audit, wic_audit, dwug_audit


def select(rows, excluded):
    by_word = defaultdict(list)
    for row in rows:
        word = row[0].casefold()
        if word.isascii() and word.isalpha() and word not in excluded:
            by_word[word].append(row)
    # One pair per word. The selection reads no labels.
    for word in sorted(by_word):
        yield min(by_word[word], key=lambda r: hashlib.sha256("\0".join(r[:4]).encode()).digest())


def cases(engine, wic, mcl, dwug):
    excluded = set(engine.study_words())
    for dataset, path in [(wic_audit, wic), (mcl_audit, mcl)]:
        for split in ("test", "dev"):
            excluded.update(row[0].casefold() for row in dataset.cases(path, split))
    excluded.update(row[0] for row in dwug_audit.tables(dwug))
    yield from select(wic_audit.cases(wic, "train"), excluded)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("wic", "mcl", "dwug"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    with LexCore() as engine:
        if not engine.sense_model or engine.data_profile != "enriched":
            parser.error("Requires enriched data and --senses")
        result = wic_audit.audit(engine, cases(engine, args.wic, args.mcl, args.dwug))
        if engine.sense_model.disabled:
            raise RuntimeError("Model unavailable")
        print(result)
