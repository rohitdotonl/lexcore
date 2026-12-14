"""Check the public definitions and recall cues for dependent count nouns."""
from collections import Counter
import json
import zlib

from lexcore import LexCore, plurals


def audit(reader):
    counts = Counter()
    for word, spelling, blob in reader.db.execute("SELECT key,word,entry FROM entries"):
        entry = json.loads(zlib.decompress(blob))
        if entry["pos"] != "noun" or len(entry["senses"]) < 2:
            continue
        entry["provider"] = entry.get("provider") or ("simple/wn" if " " in word else "wiktionary")
        second = entry["senses"][1]
        text = plurals.standalone(second, entry)
        if not text:
            continue
        counts["source"] += 1
        result = reader.lookup(word, exact=True)
        readings = [s for g in result.get("groups", []) if g["pos"] == "noun" for s in g["senses"]]
        match = next((s for s in readings if s.get("displayDefinition") == text), None)
        if not match:
            counts["unresolved"] += 1
            counts["unresolvedCaseVariants"] += spelling != word
            continue
        if match["definition"] != second["definition"]:
            raise ValueError("Source gloss changed")
        counts["display"] += 1
        card = reader.study(word, sense_id=match["id"]).get("card")
        if card and card["sense"].get("displayDefinition") == text:
            counts["study"] += 1
            counts["recall"] += bool(card["recall"])
    return counts


if __name__ == "__main__":
    with LexCore() as engine:
        print(audit(engine))
