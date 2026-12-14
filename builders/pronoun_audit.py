"""Measure expression links on transitive source examples with a pronoun gap."""
from collections import Counter
import re
from unittest.mock import patch

from lexcore import LexCore, spelling


def cases(engine):
    db = engine.db
    for phrase, in db.execute("SELECT DISTINCT key FROM entries WHERE key LIKE '% %' ORDER BY key"):
        verb, particle = phrase.split(" ", 1)
        if particle not in spelling.RESULT_PARTICLES or not verb.isalpha():
            continue
        if spelling.separation(db, phrase) != "transitive":
            continue
        entry = engine.lookup(phrase, pos="verb", exact=True, example_limit=None)
        lines = {line for group in entry.get("groups", []) for sense in group["senses"]
                 if "transitive" in sense["tags"] for line in sense["examples"]}
        for line in sorted(lines):
            for form, pronoun in re.findall(
                rf"\b([a-z]+) ([a-z]+) {particle}(?=[.!?;:,\n]|$)", line.casefold()
            ):
                if pronoun not in spelling.OBJECT_PRONOUNS:
                    continue
                if form == verb or verb in {r["lemma"] for r in spelling.lemmas(db, form)}:
                    yield phrase, form, f"{form} {pronoun} {particle}", line
                    break


def report(engine, rows):
    counts = Counter()
    phrases = set()
    for phrase, form, query, sentence in rows:
        phrases.add(phrase)
        counts["examples"] += 1
        counts["direct"] += engine.lookup(query).get("key") == phrase
        # Artificial controls. Never count a phrase crossing a sentence break.
        broken = f"{form} {query.split()[1]}. {phrase.split()[1]}."
        counts["crossed_boundary"] += phrase in spelling.expressions(engine.db, form, broken)
        counts["continued"] += spelling.allows_gap(
            engine.db, phrase, query.split()[1:-1], boundary=False
        )
        for name, word in (("verb", form), ("particle", phrase.split()[1])):
            link = engine.lookup(word, context=sentence).get("expression", {})
            counts[name] += link.get("word") == phrase
    counts["phrases"] = len(phrases)
    return dict(counts)


if __name__ == "__main__":
    with LexCore(use_senses=False) as reader:
        if reader.data_profile != "enriched":
            raise ValueError("Requires enriched usage labels")
        rows = list(cases(reader))
        def explicit(db, phrase, gap, *, boundary=True):
            return spelling.separation(db, phrase) == "separable"

        with patch.object(spelling, "allows_gap", explicit):
            print("explicit only", report(reader, rows))
        print("with pronouns", report(reader, rows))
