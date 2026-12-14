"""Audit entries with a single case-only destination through lookup and study."""
from collections import Counter

from lexcore import LexCore, case_alias, core


def audit(engine):
    counts = Counter()
    for word, in engine.db.execute("select distinct key from entries where word <> key"):
        entries = core.decoded_entries(core.entry_rows(engine.db, word))
        spelling = case_alias.target(word, entries)
        if not spelling:
            continue
        counts["pointers"] += 1
        result = engine.lookup(word)
        if result.get("word") != spelling:
            counts["skipped"] += 1
            continue
        counts["canonical"] += 1
        groups = result["groups"]
        first = groups[0]["senses"][0]
        if first["definition"].lower().startswith("alternative "):
            counts["further_pointer"] += 1
            counts["linked"] += bool(first.get("reference"))
        counts["senses"] += sum(len(g["senses"]) for g in groups)
        explicit = engine.lookup(spelling)
        counts["same_first"] += explicit["groups"][0]["senses"][0]["id"] == first["id"]
        card = engine.study(spelling, sense_id=first["id"])["card"]
        counts["study"] += bool(card and card["word"] == spelling and card["sense"]["id"] == first["id"])
        old = core.lookup(engine.db, word, exact=True, follow_case=False)
        for group in old["groups"]:
            for sense in group["senses"]:
                if not case_alias.ALIAS.fullmatch(sense["definition"]):
                    continue
                counts["legacy"] += 1
                card = engine.study(word, sense_id=sense["id"])["card"]
                counts["restored"] += bool(card and card["sense"]["id"] == sense["id"])
    return counts


if __name__ == "__main__":
    with LexCore() as engine:
        print(audit(engine))
