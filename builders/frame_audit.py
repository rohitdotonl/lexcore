"""Count whole-gloss rewrites before lookup filtering and deduplication."""
from collections import Counter
import json
from lexcore import LexCore, codec
from lexcore.explanations import simplify


def audit(engine):
    counts = Counter()
    for key, blob in engine.db.execute("select key,entry from entries order by key"):
        entry = json.loads(codec.unpack(blob))
        for sense in entry["senses"]:
            if simplify(entry["pos"], sense["definition"]):
                counts[key] += 1
    return counts


if __name__ == "__main__":
    with LexCore() as engine:
        matches = audit(engine)
        print(f"{engine.data_profile}: {sum(matches.values())} raw senses across {len(matches)} keys")
        exposed = Counter()
        for word in matches:
            result = engine.lookup(word, fields=["explanation"], example_limit=0)
            if result.get("key") != word:
                continue
            for group in result["groups"]:
                for sense in group["senses"]:
                    if sense.get("explanation", {}).get("source") == "lexcore-rule":
                        exposed[word] += 1
        print(f"{sum(exposed.values())} exposed senses across {len(exposed)} resolved keys")
