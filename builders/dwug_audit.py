"""Compare individual lookup IDs with graded DWUG English human ratings."""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
from io import TextIOWrapper
from pathlib import Path
from statistics import median
from unittest.mock import patch
from zipfile import ZipFile

from lexcore import LexCore, core, ranking
from .wic_audit import normalize

DIGEST = "64eef477154b82cb27925ab4ea8c030a8e23840b538dd06b6464aa1e55af2dbf"


def decisions(rows):
    opinions = defaultdict(lambda: defaultdict(list))
    for row in rows:
        pair = tuple(sorted([row["identifier1"], row["identifier2"]]))
        score = int(row["judgment"])
        if score and pair[0] != pair[1]:
            opinions[pair][row["annotator"]].append(score)
    for pair, ratings in opinions.items():
        if len(ratings) < 2:
            continue
        value = median(median(values) for values in ratings.values())
        if value <= 2 or value >= 3:
            yield pair, value >= 3


def tables(path):
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != DIGEST:
            raise ValueError("Expected DWUG EN 3.0.0 from Zenodo record 14028531")
        with ZipFile(stream) as data:
            def read(name):
                with data.open(name) as raw, TextIOWrapper(raw, encoding="utf-8") as lines:
                    yield from csv.DictReader(lines, delimiter="\t", quoting=csv.QUOTE_NONE)

            for name in sorted(data.namelist()):
                if not name.startswith("dwug_en/data/") or not name.endswith("/uses.csv"):
                    continue
                word, tag = name.split("/")[-2].rsplit("_", 1)
                uses = {r["identifier"]: r["context"] for r in read(name)}
                pairs = list(decisions(read(name.replace("/uses.csv", "/judgments.csv"))))
                yield word, {"nn": "noun", "vb": "verb"}[tag], uses, pairs


def broader_gloss(sense):
    return sense.get("parentDefinition", sense.get("reference", sense)["definition"]).strip(".: ").casefold()


def evaluate(engine, word, pos, uses, pairs):
    counts = Counter(words=1)
    excluded = {tuple(normalize(text)) for text in uses.values()}

    def masked(db, key, category, options, context, model=None):
        for sense, _ in options:
            sense["examples"] = [line for line in sense["examples"] if tuple(normalize(line)) not in excluded]
        ranking.order(db, key, category, options, context, model)

    labels = {}
    with patch.object(core, "order", masked):
        for key in sorted({key for pair, _ in pairs for key in pair}):
            result = engine.lookup(word, pos=pos, context=uses[key], exact=True, limit=1, example_limit=0)
            groups = result.get("groups", [])
            labels[key] = groups[0]["senses"][0] if groups else None
            counts["uses"] += 1
    for (a, b), related in pairs:
        name = "related" if related else "distinct"
        counts[name] += 1
        if not labels[a] or not labels[b]:
            counts["missing"] += 1
            continue
        left, right = labels[a], labels[b]
        equal = left["id"] == right["id"]
        counts[name + "_correct"] += equal == related
        if not equal:
            counts[name + "_same_gloss"] += broader_gloss(left) == broader_gloss(right)
            counts[name + "_shared_synonym"] += bool(set(left["synonyms"]) & set(right["synonyms"]))
    return counts


def audit(engine, path):
    counts = Counter()
    for table in tables(path):
        counts.update(evaluate(engine, *table))
        if engine.sense_model and engine.sense_model.disabled:
            raise RuntimeError("Offline model failed")
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--without-senses", action="store_true")
    args = parser.parse_args()
    with LexCore(use_senses=not args.without_senses, use_syntax=True) as reader:
        if not args.without_senses and not reader.sense_model:
            parser.error("Install --senses or use --without-senses")
        result = audit(reader, args.archive)
        score = sum(result[k + "_correct"] / result[k] for k in ("related", "distinct")) / 2
        print(reader.data_profile, dict(result), f"balanced {score:.2%}")
