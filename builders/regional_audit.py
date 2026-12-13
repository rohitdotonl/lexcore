"""Audit first readings of known regional pairs. Homonyms may differ."""
from collections import Counter
from lexcore import LexCore, core


def audit(engine):
    counts = Counter()
    for uk, us in core.REGIONAL.items():
        parts = []
        for key, partner, other in ((uk, us, "US"), (us, uk, "UK")):
            entry = engine.lookup(key)
            if not entry.get("groups"):
                continue
            first = entry["groups"][0]
            parts.append(first["pos"])
            sense = first["senses"][0]
            counts["lookups"] += 1
            counts["examples"] += bool(sense["examples"])
            counts["three examples"] += len(sense["examples"]) == 3
            counts["redirects"] += core.spelling_redirect(sense, partner)
            counts["opposite label"] += other in sense["tags"]
            counts["both IPA"] += {"UK", "US"} <= {r["region"] for r in sense["regions"] if r["ipa"]}
        if len(parts) == 2:
            counts["pairs"] += 1
            counts["same default POS"] += parts[0] == parts[1]
    return dict(counts)


if __name__ == "__main__":
    with LexCore() as engine:
        print(audit(engine))
