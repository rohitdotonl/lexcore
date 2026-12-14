"""Count visible first readings in the installed dictionary without changing it."""
from collections import Counter
from contextlib import closing
import sqlite3

from lexcore import LexCore, core, defaults


def frequent_words(engine):
    for (word,) in engine.db.execute("SELECT word FROM frequency WHERE zipf >= 400"):
        if word.isalpha():
            yield word


def report(engine):
    words = engine.study_words()
    sources = Counter()
    clean = 0
    for word in words:
        groups = engine.lookup(word, example_limit=None)["groups"]
        if not groups:
            continue
        sense = groups[0]["senses"][0]
        if aid := sense.get("explanation"):
            sources[aid["source"]] += 1
        clean += any(
            not any(core.example_quality(line, sense["exampleSources"], display=True)[:2])
            for line in sense["examples"]
        )

    low = total = 0
    for word in frequent_words(engine):
        result = engine.lookup(word, fields=["tags"])
        if result.get("groups") and result["word"].casefold() == word.casefold():
            total += 1
            low += bool(core.LOW_PRIORITY.intersection(result["groups"][0]["senses"][0]["tags"]))

    print(f"Study explanations: {sum(sources.values())} / {len(words)}")
    for source in ("lexcore-ai", "simple", "lexcore-rule"):
        print(f"  {source}: {sources[source]}")
    print(f"Clean modern examples: {clean} / {len(words)}")
    print(f"Default overrides: {len(defaults.FIRST)}")
    print(f"Low-priority first readings (Zipf >= 4.0): {low} / {total}")
    print(f"Confused pairs: {len(core.CONFUSED)}")
    path = engine.directory / "clusters.sqlite3"
    if path.is_file():
        with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as db:
            words, senses = db.execute("SELECT count(DISTINCT word), count(*) FROM clusters").fetchone()
        print(f"Clusters: {words} words, {senses} senses")
    else:
        print("Clusters: not installed")


if __name__ == "__main__":
    with LexCore() as reader:
        report(reader)
