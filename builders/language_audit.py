"""Development checks for title-case English words that denote languages."""
from collections import Counter

from lexcore import LexCore, capitalization

WORDS = """English French Spanish German Dutch Greek Welsh Polish Arabic Italian Portuguese
Danish Japanese Chinese Russian Korean Hindi Thai Romanian Finnish Czech Hebrew Bengali
Hungarian Norwegian Swedish Tamil Gujarati Irish Turkish Persian Urdu Punjabi Marathi""".split()


def collisions(db):
    words = db.execute("""
        select distinct key from entries e
        where length(key) >= 3 and word = upper(substr(key,1,1)) || substr(key,2)
        and key not glob '*[^a-z]*'
        and exists(select 1 from entries k where k.key=e.key and k.word=e.key)
    """)
    return sum(capitalization.language_rows(db, word, word.title(), "", None) is not None
               for word, in words)


def audit(engine):
    counts = Counter()
    for word in WORDS:
        for kind, text in (("alone", ""), ("spoken", f"They speak {word} at home."),
                           ("modifier", f"We studied {word} literature.")):
            result = engine.lookup(word.lower() if text else word, context=text)
            group = result["groups"][0]
            sense = group["senses"][0]
            if kind == "modifier":
                match = group["pos"] == "adj"
            else:
                match = "language" in sense["definition"].lower() and "obsolete" not in sense["tags"]
            counts[kind] += match
            counts["cases"] += 1
    return counts


if __name__ == "__main__":
    with LexCore() as reader:
        if reader.data_profile != "enriched":
            raise SystemExit("Install the full dictionary first")
        print("Capitalised entries with lowercase competitors", collisions(reader.db))
        print(dict(audit(reader)))
