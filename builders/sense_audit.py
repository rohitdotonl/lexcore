"""Replay the sense pass over the leading category of reserved headwords."""

import argparse
from collections import Counter

from lexcore import LexCore, contextual

from .context_audit import ranked_groups
from .grammar_audit import held_out


def compare(engine, bucket, *, replay=False):
    model = engine.sense_model
    if not model or not engine.grammar_weights or not engine._vectors():
        raise ValueError("Run install.py --full --senses before this audit")
    results = {"single": Counter(), "multiple": Counter()}
    with LexCore(engine.directory, use_senses=False) as baseline:
        for word, single, _, cases in held_out(baseline, bucket):
            counts = results["single" if single else "multiple"]
            for target, sentence in cases.items():
                senses = ranked_groups(baseline, word, sentence)[0]["senses"]
                pairs = [(s, None) for s in senses]
                old = senses[0]["id"] == target
                if replay:
                    counts["ranked"] += contextual.refine(model, pairs, word, sentence)
                else:
                    group = ranked_groups(engine, word, sentence)[0]
                    actual = group["senses"]
                    if alternative := group.get("alternativeId"):
                        counts["offered"] += 1
                        counts["first"] += actual[0]["id"] == target
                        counts["second"] += alternative == target
                    pairs = [(s, None) for s in actual]
                if model.disabled:
                    raise RuntimeError("Offline model failed during evaluation")
                new = pairs[0][0]["id"] == target
                counts["cases"] += 1
                counts["old"] += old
                counts["new"] += new
                counts["gains"] += new and not old
                counts["losses"] += old and not new
                counts["top3"] += any(s["id"] == target for s, _ in pairs[:3])
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bucket", type=int, choices=(0, 1), required=True)
    parser.add_argument("--replay", action="store_true", help="Isolate the raw shortlist step")
    args = parser.parse_args()
    with LexCore() as engine:
        print(args.bucket, compare(engine, args.bucket, replay=args.replay))
