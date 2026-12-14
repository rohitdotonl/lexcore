"""Recover the noun reading from a masked example containing a verified plural."""
import argparse
from collections import Counter
import re
from unittest.mock import patch

from lexcore import LexCore, plurals
from .context_audit import ranked_groups
from .grammar import partition
from .plural_audit import candidates


def examples(form, senses):
    pattern = re.compile(r"(?<![\w-])" + re.escape(form) + r"(?![\w-])", re.I)
    seen = Counter(line.casefold() for s in senses for line in s["examples"])
    for sense in senses:
        if sense.get("inflection"):
            continue
        for line in sense["examples"]:
            if (seen[line.casefold()] == 1 and sense["exampleSources"][line] != "lexcore-ai"
                    and 4 <= len(line.split()) <= 26 and line.endswith((".", "?", "!"))
                    and len(pattern.findall(line)) == 1):
                yield sense["id"], line
                break


def audit(reader, half):
    counts = Counter()
    for form in candidates(reader):
        result = reader.lookup(form, example_limit=None)
        if result.get("match") != "lemma" or partition(result["key"]) % 2 != half:
            continue
        senses = [s for g in result["groups"] if g["pos"] == "noun" for s in g["senses"]]
        if len(senses) < 2 or not any("uncountable" in s["tags"] for s in senses):
            continue
        for target, line in examples(form, senses):
            with patch.object(plurals, "refine", lambda *args: None):
                old = ranked_groups(reader, form, line)[0]
            new = ranked_groups(reader, form, line)[0]
            if reader.sense_model.disabled or old["pos"] != new["pos"]:
                raise RuntimeError("Model failure or unexpected category change")
            before, after = (g["senses"][0]["id"] for g in (old, new))
            counts["cases"] += 1
            counts["noun"] += new["pos"] == "noun"
            counts["before"] += before == target
            counts["after"] += after == target
            if before != after:
                counts["gain" if after == target else "loss" if before == target else "neither"] += 1
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--half", type=int, choices=(0, 1), required=True)
    args = parser.parse_args()
    with LexCore() as engine:
        if engine.data_profile != "enriched" or not engine.sense_model:
            parser.error("Install --senses")
        print(args.half, audit(engine, args.half))
