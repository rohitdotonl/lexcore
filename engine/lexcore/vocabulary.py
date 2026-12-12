"""Read-only vocabulary queries shared by clients."""
import re


def example_forms(db, result):
    """Match only attested inflections of the displayed headword in these examples."""
    head = result["key"].split()
    terms = set(head)
    tokens = {
        token
        for group in result["groups"]
        for sense in group["senses"]
        for example in sense["examples"]
        for token in re.findall(r"[^\W\d_]+(?:['-][^\W\d_]+)*", example.casefold().replace("’", "'"))
    }
    matches = {word: [word] for word in terms}
    candidates = sorted(tokens - terms)
    for start in range(0, len(candidates), 300):
        chunk = candidates[start:start + 300]
        slots = ",".join("?" for _ in chunk)
        rows = db.execute(
            f"SELECT form,lemma FROM forms WHERE form IN ({slots}) "
            f"UNION SELECT form,lemma FROM exceptions WHERE form IN ({slots})",
            chunk + chunk,
        )
        for form, lemma in rows:
            if lemma in terms:
                matches[lemma].append(form)
    return [matches[word] for word in head]


def study_words(db):
    """Return a deterministic list of intermediate and advanced headwords."""
    if db.execute("SELECT 1 FROM main.sqlite_master WHERE type='table' AND name='reading_list'").fetchone():
        return tuple(row[0] for row in db.execute("SELECT word FROM reading_list ORDER BY word"))
    words = db.execute("""
        SELECT DISTINCT levels.word FROM levels JOIN frequency USING(word)
        WHERE level IN ('B2','C1','C2') AND zipf BETWEEN 300 AND 465
          AND pos IN ('noun','adj','verb','adv') AND length(levels.word) BETWEEN 5 AND 13
          AND levels.word NOT GLOB '*[^a-z]*'
        ORDER BY levels.word
    """).fetchall()
    return tuple(row[0] for row in words)
