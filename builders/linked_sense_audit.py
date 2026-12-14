"""Check correct selection of linked and competing readings on unique source examples."""
import argparse
from collections import Counter
import re
from unittest.mock import patch
import zlib

from lexcore import LexCore, contextual, core, ranking, vocabulary

MARKERS = (b"ellipsis of", b"clipping of", b"short form of", b"synonym of",
           b"abbreviation of", b"initialism of", b"acronym of")


def words(reader):
    previous = None
    for word, raw in reader.db.execute("select key,entry from entries order by key,rowid"):
        if word == previous or not word.isalpha():
            continue
        text = (zlib.decompress(raw) if isinstance(raw, bytes) else raw.encode()).lower()
        if any(term in text for term in MARKERS):
            yield word
            previous = word


def cases(word, senses):
    linked = {s["id"] for s in senses if s.get("reference") and (
        vocabulary.SHORT_FORM.fullmatch(s["definition"])
        or s["definition"].casefold().startswith("synonym of "))}
    if not linked or len(senses) < 2:
        return
    uses = Counter(line.casefold() for s in senses for line in s["examples"])
    pattern = re.compile(r"\b" + re.escape(word) + r"\b", re.I)
    for sense in senses:
        if sense.get("inflection"):
            continue
        for line in sense["examples"]:
            if (4 <= len(line.split()) <= 28 and sense["exampleSources"][line] != "lexcore-ai"
                    and line.endswith((".", "!", "?")) and pattern.search(line)
                    and uses[line.casefold()] == 1):
                yield sense["id"], line, sense["id"] in linked
                break


def predict(reader, word, pos, text):
    def masked(db, key, category, pairs, context, model=None):
        for sense, _ in pairs:
            sense["examples"] = [line for line in sense["examples"] if line.casefold() != text.casefold()]
        ranking.order(db, key, category, pairs, context, model)

    with patch.object(core, "order", masked):
        return reader.lookup(word, pos=pos, context=text, exact=True, limit=1)["groups"][0]["senses"][0]["id"]


def experiment(reader, mode):
    """Keep dictionary IDs and evidence fixed. Only vary the prompt presented to the model."""
    original = contextual.rank_sentence

    def rerank(model, pairs, word, evidence, context, *args, **kwargs):
        changes = []
        terms = ranking.tokens(context) - {word}
        try:
            for sense, entry in (pairs or [])[:14]:
                text = sense["definition"]
                if not (vocabulary.SHORT_FORM.fullmatch(text) or text.casefold().startswith("synonym of ")):
                    continue
                link = vocabulary.reference(reader.db, word, entry["pos"], sense)
                if not link or len(link["definition"]) > 170:
                    continue
                if mode == "overlap" and not terms.intersection(ranking.tokens(link["definition"])):
                    continue
                changes.append((sense, text))
                sense["definition"] = link["label"] + ": " + link["definition"]
            return original(model, pairs, word, evidence, context, *args, **kwargs)
        finally:
            for sense, text in changes:
                sense["definition"] = text

    return patch.object(contextual, "rank_sentence", original if mode == "original" else rerank)


def audit(reader):
    counts = Counter()
    for word in words(reader):
        result = reader.lookup(word, exact=True, example_limit=None)
        for group in result.get("groups", []):
            for target, text, linked in cases(word, group["senses"]):
                category = "linked" if linked else "other"
                counts[category] += 1
                counts[category + "_correct"] += predict(reader, word, group["pos"], text) == target
                if reader.sense_model.disabled:
                    raise RuntimeError("Sense model unavailable")
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("original", "expand", "overlap"), default="original")
    args = parser.parse_args()
    with LexCore() as engine, experiment(engine, args.mode):
        if not engine.sense_model or engine.data_profile != "enriched":
            raise ValueError("Requires enriched data and --senses")
        print(dict(audit(engine)))
