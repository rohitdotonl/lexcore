"""Estimate native reading recovery on automatically aligned lexEN v2 examples."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

from lexcore import LexCore, alignment, core, ranking
from .grammar import partition
from .inventory_audit import interval
from .teacher_audit import Candidate, verify
from .wic_audit import normalize

ITEMS = "870e539da0e6f6e2c6b8f91c2a64fbd7d38bae511aa12c00092e781ad73f0a99"
WORDNET = "cbda5ea6eef7f36a97a43d4a75f85e07fccbb4f23657d27b4ccbc93e2646ab59"
POS = {"1": "noun", "2": "verb", "3": "adj", "4": "adv", "5": "adj"}


def inventory(path):
    verify(path, WORDNET)
    entries = {}
    with ZipFile(path) as archive:
        for pos in sorted(set(POS.values())):
            for line in archive.open("wordnet/data." + pos):
                if line.startswith(b" "):
                    continue
                raw, desc = line.decode().split("|", 1)
                bits = raw.split()
                end = 4 + 2 * int(bits[3], 16)
                peers = [word.split("(")[0].lower().replace("_", " ") for word in bits[4:end:2]]
                entries[pos, bits[0]] = desc.split('"')[0].strip(" ;\r\n"), peers
        index = {}
        for line in archive.open("wordnet/index.sense"):
            key, offset, _, _ = line.decode().split()
            index[key] = entries[POS[key.split("%")[1][0]], offset]
    return index


def project(engine, word, pos, keys, index):
    """Map all candidate glosses without access to the sentence or label."""
    groups = engine.lookup(word, pos=pos, exact=True, example_limit=None).get("groups")
    if not groups or len(groups[0]["senses"]) < 2:
        return None
    senses = groups[0]["senses"]
    options = []
    for key in keys:
        text, peers = index[key]
        options.append(("wn", text, [], [p for p in peers if p != word], [], core.keywords(text, word)))
    links = alignment.align([(s, None) for s in senses], options, core.keywords, word)
    return senses[0]["id"], {keys[i]: senses[j]["id"] for i, j in links.items()}


def acceptable(links, gold):
    counts = Counter(links.values())
    if not gold or any(k not in links or counts[links[k]] != 1 for k in gold):
        return set()
    return {links[k] for k in gold}


def cases(engine, items, wordnet, half, counts):
    verify(items, ITEMS)
    index = inventory(wordnet)
    cache = {}
    with items.open(encoding="utf-8") as stream:
        for line in stream:
            row = json.loads(line)
            word, pos = row["lemma"], row["pos"].lower()
            if partition(word) // 5 != half:
                continue
            counts["items"] += 1
            if not word.isalpha():
                continue
            counts["alphabetic"] += 1
            keys = tuple(row["candidate_sense_keys"])
            key = word, pos, keys
            if key not in cache:
                cache[key] = project(engine, word, pos, keys, index)
            if not cache[key]:
                continue
            counts["ambiguous"] += 1
            default, links = cache[key]
            targets = acceptable(links, row["labels"]["lexen_gold"]["sense_keys"])
            if not targets:
                continue
            counts["mapped"] += 1
            tokens = row["context"]["target_sentence"]
            form = row["target"]["text"]
            if tokens[row["target"]["token_index"]] != form:
                raise ValueError("Wrong target token")
            if sum(t.casefold() == form.casefold() for t in tokens) != 1:
                continue
            yield word, pos, " ".join(tokens), default, targets, row["review"]["is_reviewed"]


def predict(engine, word, pos, sentence):
    excluded = normalize(sentence)
    overlap = False

    def masked(db, key, category, pairs, context, model=None):
        nonlocal overlap
        for sense, _ in pairs:
            examples = sense["examples"]
            sense["examples"] = [x for x in examples if normalize(x) != excluded]
            overlap |= len(examples) != len(sense["examples"])
        ranking.order(db, key, category, pairs, context, model)

    with patch.object(core, "order", masked):
        groups = engine.lookup(word, exact=True, pos=pos, context=sentence, limit=2).get("groups")
    if engine.sense_model.disabled:
        raise RuntimeError("Model failed")
    return [s["id"] for s in groups[0]["senses"]] if groups else [], overlap


def compare(current, candidate, rows):
    by_group = defaultdict(Counter)
    changes = {}
    for word, pos, sentence, default, targets, reviewed in rows:
        first, old_masked = predict(current, word, pos, sentence)
        second, new_masked = predict(candidate, word, pos, sentence)
        a, b = any(x in targets for x in first[:1]), any(x in targets for x in second[:1])
        for group in ("total", pos, "reviewed" if reviewed else "unreviewed"):
            c = by_group[group]
            c["scored"] += 1
            c["default"] += default in targets
            c["masked"] += old_masked or new_masked
            c["current"] += a
            c["candidate"] += b
            c["current_top2"] += bool(targets.intersection(first))
            c["candidate_top2"] += bool(targets.intersection(second))
            c["gains"] += b and not a
            c["losses"] += a and not b
        delta, n = changes.get(word, (0, 0))
        changes[word] = delta + b - a, n + 1
    return {group: dict(c) for group, c in by_group.items()}, len(changes), interval(changes)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("items", type=Path)
    parser.add_argument("wordnet", type=Path)
    parser.add_argument("bundle", type=Path)
    parser.add_argument("--half", type=int, choices=(0, 1), required=True)
    args = parser.parse_args()
    with LexCore() as current, LexCore() as candidate:
        if (not current.sense_model or current.data_profile != "enriched" or not current._vectors()
                or not current.syntax_model or not current.sense_model.register_weights):
            parser.error("Requires --senses")
        counts = Counter()
        rows = list(cases(current, args.items, args.wordnet, args.half, counts))
        print(counts, "eligible", len(rows), flush=True)
        candidate.sense_model = Candidate(args.bundle, current.sense_model)
        print(compare(current, candidate, rows))
