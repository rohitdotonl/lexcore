"""Measure recovery among the first few definitions and stratify by score lead."""
import argparse
from collections import Counter, defaultdict

from lexcore import LexCore
from .context_audit import ranked_groups
from .grammar_audit import held_out


def classify(groups, target, pos):
    """Compare scores within the selected grammatical category only."""
    if not groups:
        return "missing", None
    first = groups[0]
    senses = first["senses"]
    if not senses:
        return "missing", None
    if len(senses) == 1:
        band = "one reading"
    else:
        gap = round(senses[0]["contextScore"] - senses[1]["contextScore"], 3)
        band = ("pinned" if gap < 0 else "tie" if gap == 0 else "under 2" if gap < 2 else
                "2 to under 5" if gap < 5 else "5 or more")
    rank = next((i for i, s in enumerate(senses, 1) if s["id"] == target), None)
    return band, rank if first["pos"] == pos else None


def audit(engine, bucket):
    if not engine.grammar_weights:
        raise ValueError("Requires enriched data with grammar weights")
    counts = defaultdict(Counter)
    for word, single, labels, cases in held_out(engine, bucket):
        for target, sentence in cases.items():
            groups = ranked_groups(engine, word, sentence)
            band, rank = classify(groups, target, labels[target])
            for key in ("all", "one category" if single else "multiple categories", band):
                row = counts[key]
                row["cases"] += 1
                row["correct_pos"] += bool(groups and groups[0]["pos"] == labels[target])
                for k in (1, 2, 3, 5):
                    row[f"top{k}"] += rank is not None and rank <= k
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bucket", type=int, choices=(0, 1), default=0)
    args = parser.parse_args()
    with LexCore() as engine:
        for name, counts in sorted(audit(engine, args.bucket).items()):
            print(args.bucket, name, dict(counts))
