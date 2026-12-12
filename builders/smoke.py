import json
import random
from pathlib import Path

from lexcore import LexCore, core, normalized

engine = LexCore()
db = engine.db


def lookup(w):
    return engine.lookup(w)


if engine.data_profile == "oewn":
    assert lookup("dictionary")["groups"][0]["senses"][0]["source"] == "oewn"
    assert lookup("give up")["groups"]
    assert "affect" in lookup("affec")["suggestions"]
else:
    assert lookup(" break   the ice ")["groups"][0]["pos"] == "idiom"
    assert lookup("make a decision")["groups"][0]["pos"] == "collocation"
    assert (
        lookup("lead")["groups"][0]["regions"][0]["ipa"]
        != lookup("lead")["groups"][1]["regions"][0]["ipa"]
    )
    assert lookup("take for granted")["groups"][0]["senses"][0]["examples"]
    assert lookup("recieve")["word"] == "receive" and lookup("went")["word"] == "go"
    assert "decide" in lookup("decision")["family"]
    assert "make a decision" in lookup("decision")["combinations"]
    assert "affect" in lookup("affec")["suggestions"]
    assert "on the fence" in core.prefix(db, "on the")
    assert "bank" in lookup("bank")["groups"][0]["senses"][0]["examples"][0]
    assert lookup("fair")["groups"][0]["senses"][0]["summary"].startswith("Treating")
    assert lookup("charge")["groups"][0]["senses"][0]["summary"].startswith("To ask")
    assert lookup("smokeless")["groups"][0]["senses"][0]["definition"] == "Without smoke."
for x in ("a/b", "two; words", "!!!", "a" * 81, "\x00", ""):
    assert not normalized(x)
if Path("pairs.json").is_file():
    notes = set()
    for row in json.loads(Path("pairs.json").read_text())["data"]:
        r = lookup(row["word"])
        if r.get("confused"):
            notes.add(tuple(r["confused"]["terms"]))
    print("notes", len(notes))
rand = random.Random(17)
sample = "usage_hints" if engine.data_profile == "oewn" else "supplements"
for table, where in [(sample, "1"), ("entries", "instr(key,' ')>0")]:
    words = rand.sample(
        [row[0] for row in db.execute("select key from " + table + " where " + where)],
        2000,
    )
    for word in words:
        r = lookup(word)
        assert r.get("groups") and all(g["senses"] for g in r["groups"]), word
        assert all(len(s["examples"]) <= 3 for g in r["groups"] for s in g["senses"])
print("4000 entries OK")
