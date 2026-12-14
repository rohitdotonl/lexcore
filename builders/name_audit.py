"""Binary proper-name recovery on words with competing lower-case entries."""
import argparse
from collections import Counter
from hashlib import file_digest
from pathlib import Path

from lexcore import LexCore, core
from .names import tokens
from .pos_audit import SPLITS


def audit(engine, path):
    with path.open("rb") as raw:
        if file_digest(raw, "sha256").hexdigest() not in SPLITS.values():
            raise ValueError("Use a pinned English development or test file")
    counts = Counter()
    with path.open(encoding="utf-8") as lines:
        for form, _, _, sentence, proper in tokens(lines):
            word = form.lower()
            rows = core.decoded_entries(engine.db.execute(
                "select word,entry from entries where key=?", (word,)
            ))
            if not any(r["spelling"] == word and r["pos"] != "name" for r in rows):
                continue
            if any(r["spelling"] == word and r["pos"] == "name" for r in rows):
                continue
            names = {r["spelling"] for r in rows if r["pos"] == "name"}
            if not names:
                continue
            counts["cases"] += 1
            counts["proper"] += proper
            # Lower-case forms and forms absent from the source are never promoted.
            if form not in names:
                continue
            result = engine.lookup(word, context=sentence, exact=True, limit=1, example_limit=0)
            groups = result.get("groups", [])
            predicted = bool(groups and groups[0]["pos"] == "name")
            counts["correct_promotions"] += predicted and proper
            counts["wrong_promotions"] += predicted and not proper
            counts["proper_available"] += proper and any(g["pos"] == "name" for g in groups)
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", type=Path, nargs="+")
    args = parser.parse_args()
    with LexCore(use_senses=False, use_syntax=True) as reader:
        if len(reader.syntax_model or ()) != 3:
            parser.error("Rebuild the syntax model with --syntax")
        total = Counter()
        for path in args.files:
            result = audit(reader, path)
            print(path.name, dict(result), flush=True)
            total.update(result)
        print("Total", dict(total))
