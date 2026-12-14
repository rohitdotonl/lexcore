"""Paired grammar comparison on unseen headwords with unique example sentences."""
import argparse
from collections import Counter
from itertools import groupby
import os
from lexcore import LexCore
from .grammar import samples
from .context_audit import predict


def reserved(rows, bucket=0):
    if bucket not in (0, 1):
        raise ValueError("Choose a bucket excluded from training")
    train = set()
    held = []
    for split, key, pos, line in rows:
        if split >= 2:
            train.add(line.casefold())
        elif split == bucket:
            held.append((key, pos, line))
    counts = Counter(line.casefold() for _, _, line in held)
    for key, pos, line in held:
        if line.casefold() not in train and counts[line.casefold()] == 1:
            yield key, pos, line


def held_out(engine, bucket):
    """Group by headword and keep at most one unique sentence per reading."""
    for word, rows in groupby(reserved(samples(engine), bucket), key=lambda row: row[0]):
        result = engine.lookup(word, example_limit=None)
        if result.get("key") != word or not result.get("groups"):
            continue
        if len(result["groups"]) == 1:
            if len(result["groups"][0]["senses"]) < 2:
                continue
            single = True
        else:
            single = False
        labels = {}
        for group in result["groups"]:
            for sense in group["senses"]:
                labels[sense["id"]] = group["pos"]
        cases = {}
        for _, pos, line in rows:
            ids = [s["id"] for g in result["groups"] for s in g["senses"]
                   if any(x.casefold() == line.casefold() for x in s["examples"])]
            if len(ids) == 1 and labels[ids[0]] == pos:
                cases.setdefault(ids[0], line)
        if cases:
            yield word, single, labels, cases


def compare(engine, baseline, bucket=0, *, definitions_only=False):
    if definitions_only:
        if not engine._vectors() or not baseline._vectors():
            raise ValueError("Install semantic vectors for this comparison")
        baseline._model.refine_definitions = lambda *args: None
    else:
        baseline.grammar_weights = {}
        if baseline._model is not None:
            baseline._model.sentence_ranking = False
    if not engine.grammar_weights:
        raise ValueError("Build grammar weights first")
    multiple, single = Counter(), Counter()
    for word, one_part, labels, cases in held_out(engine, bucket):
        counts = single if one_part else multiple
        counts["words"] += 1
        for target, line in cases.items():
            old = predict(baseline, word, line)
            new = predict(engine, word, line)
            counts["cases"] += 1
            counts["old_pos"] += labels.get(old) == labels[target]
            counts["new_pos"] += labels.get(new) == labels[target]
            counts["old_exact"] += old == target
            counts["new_exact"] += new == target
            counts["gains"] += old != target == new
            counts["losses"] += old == target != new
    return {"multiple parts of speech": multiple, "single part of speech": single}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bucket", type=int, choices=(0, 1), default=0)
    parser.add_argument("--definitions-only", action="store_true",
                        help="Disable only the final definition comparison in the baseline")
    args = parser.parse_args()
    with LexCore(use_senses=False) as engine, LexCore(use_senses=False) as baseline:
        for label, result in compare(engine, baseline, args.bucket, definitions_only=args.definitions_only).items():
            if not result["cases"]:
                raise ValueError("No evaluation cases")
            report = f"Reserved bucket {args.bucket}, {label} — " + ", ".join(f"{k} {v}" for k, v in result.items())
            print(report)
            if path := os.getenv("GITHUB_STEP_SUMMARY"):
                with open(path, "a") as output:
                    print(report, file=output)
