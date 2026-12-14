"""Measure exact linked readings with and without phrase scoring."""
import argparse
from collections import Counter, defaultdict
from random import Random
import re
from statistics import median, quantiles
from time import perf_counter
from unittest.mock import patch

from lexcore import LexCore, spelling, contextual, core, ranking
from .grammar import partition
from .inventory_audit import interval
from .wic_audit import normalize


def examples(reader, half):
    query = "select distinct key from entries where key like '% %' order by key"
    for phrase, in reader.db.execute(query):
        verb, particle = phrase.split(" ", 1)
        if particle not in spelling.PARTICLES or not verb.isalpha() or partition(verb) // 5 != half:
            continue
        entry = reader.lookup(phrase, exact=True, example_limit=None)
        labels = defaultdict(set)
        for group in entry.get("groups", []):
            if group["pos"] not in ("verb", "phrasal") or len(group["senses"]) < 2:
                continue
            for sense in group["senses"]:
                for line in sense["examples"]:
                    labels[line].add(sense["id"])
        pattern = rf"\b([a-z]+) (?:(me|you|him|her|it|us|them) )?{particle}\b"
        for line, targets in sorted(labels.items()):
            if not 5 <= len(line.split()) <= 45 or contextual.RESERVED.search(line):
                continue
            hits = list(re.finditer(pattern, line, re.I))
            if len(hits) != 1:
                continue
            form = hits[0][1].lower()
            if form == verb or verb in {r["lemma"] for r in spelling.lemmas(reader.db, form)}:
                yield phrase, form, line, targets, bool(hits[0][2])


def sample(reader, half, size):
    pool = list(examples(reader, half))
    Random(49134).shuffle(pool)
    by_phrase = {}
    for row in pool:
        by_phrase.setdefault(row[0], row)
    if len(by_phrase) < size:
        raise ValueError("Too few distinct phrases")
    return list(by_phrase.values())[:size]


def compare(reader, rows):
    counts = defaultdict(Counter)
    changes = {}
    times = []
    rank = core.rank_phrase

    def timed(*args):
        start = perf_counter()
        rank(*args)
        times.append(1000 * (perf_counter() - start))

    for phrase, form, line, targets, split in rows:
        excluded = normalize(line)

        def masked(db, key, category, pairs, context, model=None):
            for sense, _ in pairs:
                sense["examples"] = [x for x in sense["examples"] if normalize(x) != excluded]
            ranking.order(db, key, category, pairs, context, model)

        def link():
            result = reader.lookup(form, context=line, limit=1)
            if reader.sense_model.disabled:
                raise RuntimeError("Sense worker failed")
            return result.get("expression", {})

        with patch.object(core, "order", masked):
            with patch.object(core, "rank_phrase", lambda *args: None):
                before = link()
            with patch.object(core, "rank_phrase", timed):
                after = link()
        a, b = before.get("id") in targets, after.get("id") in targets
        reopened = False
        if after.get("word") == phrase:
            page = reader.lookup(phrase, context=after["definition"], limit=1)
            reopened = page["groups"][0]["senses"][0]["id"] == after["id"]
        head = phrase.split()[0]
        d, n = changes.get(head, (0, 0))
        changes[head] = d + b - a, n + 1
        for name in ("total", "split" if split else "adjacent"):
            c = counts[name]
            c["cases"] += 1
            c["linked_before"] += before.get("word") == phrase
            c["linked_after"] += after.get("word") == phrase
            c["reopened"] += reopened
            c["before"] += a
            c["after"] += b
            c["gains"] += b and not a
            c["losses"] += a and not b
    return dict(counts), len(changes), interval(changes), len(times), median(times), quantiles(times, n=20)[18]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--half", type=int, choices=(0, 1), required=True)
    options = parser.parse_args()
    with LexCore() as engine:
        if not engine.sense_model or not engine._vectors() or engine.data_profile != "enriched":
            parser.error("Requires enriched data and --senses")
        print(compare(engine, sample(engine, options.half, 500)))
