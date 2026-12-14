"""Compare a pinned four-bit Ettin-1B candidate without changing the installed worker."""

import argparse
from collections import Counter, defaultdict
import hashlib
from pathlib import Path
from random import Random
import shutil
from unittest.mock import patch

from lexcore import LexCore, contextual, core, example_review
from lexcore.sense_worker import Predictor
from . import context_audit, grammar_audit, inventory_audit, mcl_audit, paired_audit, sense_graph, wic_audit
from .spelling_audit import candidates

CHECKPOINT = "d6aa45ae9bc6e3192f652ac036a48a85727831cc1c8642dd9750a950ec4f14e5"
GRAPH = "5e8c905969dbf8118793ef700f16bb7b8babfe404407d92cd88f1056374b2c28"
SHARED = ("answer_letters.json", "tokenizer.json")


def verify(path, expected):
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
            raise ValueError(f"Unexpected file: {path.name}")


def build(inputs, output):
    weights = inputs / "model.safetensors"
    verify(weights, CHECKPOINT)
    for name in SHARED:
        verify(inputs / name, contextual.FILES[name])
    output.mkdir()
    for name in SHARED:
        shutil.copyfile(inputs / name, output / name)
    graph = output / "sense.onnx"
    sense_graph.convert(weights, graph, teacher=True)
    verify(graph, GRAPH)
    print(graph.name, graph.stat().st_size, GRAPH)


class Candidate:
    """Use the same grammar weights and score prompts directly in the audit environment."""
    disabled = False

    def __init__(self, bundle, original):
        verify(bundle / "sense.onnx", GRAPH)
        for name in SHARED:
            verify(bundle / name, contextual.FILES[name])
        self.register_weights = original.register_weights
        self.predict = Predictor(bundle)

    def __call__(self, line, definitions):
        return self.predict(line, definitions)

    def close(self):
        self.predict = None


def sample(directory):
    rng = Random(45615)
    pool = []
    with LexCore(directory, use_senses=False) as reader, patch.dict(example_review.LINKS, clear=True):
        for bucket in (0, 1):
            rows = []
            for word, single, labels, cases in grammar_audit.held_out(reader, bucket):
                if single and cases:
                    target, sentence = rng.choice(sorted(cases.items()))
                    rows.append((word, labels[target], target, sentence))
            pool.extend(rng.sample(rows, 500))
    rng.shuffle(pool)
    if len({row[0] for row in pool}) != len(pool):
        raise ValueError("Repeated headword")
    return pool


def compare(current, teacher, rows, *, paired=False):
    totals = Counter()
    parts = defaultdict(Counter)
    changes = {}
    for word, pos, *item in rows:
        if paired:
            first, second, expected = item
            a, b = (wic_audit.predict(reader, word, pos, first, second)[0] for reader in (current, teacher))
        else:
            expected, sentence = item
            a, b = (context_audit.predict(reader, word, sentence) for reader in (current, teacher))
        if current.sense_model.disabled or teacher.sense_model.disabled:
            raise RuntimeError("Model failed")
        change = (b == expected) - (a == expected)
        d, n = changes.get(word, (0, 0))
        changes[word] = d + change, n + 1
        for counts in (totals, parts[pos]):
            counts["cases"] += 1
            counts["current"] += a == expected
            counts["candidate"] += b == expected
            counts["gain"] += change > 0
            counts["loss"] += change < 0
            counts["changed_both_wrong"] += a != b and change == 0
            if paired:
                counts["same_current"] += expected and a == expected
                counts["same_candidate"] += expected and b == expected
    return dict(totals), {k: dict(v) for k, v in parts.items()}, inventory_audit.interval(changes)


def regional(current, teacher, pairs):
    counts = Counter()
    for uk, us in pairs:
        for expected, left, right in paired_audit.cases(current, uk, us):
            counts["cases"] += 1
            for name, engine in (("current", current), ("candidate", teacher)):
                a = paired_audit.predict(engine, uk, left, {left, right})
                b = paired_audit.predict(engine, us, right, {left, right})
                if engine.sense_model.disabled:
                    raise RuntimeError("Model failed")
                counts[name + "_uk"] += a == expected
                counts[name + "_us"] += b == expected
                counts[name + "_both"] += a == b == expected
                counts[name + "_agree"] += a == b
    return dict(counts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bundle", type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--build", type=Path, metavar="INPUTS")
    mode.add_argument("--exact", action="store_true")
    mode.add_argument("--regional", action="store_true")
    mode.add_argument("--wic", type=Path)
    mode.add_argument("--mcl", type=Path)
    args = parser.parse_args()
    if args.build:
        build(args.build, args.bundle)
    else:
        with LexCore() as current, LexCore() as teacher:
            if (not current.sense_model or current.data_profile != "enriched" or not current.grammar_weights
                    or not current._vectors() or not current.syntax_model or not current.sense_model.register_weights):
                parser.error("Install --senses before evaluation")
            teacher.sense_model = Candidate(args.bundle, current.sense_model)
            if args.regional:
                print(regional(current, teacher, [*core.REGIONAL.items(), *candidates(current)]))
            else:
                module = wic_audit if args.wic else mcl_audit
                rows = sample(current.directory) if args.exact else module.cases(args.wic or args.mcl, "dev")
                print(compare(current, teacher, rows, paired=not args.exact))
