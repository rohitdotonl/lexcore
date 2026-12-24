"""Compare masked phrase choices when the lexical leader has an older usage label."""
from collections import Counter
from unittest.mock import patch

from lexcore import LexCore, core, contextual, phrase_ranking, ranking, spelling
from .phrase_sense_audit import examples, normalize


def audit(reader, rows):
    counts = Counter()
    for phrase, form, sentence, targets, split in rows:
        separated = set()
        links = spelling.expressions(reader.db, form, sentence, separated=separated)
        if not links or links[0] != phrase:
            continue
        counts["first_candidate"] += 1
        excluded = normalize(sentence)

        def mask(db, key, pos, pairs, context, model=None):
            for sense, _ in pairs:
                sense["examples"] = [x for x in sense["examples"] if normalize(x) != excluded]
            ranking.order(db, key, pos, pairs, context, model)

        def lookup(model):
            evidence = sentence if model else spelling.phrase_context(reader.db, phrase, sentence)
            result = core.lookup(reader.db, phrase, exact=True, context=evidence, model=reader._vectors(),
                                 sense_model=model, separated=phrase in separated)
            return result["groups"][0]["senses"][0]

        with patch.object(core, "order", mask):
            old = lookup(None)
            if not contextual.OLDER_USAGE.intersection(old["tags"]):
                continue
            with patch.object(phrase_ranking, "reconsider_older_phrase", lambda *args: None):
                before = lookup(reader.sense_model)
            after = lookup(reader.sense_model)
        if reader.sense_model.failed:
            raise RuntimeError("Model failed")
        a = before["id"] in targets
        b = after["id"] in targets
        counts["older"] += 1
        counts["before"] += a
        counts["after"] += b
        counts["gains"] += b and not a
        counts["losses"] += a and not b
        counts["changed_both_wrong"] += before["id"] != after["id"] and not (a or b)
    return dict(counts)


if __name__ == "__main__":
    with LexCore() as engine:
        if not engine.sense_model or not engine._vectors() or engine.data_profile != "enriched":
            raise ValueError("Requires enriched data and --senses")
        for half in (0, 1):
            print(half, audit(engine, examples(engine, half)), flush=True)
