"""Compare two engines on exactly the same masked dictionary examples."""
import argparse
from collections import Counter, defaultdict
import json
from unittest.mock import patch

from lexcore import LexCore, example_review
from .context_audit import ranked_groups
from .grammar_audit import held_out


def cases(engine):
    with LexCore(engine.directory, use_senses=False) as source:
        with patch.dict(example_review.LINKS, clear=True):
            for bucket in (0, 1):
                for word, single, labels, lines in held_out(source, bucket):
                    for target, sentence in lines.items():
                        yield bucket, word, single, labels[target], target, sentence


def predict(engine, word, sentence):
    groups = ranked_groups(engine, word, sentence)
    if engine.sense_model.disabled:
        raise RuntimeError("Offline model failed")
    if groups and groups[0]["senses"]:
        return groups[0]["senses"][0]["id"]
    return None


def freeze(engine, output):
    # Restore live example links before predicting.
    rows = list(cases(engine))
    if not rows:
        raise ValueError("No reference examples")
    for row in rows:
        print(json.dumps([*row, predict(engine, row[1], row[-1])]), file=output)
    print(json.dumps({"count": len(rows)}), file=output)


def compare(engine, source):
    totals = defaultdict(Counter)
    for line in source:
        row = json.loads(line)
        if isinstance(row, dict):
            if (not totals or row != {"count": totals["all"]["cases"]}
                    or next(source, None) is not None):
                raise ValueError("Invalid case count or trailing data")
            return dict(totals)
        bucket, word, single, pos, target, sentence, old = row
        new = predict(engine, word, sentence)
        for key in ("all", f"bucket {bucket}", pos, "one POS" if single else "multiple POS"):
            counts = totals[key]
            counts["cases"] += 1
            counts["before"] += old == target
            counts["after"] += new == target
            counts["gained"] += old != target == new
            counts["lost"] += old == target != new
    raise ValueError("Incomplete snapshot")


def require_models(reader):
    if (reader.data_profile != "enriched" or not reader.sense_model or not reader.grammar_weights
            or not reader._vectors() or not reader.syntax_model):
        raise ValueError("Use the enriched profile with matching sentence, grammar, vector and syntax models")
    if hasattr(type(reader.sense_model), "register_weights") and not reader.sense_model.register_weights:
        raise ValueError("Missing register weights for this engine")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("freeze", "compare"))
    parser.add_argument("path")
    args = parser.parse_args()
    with LexCore() as reader:
        require_models(reader)
        with open(args.path, "x" if args.action == "freeze" else "r", encoding="utf-8") as stream:
            if args.action == "freeze":
                freeze(reader, stream)
            else:
                for label, result in sorted(compare(reader, stream).items()):
                    print(label, dict(result))
