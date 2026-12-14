"""Prepare local blind reviews and score adjudicated answers separately from exact IDs."""

import argparse
from collections import Counter
import hashlib
import json
import random

from lexcore import LexCore
from .context_audit import ranked_groups


def prepare(engine, rows, seed):
    rng = random.Random(seed)
    seen = set()
    output = []
    for row in rows:
        word, sentence = row["word"], row["sentence"]
        key = hashlib.sha256(json.dumps([word, sentence]).encode()).hexdigest()[:20]
        if key in seen:
            raise ValueError(f"Duplicate context {key}")
        seen.add(key)
        choices = [
            {"id": s["id"], "pos": g["pos"], "definition": s["definition"], "tags": s["tags"]}
            for g in ranked_groups(engine, word, sentence) for s in g["senses"]
        ]
        rng.shuffle(choices)
        output.append(dict(key=key, word=word, sentence=sentence, choices=choices, answer=None))
    rng.shuffle(output)
    return output


def score(engine, rows):
    counts = Counter()
    seen = set()
    for row in rows:
        key, answer = row["key"], row["answer"]
        if key in seen:
            raise ValueError(f"Duplicate answer {key}")
        seen.add(key)
        if answer in ("unclear", "missing"):
            counts[answer] += 1
            continue
        allowed = {s["id"] for s in row["choices"]}
        if (not isinstance(answer, list) or not answer or not set(answer) <= allowed
                or len(set(answer)) != len(answer)):
            raise ValueError(f"Unreviewed or invalid answer {key}")
        groups = ranked_groups(engine, row["word"], row["sentence"])
        ids = [s["id"] for g in groups for s in g["senses"]]
        counts["scored"] += 1
        counts["multiple"] += len(answer) > 1
        counts["first"] += bool(ids and ids[0] in answer)
        counts["top5"] += bool(set(ids[:5]).intersection(answer))
    return dict(counts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare", "score"])
    parser.add_argument("path")
    parser.add_argument("--seed", type=int, default=20261214)
    args = parser.parse_args()
    with open(args.path, encoding="utf-8") as stream:
        rows = list(map(json.loads, stream))
    with LexCore(use_senses=args.action == "score") as engine:
        if args.action == "prepare":
            for row in prepare(engine, rows, args.seed):
                print(json.dumps(row, ensure_ascii=False))
        else:
            print(json.dumps(score(engine, rows)))


if __name__ == "__main__":
    main()
