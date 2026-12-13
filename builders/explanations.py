"""Print review candidates as JSON lines. No automatic promotion."""
import argparse
import json
import re
from lexcore import LexCore
from lexcore.ranking import identifier
from lexcore.spelling import frequency

QUALIFIERS = (
    {"not", "never", "no", "without", "cannot", "neither"},
    {"usually", "normally", "generally", "typically", "often", "mostly"},
    {"sometimes", "occasionally", "may", "might"},
    {"only", "solely", "exclusively"},
    {"always", "every", "all"},
)
WORDS = re.compile(r"[a-z]+(?:'[a-z]+)?")
BAD = re.compile(r"\b(?:plural of|form of|past tense|means is|spelling of|synonym of)\b|"
                 r"\b[A-Z]\b|[=<>;/\[\]{}]|\.\.\.")


def useful(db, word, definition, plain):
    """Reject obvious mismatches, repeats and equally difficult alternatives."""
    if not plain or BAD.search(plain) or not plain.endswith("."):
        return False
    old, new = (WORDS.findall(t.casefold()) for t in (definition, plain))
    if len(old) < 5 or not 4 <= len(new) <= min(26, len(old) + 6):
        return False
    a, b = set(old), set(new)
    if any(bool(a & group) != bool(b & group) for group in QUALIFIERS):
        return False
    a.discard(word)
    b.discard(word)
    if len(a - b) < 2 or len(a & b) >= 0.7 * len(a | b):
        return False
    # Compare uncommon vocabulary using the local Zipf table (hundredths).
    def difficult(terms):
        return sum(len(t) >= 6 and frequency(db, t) < 400 for t in terms)
    before, after = difficult(a - b), difficult(b - a)
    return after < before or (after == 0 and len(new) * 3 <= len(old) * 2)



def candidates(engine, words):
    for word in words:
        result = engine.lookup(word, example_limit=0)
        if result.get("key") != word:
            continue
        for group in result["groups"]:
            for sense in group["senses"]:
                plain = sense.get("learnerDefinition")
                if any(sense.get(k) for k in ("reference", "inflection", "explanation")):
                    continue
                if useful(engine.db, word, sense["definition"], plain):
                    yield dict(word=word, pos=group["pos"], sense=sense["id"],
                               original=sense["definition"], candidate=plain,
                               fingerprint=identifier(sense["id"], plain))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--all", action="store_true", help="Scan all supplemented entries")
    args = parser.parse_args()
    with LexCore() as engine:
        words = (row[0] for row in engine.db.execute("select key from supplements order by key")) if args.all else engine.study_words()
        for row in candidates(engine, words):
            print(json.dumps(row, ensure_ascii=False))
