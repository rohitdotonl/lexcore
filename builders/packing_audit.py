"""Compare two metadata files by spelling pairs and ranked correction results."""
import argparse
from contextlib import closing
from pathlib import Path
from random import Random
import sqlite3
from statistics import median, quantiles
from time import perf_counter

from lexcore.spelling import correct
from .packing import TABLES


def check(source, candidate, count):
    with closing(sqlite3.connect(source.resolve().as_uri() + "?mode=ro", uri=True)) as old, closing(
            sqlite3.connect(candidate.resolve().as_uri() + "?mode=ro", uri=True)) as new:
        totals = {}
        for name, (x, y, _) in TABLES.items():
            sql = f"SELECT {x},{y} FROM {name} ORDER BY {x},{y}"
            total = 0
            for left, right in zip(old.execute(sql), new.execute(sql), strict=True):
                if left != right:
                    raise ValueError(f"Different {name} rows")
                total += 1
            totals[name] = total
        rng = Random(5047)
        words = [w for w, in old.execute("SELECT word FROM vocab ORDER BY id")
                 if w.isalpha() and 5 <= len(w) <= 14]
        times = {old: [], new: []}
        for i, word in enumerate(rng.sample(words, count)):
            pos = rng.randrange(1, len(word) - 1)
            typo = word[:pos] + word[pos+1:]
            results = []
            for db in ((old, new) if i % 2 else (new, old)):
                start = perf_counter()
                results.append(correct(db, typo))
                times[db].append(1000 * (perf_counter() - start))
            if results[0] != results[1]:
                raise ValueError(f"Different suggestions for {typo}")
        return totals, [(round(median(t), 2), round(quantiles(t, n=20)[18], 2))
                        for t in times.values()]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--count", type=int, default=300)
    args = parser.parse_args()
    if args.count < 2:
        parser.error("At least two cases are required")
    print(check(args.source, args.candidate, args.count))
