"""Check whether comparison links resolve to the displayed sense and wording."""

from collections import Counter

from lexcore import LexCore
from lexcore.comparison import AVOID


def audit(engine):
    counts = Counter()
    for word in engine.study_words():
        card = engine.study(word)["card"]
        counts["words"] += 1
        counts["with_comparison"] += bool(card["alternatives"])
        for alt in card["alternatives"]:
            counts["comparisons"] += 1
            target = engine.lookup(alt["word"])
            groups = target.get("groups", [])
            readings = [(g["pos"], s) for g in groups for s in g["senses"]]
            matches = [s for pos, s in readings if pos == card["pos"] and s["id"] == alt["senseId"]]
            if (
                len(matches) != 1
                or matches[0]["definition"] != alt["definition"]
                or target.get("key") != alt["word"]
            ):
                raise ValueError(f"Unresolved link for {word} to {alt['word']}")
            counts["differs_from_default"] += readings[0][1]["id"] != alt["senseId"]
            counts["flagged_usage"] += bool(AVOID.intersection(alt["tags"]))
            counts["same_definition"] += (
                card["sense"]["definition"].casefold() == alt["definition"].casefold()
            )
            counts["short_enough_for_panel"] += len(alt["definition"]) <= 145
            if len(alt["definition"]) <= 145:
                counts["panel_nondefault"] += readings[0][1]["id"] != alt["senseId"]
    return dict(counts)


if __name__ == "__main__":
    with LexCore() as reader:
        print(reader.data_profile, audit(reader))
