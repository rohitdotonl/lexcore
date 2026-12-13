"""Check recognition separately from the interpretation of a whole sentence."""
import re
from unittest.mock import patch
from lexcore import core
from lexcore.ranking import order
from lexcore import LexCore
from lexcore.spelling import lemmas


def audit(engine):
    index = engine._discovery()
    if index is None or engine.data_profile != "enriched":
        raise ValueError("Needs an enriched discovery index")
    total = detected = readings = 0
    natural = linked = correct = 0
    for phrase, in index.execute("select distinct phrase from phrases where kind='phrasal'"):
        verb, rest = phrase.split(" ", 1)
        entry = engine.lookup(phrase, exact=True, example_limit=None)
        if not any("separable" in s["tags"] for g in entry["groups"] for s in g["senses"]):
            continue
        # Mechanical probe of the pattern. Some verbs require a human object.
        line = f"They {verb} it {rest}."
        valid = {s["id"] for g in entry["groups"] for s in g["senses"] if "separable" in s["tags"]}
        for word in (verb, rest.split()[0]):
            link = engine.lookup(word, context=line).get("expression", {})
            total += 1
            detected += link.get("word") == phrase
            readings += link.get("id") in valid
        sentences = {line for group in entry["groups"] for s in group["senses"]
                     if s["id"] in valid for line in s["examples"]}
        for sentence in sorted(sentences):
            words = re.findall("[a-z']+", sentence.casefold())
            for i, form in enumerate(words):
                if form != verb and verb not in {r["lemma"] for r in lemmas(engine.db, form)}:
                    continue
                if not any(words[j:j + len(rest.split())] == rest.split()
                           for j in range(i + 2, len(words))):
                    continue
                natural += 1
                expected = {s["id"] for g in entry["groups"] for s in g["senses"]
                            if s["id"] in valid and sentence in s["examples"]}

                def without_sentence(db, key, pos, pairs, context, model=None):
                    for sense, _ in pairs:
                        sense["examples"] = [x for x in sense["examples"]
                                             if x.casefold() != sentence.casefold()]
                    order(db, key, pos, pairs, context, model)

                with patch.object(core, "order", without_sentence):
                    link = engine.lookup(form, context=sentence).get("expression", {})
                linked += link.get("word") == phrase
                correct += link.get("id") in expected
                break
    return total, detected, readings, natural, linked, correct


if __name__ == "__main__":
    with LexCore() as engine:
        print("Probes, correct phrases, compatible readings, dictionary examples, linked phrases, correct senses", audit(engine))
