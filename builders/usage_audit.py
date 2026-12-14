"""Measure usage note availability and combined labels over the local study list."""

from collections import Counter

from lexcore import LexCore, usage

ORIGINAL = frozenset(
    ["transitive", "intransitive", "countable", "uncountable", "plural", "attributive", "predicative", "informal", "formal"]
)


def audit(reader):
    totals = Counter()
    for word in reader.study_words():
        result = reader.lookup(word, fields=["tags", "usageLabels"])
        for group in result.get("groups", []):
            for sense in group["senses"]:
                tags = sense["tags"]
                totals["senses"] += 1
                totals["tagged"] += bool(tags)
                totals["before"] += bool(ORIGINAL.intersection(tags))
                totals["after"] += bool(usage.guidance(tags))
                totals["rewritten_labels"] += sense["usageLabels"] != tags
                for pair, title, _ in usage.BOTH:
                    totals[title] += set(tags).issuperset(pair)
    return dict(totals)


if __name__ == "__main__":
    with LexCore() as engine:
        print(engine.data_profile, audit(engine))
