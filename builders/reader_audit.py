"""Collect fresh measurements for the reader scorecard. See docs/reader-scorecard.md."""
import argparse
import contextlib
import hashlib
import io
import json
import random
from collections import Counter
from pathlib import Path
from statistics import median
from time import perf_counter

from lexcore import LexCore, core
from . import benchmark, coverage, pos_audit, replay_audit, reverse_audit


def vocabulary(engine, rows):
    gold = Counter((word, tag) for word, _, tag in rows)
    found = Counter()
    for word in sorted({w for w, _, _ in rows}):
        groups = engine.lookup(word, exact=True, limit=1, example_limit=0).get("groups", [])
        parts = {group["pos"] for group in groups}
        for part in parts:
            found["tokens"] += gold[word, part]
            found["types"] += bool(gold[word, part])
        if len(parts.intersection(pos_audit.grammar.PARTS)) >= 2:
            found["ambiguous"] += sum(gold[word, p] for p in pos_audit.grammar.PARTS)
            found["default"] += gold[word, groups[0]["pos"]]
    print("Vocabulary", dict(found), "types", len(gold), "tokens", len(rows), flush=True)


def search(engine):
    with contextlib.redirect_stdout(io.StringIO()):
        reverse = [reverse_audit.audit(engine, prompts) for prompts in
                   (reverse_audit.PROMPTS, reverse_audit.CHECK, reverse_audit.ROLES)]
    print("Reverse", reverse)
    words = sorted(w for w in engine.study_words() if len(w) >= 6 and w.isalpha())
    hits = total = 0
    for i, word in enumerate(random.Random(805).sample(words, 200)):
        j = len(word) // 2
        replacement = "" if i % 2 else word[j:j+2][::-1]
        error = word[:j] + replacement + word[j + (1 if i % 2 else 2):]
        if error == word:
            continue
        result = engine.lookup(error)
        answers = ([result["key"]] if result.get("key") else []) + result.get("suggestions", [])
        hits += word in answers[:3]
        total += 1
    print("Spelling", hits, total)


def review(engine, words):
    regions = Counter()
    for word in words:
        result = engine.lookup(word, exact=True)
        if not result.get("groups"):
            print(word, "missing")
            continue
        sense = result["groups"][0]["senses"][0]
        regions.update({r["region"] for r in sense["regions"] if r["ipa"]})
        card = engine.study(word)["card"]
        print(word, sense["definition"], sense.get("explanation"), sense["examples"][:1])
        print(sense["synonyms"][:3], sense["antonyms"][:2], card["grammar"],
              [x["word"] for x in card["alternatives"][:2]])
        if word in words[:25]:
            print(card["prompt"], card["recall"])
    print("Regional IPA", dict(regions))
    for note, _, _ in random.Random(410).sample(list(core.CONFUSED), 20):
        print(note)


def context(engine, snapshot):
    with snapshot.open(encoding="utf-8") as stream:
        rows = list(map(json.loads, stream))
    if len(rows) != 10832 or rows.pop() != {"count": 10831}:
        raise ValueError("Expected the frozen 10,831-case snapshot")
    sample = [r[:-1] for r in random.Random(84539).sample(rows, 500)]
    digest = hashlib.sha256(json.dumps(sample).encode()).hexdigest()
    if digest != "b18ad9e7b09c85d8dbc1a285a7dc5199341ed77cbaf1df1468b64b392894969c":
        raise ValueError("Changed inputs or reference IDs. Rebuild the baseline before comparing.")
    hits = 0
    for _, word, _, _, target, line in sample:
        hits += replay_audit.predict(engine, word, line) == target
    print("Context", hits, 500)


def timing(engine, rows):
    words = sorted({w for w, _, _ in rows})
    for word in words[:10]:
        engine.lookup(word)
    engine.lookup("bank", context="We sat on the river bank.")
    for name, queries, budget in (
        ("plain", [(w, "") for w in random.Random(405).sample(words, 300)], .1),
        ("sentence", [(w, s) for w, s, _ in random.Random(406).sample(rows, 100)], .5),
    ):
        elapsed = []
        for word, sentence in queries:
            start = perf_counter()
            engine.lookup(word, context=sentence)
            elapsed.append(perf_counter() - start)
        print(name, sum(t < budget for t in elapsed), len(elapsed),
              "median ms", round(median(elapsed) * 1000, 1), flush=True)


def sounds(engine):
    counts = Counter((label, bool(ok)) for label, _, ok, _ in benchmark.evaluate(engine)
                     if label in ("Pronunciation", "Regional spelling and IPA"))
    print(counts, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("section", choices=("timing", "context", "coverage", "review", "vocabulary", "search", "sounds"))
    parser.add_argument("--ud", type=Path, help="Directory with the three pinned English test files")
    parser.add_argument("--snapshot", type=Path)
    args = parser.parse_args()
    with LexCore() as engine:
        replay_audit.require_models(engine)
        if not engine.sense_model or not engine.sense_model.teacher:
            parser.error("Install the 395M model with --fallback before running this audit")
        if args.section in ("timing", "vocabulary"):
            if not args.ud:
                parser.error("Supply --ud")
            rows = [r for p in sorted(args.ud.glob("*-ud-test.conllu")) for r in pos_audit.cases(p)]
            if len(rows) != 26605:
                parser.error("Expected EWT, GUM and PUD in that order")
            (timing if args.section == "timing" else vocabulary)(engine, rows)
        elif args.section == "context":
            if not args.snapshot:
                parser.error("Supply --snapshot")
            context(engine, args.snapshot)
        elif args.section == "review":
            from .reader_score import WORDS
            review(engine, WORDS)
        elif args.section == "coverage":
            print(coverage.measure(engine))
        elif args.section == "search":
            search(engine)
        else:
            sounds(engine)
        if engine.sense_model.disabled or engine.sense_model.teacher.disabled:
            raise RuntimeError("Sentence model unavailable")


if __name__ == "__main__":
    main()
