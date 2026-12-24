"""Compare exact lookups with automatic spelling links enabled and disabled."""
from collections import Counter
from unittest.mock import patch

from lexcore import LexCore, core, regional


def candidates(engine):
    for word, in engine.db.execute("select distinct key from entries order by key"):
        if word in core.FIXED_PARTNERS:
            continue
        partner, region = core.spelling_candidate(word)
        if region != "US":
            continue
        entries = core.decoded_entries(core.entry_rows(engine.db, word))
        if core.spelling_pair(engine.db, word, entries)[0]:
            yield word, partner


def first(result, partner):
    group = result["groups"][0]
    sense = group["senses"][0]
    return dict(pointer=core.spelling_redirect(sense, partner),
                example=bool(sense["examples"]), three=len(sense["examples"]) >= 3,
                ipa={"UK", "US"} <= {r["region"] for r in sense["regions"] if r["ipa"]},
                definition=sense["definition"])


def audit(engine):
    counts = Counter()
    for left, right in candidates(engine):
        counts["pairs"] += 1
        for word, partner in ((left, right), (right, left)):
            counts["lookups"] += 1
            with patch.object(regional, "spelling_candidate", return_value=("", "")):
                before = first(engine.lookup(word, exact=True), partner)
            result = engine.lookup(word, exact=True)
            after = first(result, partner)
            counts["asymmetric"] += result["variant"] != partner
            counts["changed substantive gloss"] += (
                not before["pointer"] and before["definition"] != after["definition"])
            for field in ("pointer", "example", "three", "ipa"):
                counts["old " + field] += before[field]
                counts["new " + field] += after[field]
                counts["lost " + field] += before[field] and not after[field]
    return dict(counts)


if __name__ == "__main__":
    with LexCore() as engine:
        print(audit(engine))
