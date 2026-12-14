"""Test the same example with both spellings of a shared regional reading."""
import argparse
from collections import Counter
from itertools import chain
import re
from unittest.mock import patch

from lexcore import LexCore, core, ranking
from .spelling_audit import candidates


def cases(engine, uk, us):
    # Restrict the task to senses that are present with exactly the same gloss.
    definitions = []
    examples = {}
    for word in (uk, us):
        entry = engine.lookup(word, exact=True, example_limit=None)
        readings = set()
        for group in entry.get("groups", []):
            for sense in group["senses"]:
                if sense.get("inflection"):
                    continue
                target = (group["pos"], sense["definition"])
                readings.add(target)
                for line in sense["examples"]:
                    if sense["exampleSources"].get(line) != "lexcore-ai":
                        examples.setdefault(line.casefold(), set()).add(target)
        definitions.append(readings)
    shared = definitions[0] & definitions[1]
    pattern = re.compile(r"\b(?:" + re.escape(uk) + "|" + re.escape(us) + r")\b")
    seen = set()
    for line, targets in examples.items():
        if (len(targets) != 1 or not targets <= shared or not 4 <= len(line.split()) <= 24
                or len(pattern.findall(line)) != 1 or re.search(r"\[|…|\n", line)):
            continue
        target = next(iter(targets))
        if target not in seen and sum(pos == target[0] for pos, _ in shared) > 1:
            seen.add(target)
            yield target, pattern.sub(uk, line), pattern.sub(us, line)


def predict(engine, word, line, excluded):
    def masked(db, key, pos, pairs, context, model=None):
        for s, _ in pairs:
            s["examples"] = [e for e in s["examples"] if e.casefold() not in excluded]
        ranking.order(db, key, pos, pairs, context, model)

    with patch.object(core, "order", masked):
        first = engine.lookup(word, exact=True, context=line, limit=1)["groups"][0]
        return first["pos"], first["senses"][0]["definition"]


def audit(engine, pairs):
    counts = Counter()
    for uk, us in pairs:
        for target, left, right in cases(engine, uk, us):
            a = predict(engine, uk, left, {left, right})
            b = predict(engine, us, right, {left, right})
            counts["cases"] += 1
            counts["agreement"] += a == b
            counts["uk"] += a == target
            counts["us"] += b == target
            counts["both"] += a == b == target
    return dict(counts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--without-senses", action="store_true", help="Disable optional sentence reranking")
    args = parser.parse_args()
    with LexCore(use_senses=not args.without_senses) as engine:
        if not engine.grammar_weights:
            raise ValueError("Requires enriched dictionary with grammar weights")
        pairs = list(chain(core.REGIONAL.items(), candidates(engine)))
        with patch.object(core, "paired_sentence", return_value=""):
            print("separate", audit(engine, pairs))
        print("combined", audit(engine, pairs))
