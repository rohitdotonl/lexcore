"""Check lexical reach on sampled definitions outside the common-word index."""
from collections import Counter
from lexcore import LexCore
from lexcore.discovery import concepts


def audit(engine, maximum=500):
    db = engine._discovery()
    if db is None:
        raise ValueError("Build the discovery index first")
    counts = Counter()
    counts["definitions"], counts["words"] = db.execute(
        "select count(*),count(distinct word) from extended").fetchone()
    rows = db.execute("select word,gloss from extended where rowid % 401=0 order by rowid")
    for word, gloss in rows:
        terms = concepts(gloss)
        if not 4 <= len(terms) <= 9 or word in terms:
            continue
        counts["cases"] += 1
        for label, clue in [("original", gloss), ("shorter", " ".join(terms[1:]))]:
            hits = engine.reverse(clue, limit=5, semantic=False)["results"]
            words = [item["word"] for item in hits]
            counts[label + " first"] += word in words[:1]
            counts[label + " top five"] += word in words
        if counts["cases"] >= maximum:
            break
    return dict(counts)


if __name__ == "__main__":
    with LexCore() as engine:
        print(audit(engine))
