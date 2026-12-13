"""Paired first-sense recovery on examples with one attested inflection."""
from collections import Counter
from unittest.mock import patch

from lexcore import LexCore, core
from .context_audit import predict


def audit(engine):
    counts = Counter()
    for word in engine.study_words():
        result = engine.lookup(word, example_limit=None)
        if result.get("key") != word:
            continue
        senses = [(s, g["pos"]) for g in result["groups"] for s in g["senses"]
                  if not s.get("inflection")]
        if len(senses) < 2:
            continue
        labels = {s["id"]: pos for s, pos in senses}
        seen = Counter(x.casefold() for s, _ in senses for x in s["examples"])
        for sense, pos in senses:
            line = next((x for x in sense["examples"] if seen[x.casefold()] == 1
                         and sense["exampleSources"].get(x) != "lexcore-ai"
                         and 4 <= len(x.split()) <= 24 and x.endswith((".", "?", "!"))
                         and core.sentence_form(engine.db, word, x) != x), None)
            if not line:
                continue
            with patch.object(core, "sentence_form", lambda db, key, text: text):
                old = predict(engine, word, line)
            new = predict(engine, word, line)
            target = sense["id"]
            counts["cases"] += 1
            counts["old_pos"] += labels.get(old) == pos
            counts["new_pos"] += labels.get(new) == pos
            counts["old_exact"] += old == target
            counts["new_exact"] += new == target
            counts["gains"] += old != target == new
            counts["losses"] += old == target != new
    return dict(counts)


if __name__ == "__main__":
    with LexCore() as engine:
        print(engine.data_profile, audit(engine))
