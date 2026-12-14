"""Can LexCore recover a reading from one of its own held-out examples?"""
import argparse
from collections import Counter
import os
import re
from unittest.mock import patch

from lexcore import LexCore, core
from lexcore.ranking import order


def ranked_groups(engine, word, sentence, limit=None):
    # Do not let the sentence being tested vote for itself in the ranking.
    def without_sentence(db, key, pos, pairs, context, model=None):
        for s, _ in pairs:
            s["examples"] = [e for e in s["examples"] if e.casefold() != sentence.casefold()]
        order(db, key, pos, pairs, context, model)

    with patch.object(core, "order", without_sentence):
        return engine.lookup(word, context=sentence, limit=limit).get("groups", [])


def first_reading(engine, word, sentence):
    groups = ranked_groups(engine, word, sentence, limit=1)
    return groups[0]["senses"][0] if groups else {}


def predict(engine, word, sentence):
    return first_reading(engine, word, sentence)["id"]


def audit(engine, maximum=2500, words=None):
    counts = Counter()
    for word in engine.study_words() if words is None else words:
        result = engine.lookup(word, example_limit=None)
        if result.get("key") != word:
            continue
        senses = [s for g in result["groups"] for s in g["senses"] if not s.get("inflection")]
        if len(senses) < 2:
            continue
        seen = Counter(line.casefold() for s in senses for line in s["examples"])
        for s in senses:
            line = next((x for x in s["examples"] if seen[x.casefold()] == 1
                         and s["exampleSources"].get(x) != "lexcore-ai"
                         and 4 <= len(x.split()) <= 24 and x.endswith((".", "?", "!"))
                         and re.search(r"\b" + re.escape(word) + r"\b", x, re.I)
                         and not re.search(r"\[|…|\n", x)), None)
            if line is None:
                continue
            default = result["groups"][0]["senses"][0]["id"]
            counts["cases"] += 1
            counts["default"] += default == s["id"]
            counts["context"] += predict(engine, word, line) == s["id"]
            if counts["cases"] >= maximum:
                return counts
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--without-senses", action="store_true", help="Disable optional sentence reranking")
    args = parser.parse_args()
    with LexCore(use_senses=not args.without_senses) as engine:
        score = audit(engine)
        line = (f"Held-out example check ({engine.data_profile}) — {score['cases']} sentences, "
                f"{score['default']} default matches, {score['context']} contextual matches.")
        print(line)
        if path := os.getenv("GITHUB_STEP_SUMMARY"):
            with open(path, "a") as output:
                print(line, file=output)
