"""Check explicit short forms across the dictionary without using spelling guesses."""

import json
import zlib
from collections import Counter

from lexcore import LexCore
from lexcore.vocabulary import SHORT_FORM


def audit(engine):
    counts = Counter()
    keys = set()
    for key, blob in engine.db.execute("select key,entry from entries"):
        for sense in json.loads(zlib.decompress(blob))["senses"]:
            if SHORT_FORM.fullmatch(sense["definition"]):
                keys.add(key)
                break
    for word in sorted(keys):
        result = engine.lookup(word, exact=True, example_limit=0)
        for group in result.get("groups", []):
            for sense in group["senses"]:
                if not SHORT_FORM.fullmatch(sense["definition"]):
                    continue
                counts["eligible"] += 1
                ref = sense.get("reference")
                if not ref:
                    continue
                counts["resolved"] += 1
                target = engine.lookup(ref["word"], pos=group["pos"], exact=True, example_limit=0)
                readings = target["groups"][0]["senses"]
                matches = [s for s in readings if s["id"] == ref["id"]]
                if len(matches) != 1 or matches[0]["definition"] != ref["definition"]:
                    raise ValueError(f"Unresolved sense for {word}")
                counts["multiple"] += len(readings) > 1
                counts["nondefault"] += readings[0]["id"] != ref["id"]
    return dict(counts)


if __name__ == "__main__":
    with LexCore() as reader:
        print(reader.data_profile, audit(reader))
