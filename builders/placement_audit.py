"""Review imported sentences offline. Model disagreement is a flag, never a correction."""
import argparse
from collections import Counter
import json
from unittest.mock import patch
import zlib

from lexcore import LexCore, core, example_review, identifier, ranking


def placements(reader, provider):
    for word, data in reader.db.execute("select key,data from supplements order by key"):
        if not word.isalpha():
            continue
        items = json.loads(zlib.decompress(data))[0]
        if not any(row[0] == provider and row[3] for row in items):
            continue
        entry = reader.lookup(word, exact=True, example_limit=None)
        for group in entry.get("groups", []):
            for sense in group["senses"]:
                for line in sense["examples"]:
                    if sense["exampleSources"].get(line) == provider:
                        yield word, group["pos"], line, sense, len(group["senses"])


def check(reader, word, pos, sentence, old, provider):
    def masked(db, key, category, pairs, context, model=None):
        for sense, _ in pairs:
            sense["examples"] = [
                text for text in sense["examples"]
                if text.casefold() != sentence.casefold() and sense["exampleSources"].get(text) != provider
            ]
        ranking.order(db, key, category, pairs, context, model)

    with patch.object(core, "order", masked):
        result = reader.lookup(word, exact=True, pos=pos, context=sentence)
    if reader.sense_model.disabled:
        raise RuntimeError("Offline sense model failed")
    if not result.get("groups"):
        return None
    senses = result["groups"][0]["senses"]
    original = next((s for s in senses if s["id"] == old), None)
    if not original:
        return None
    best = senses[0]
    return best, best.get("contextScore", 0) - original.get("contextScore", 0)


def audit(reader, show=False, provider="simple"):
    counts = Counter()
    for word, pos, line, source, size in placements(reader, provider):
        counts["placements"] += 1
        if size < 2:
            continue
        counts["ambiguous"] += 1
        result = check(reader, word, pos, line, source["id"], provider)
        if result is None:
            counts["unavailable"] += 1
            continue
        candidate, gap = result
        if gap >= 17:
            counts["flagged"] += 1
            if show:
                print(word, pos, identifier(line), line, source["definition"], candidate["definition"], sep="\t")
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--show", action="store_true", help="Show source text locally for review")
    parser.add_argument("--original", action="store_true", help="Evaluate before editorial corrections")
    parser.add_argument("--source", choices=("simple", "wn"), default="simple")
    args = parser.parse_args()
    with LexCore() as engine, patch.dict(example_review.LINKS, clear=args.original):
        if not engine.sense_model or engine.data_profile != "enriched":
            parser.error("Requires enriched data and --senses")
        print(dict(audit(engine, args.show, args.source)))
