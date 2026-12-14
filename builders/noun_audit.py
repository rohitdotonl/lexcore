"""Blind noun reading review with private source sentences and portable answer IDs."""
import argparse
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json
import re

from lexcore import LexCore
from .pos_audit import cases


def digest(value):
    return sha256(value.encode()).hexdigest()


def pool(path):
    rows = {}
    for word, sentence, pos, lemma in cases(path, lemmas=True):
        if pos != "noun" or word != lemma or not 6 <= len(sentence.split()) <= 28:
            continue
        key = digest(word + "\n" + sentence)[:20]
        rows[key] = word, sentence
    return rows


def options(reader, word):
    result = reader.lookup(word, exact=True, pos="noun", example_limit=None)
    return [s for g in result.get("groups", []) if g["pos"] == "noun" for s in g["senses"]]


def normalize(line):
    return re.findall(r"\w+", line.casefold())


def sample(reader, rows, count, seed):
    used = set()
    for key in sorted(rows, key=lambda k: digest(seed + k)):
        word, line = rows[key]
        if word in used:
            continue
        senses = options(reader, word)
        if not 2 <= len(senses) <= 6 or any(s.get("inflection") for s in senses):
            continue
        if any(normalize(line) == normalize(e) for s in senses for e in s["examples"]):
            continue
        used.add(word)
        senses.sort(key=lambda s: digest(seed + key + s["id"]))
        yield key, word, line, senses
        if len(used) == count:
            return
    raise ValueError("Too few eligible nouns")


def record(key, senses, choice):
    ids = [s["id"] for s in senses]
    if choice in ("missing", "unclear"):
        return [key, choice]
    if not choice or len(set(choice)) != len(choice) or any(
            letter not in "ABCDEF"[:len(ids)] for letter in choice):
        raise ValueError(f"Invalid choice for {key}")
    return [key, sorted(ids[ord(letter) - ord("A")] for letter in choice)]


def evaluate(reader, rows, records):
    counts = Counter()
    seen = set()
    for key, expected in records:
        if key in seen or key not in rows:
            raise ValueError(f"Unknown or duplicate sentence {key}")
        seen.add(key)
        word, line = rows[key]
        counts["sample"] += 1
        if expected in ("unclear", "missing"):
            counts[expected] += 1
            continue
        senses = options(reader, word)
        valid = {s["id"] for s in senses}
        if not isinstance(expected, list) or not expected or not set(expected) <= valid:
            raise ValueError(f"Review changed noun readings for {key}")
        if any(normalize(line) == normalize(e) for s in senses for e in s["examples"]):
            raise ValueError(f"Sentence now present in dictionary for {key}")
        counts["scored"] += 1
        counts["multiple"] += len(expected) > 1
        default = senses[0]["id"] in expected
        counts["default"] += default
        for pos in ("noun", None):
            result = reader.lookup(word, context=line, pos=pos, exact=True)
            groups = result.get("groups", [])
            ids = [s["id"] for s in groups[0]["senses"]] if groups else []
            if pos:
                correct = bool(ids) and ids[0] in expected
                counts["noun_first"] += correct
                counts["gain"] += correct and not default
                counts["loss"] += default and not correct
                counts["single_correct"] += correct and len(expected) == 1
                counts["noun_top2"] += any(i in expected for i in ids[:2])
            else:
                counts["automatic"] += any(i in expected for i in ids[:1])
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--answers", type=Path, help="Score saved IDs for this corpus")
    parser.add_argument("--seed", default="pilot-1")
    parser.add_argument("--count", type=int, default=20)
    parser.add_argument("--choices", help="Space-separated letters, missing or unclear, in packet order")
    args = parser.parse_args()
    if args.count <= 0 or (args.choices is not None and args.answers):
        parser.error("Choose a positive count and one review mode")
    rows = pool(args.file)
    with LexCore() as engine:
        if engine.data_profile != "enriched":
            parser.error("Use the enriched dictionary")
        if args.answers:
            if not engine.sense_model:
                parser.error("Install --senses first")
            print(evaluate(engine, rows, json.loads(args.answers.read_text())))
            if engine.sense_model.disabled:
                raise RuntimeError("Offline model failed")
        else:
            packet = list(sample(engine, rows, args.count, args.seed))
            if args.choices is not None:
                print(json.dumps([record(key, senses, choice)
                                  for (key, _, _, senses), choice in zip(packet, args.choices.split(), strict=True)],
                                 indent=2))
            else:
                for key, word, line, senses in packet:
                    print(key, word, line)
                    for letter, sense in zip("ABCDEF", senses):
                        print(letter, sense["definition"])
