"""Compare final example order on the study list with and without Unicode folding."""
from collections import Counter
from unittest.mock import patch

from lexcore import LexCore, core
from .placement_regression import original_order


def examples(reader, word):
    result = reader.lookup(word, example_limit=None)
    return {s["id"]: s["examples"] for group in result["groups"] for s in group["senses"] if s["examples"]}


def audit(reader):
    counts = Counter()
    for word in reader.study_words():
        with patch.object(core, "reading_examples", original_order):
            old = examples(reader, word)
        current = examples(reader, word)
        if old.keys() != current.keys():
            raise ValueError(f"Changed sense set for {word}")
        counts["words"] += 1
        counts["affected_words"] += old != current
        for key, lines in current.items():
            previous = old[key]
            if sorted(previous) != sorted(lines):
                raise ValueError(f"Changed text for {word}")
            counts["readings"] += 1
            counts["changed_first"] += previous[0] != lines[0]
            counts["changed_top_three"] += previous[:3] != lines[:3]
            for label, line in (("before", previous[0]), ("after", lines[0])):
                counts[label + "_punctuated"] += line.rstrip('”"').endswith((".", "!", "?"))
                counts[label + "_long"] += len(line) > 150
                counts[label + "_long_s"] += "ſ" in line
    return counts


if __name__ == "__main__":
    with LexCore() as engine:
        print(engine.data_profile, audit(engine))
