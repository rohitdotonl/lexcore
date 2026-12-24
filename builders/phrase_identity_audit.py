"""Check that following a dictionary example leads to its own reading."""
from collections import Counter
from unittest.mock import patch

from lexcore import LexCore, phrase_ranking
from .phrase_sense_audit import sample


def audit(engine, rows):
    counts = Counter()
    for phrase, _, line, targets, _ in rows:
        if len(targets) != 1:
            continue
        context = line.rstrip(".!?")

        def first():
            page = engine.lookup(phrase, exact=True, context=context, limit=1)
            if engine.sense_model.failed:
                raise RuntimeError("Offline phrase model failed")
            return page["groups"][0]["senses"][0]["id"] in targets

        with patch.object(phrase_ranking, "phrase_example", lambda *args: None):
            a = first()
        b = first()
        counts["cases"] += 1
        counts["before"] += a
        counts["after"] += b
        counts["gain"] += b and not a
        counts["loss"] += a and not b
    return dict(counts)


if __name__ == "__main__":
    with LexCore() as reader:
        if not reader.sense_model or not reader._vectors() or reader.data_profile != "enriched":
            raise ValueError("Requires enriched data and --senses")
        print(audit(reader, sample(reader, 1, 500)))
