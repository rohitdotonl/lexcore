"""Verify supporting gloss links against the installed read-only dictionary."""
from collections import Counter
import json
import zlib

from lexcore import LexCore, vocabulary


def candidates(db):
    words = set()
    for word, payload in db.execute("select key,entry from entries"):
        if not word.isalpha():
            continue
        entry = json.loads(zlib.decompress(payload) if isinstance(payload, bytes) else payload)
        rule = vocabulary.COMPLEMENTS.get(entry["pos"])
        if rule and any(rule[1].fullmatch(s["definition"]) for s in entry["senses"]):
            words.add(word)
    return words


def audit(engine):
    linked = set()
    counts = Counter()
    for word in sorted(candidates(engine.db)):
        result = engine.lookup(word, exact=True, fields=["glossReading"], example_limit=0)
        if result.get("key") != word:
            continue
        for group in result["groups"]:
            for sense in group["senses"]:
                if not (link := sense.get("glossReading")):
                    continue
                target = engine.lookup(link["word"], pos=link["pos"], exact=True,
                                       fields=["definition", "source"], example_limit=0)
                if target.get("key") != link["word"] or not any(
                    all(item[k] == link[k] for k in ("id", "definition", "source"))
                    for g in target["groups"] if g["pos"] == link["pos"] for item in g["senses"]
                ):
                    raise ValueError((word, link))
                linked.add(word)
                counts[group["pos"]] += 1
    print(engine.data_profile, len(linked), "headwords", counts.total(), "links", dict(counts))


if __name__ == "__main__":
    with LexCore() as reader:
        audit(reader)
