"""Locate the reference reading in the final results for fixed reserved examples."""
import argparse
from collections import Counter
from unittest.mock import patch

from lexcore import LexCore, contextual, example_review
from .context_audit import ranked_groups
from .grammar_audit import held_out


def position(groups, pos, target):
    if not groups or groups[0]["pos"] != pos:
        return "other category"
    group = groups[0]
    for index, sense in enumerate(group["senses"], 1):
        if sense["id"] == target:
            if index == 1:
                return "first"
            if group.get("alternativeId") == target:
                return "preview"
            if index <= 3:
                return "unpreviewed 2–3"
            return "4–8" if index <= 8 else "9+"
    return "missing from leading group"


def audit(engine, bucket, *, older=False):
    with LexCore(engine.directory, use_senses=False) as baseline:
        with patch.dict(example_review.LINKS, clear=True):
            rows = list(held_out(baseline, bucket))
    counts = Counter()
    for word, _, labels, cases in rows:
        for target, sentence in cases.items():
            groups = ranked_groups(engine, word, sentence)
            if not older or (groups and groups[0].get("alternativeId") and
                             contextual.OLDER_USAGE.intersection(groups[0]["senses"][0]["tags"])):
                counts[position(groups, labels[target], target)] += 1
            if engine.sense_model.disabled:
                raise RuntimeError("Offline model failed")
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bucket", type=int, choices=(0, 1), required=True)
    parser.add_argument("--older", action="store_true", help="Only previews after older usage labels")
    args = parser.parse_args()
    with LexCore() as reader:
        if reader.data_profile != "enriched" or not reader.sense_model or not reader.grammar_weights or not reader._vectors():
            raise ValueError("Run install.py --full --senses before this audit")
        print(args.bucket, audit(reader, args.bucket, older=args.older))
