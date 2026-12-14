"""Count source hierarchy links that resolve through the actual public API."""
from collections import Counter
import sqlite3
from contextlib import closing
from lexcore import LexCore


def audit(engine):
    path = engine.directory / "parents.sqlite3"
    counts = Counter()
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as source:
        for word, in source.execute("select distinct word from parents"):
            expected = dict(source.execute("select id,gloss from parents where word=?", (word,)))
            counts["indexed"] += len(expected)
            result = engine.lookup(word, exact=True, fields=["parentDefinition", "displayDefinition"],
                                   example_limit=0)
            if result.get("key") != word:
                continue
            linked = False
            for group in result["groups"]:
                for sense in group["senses"]:
                    if "parentDefinition" not in sense:
                        continue
                    if expected.get(sense["id"]) != sense["parentDefinition"]:
                        raise ValueError((word, sense))
                    linked = True
                    counts["resolved"] += 1
                    counts["expanded"] += "displayDefinition" in sense
            counts["words"] += linked
    return dict(counts)


if __name__ == "__main__":
    with LexCore() as engine:
        print(audit(engine))
