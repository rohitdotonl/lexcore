"""Derive sentence-style evidence locally from enriched source examples."""
from collections import Counter
import json
import math
from pathlib import Path
import random
from tempfile import TemporaryDirectory
import zlib

from lexcore import LexCore, core, data_path, grammar, register
from .grammar import partition


def samples(reader):
    excluded = set(reader.study_words())
    seen = set()
    for word, blob in reader.db.execute("select key,entry from entries order by key,rowid"):
        if (len(word) < 3 or not word.isascii() or not word.isalpha()
                or word in excluded or partition(word) < 2):
            continue
        entry = json.loads(zlib.decompress(blob))
        if entry["pos"] not in grammar.PARTS:
            continue
        for sense in entry["senses"]:
            if sense.get("inflection"):
                continue
            older = bool(register.OLDER.intersection(sense["tags"]))
            for line in sense["examples"]:
                if (not 4 <= len(line.split()) <= 32 or grammar.WORDS.findall(line.casefold()).count(word) != 1
                        or core.EXAMPLE_METADATA.match(line.strip()) or line.lower() in seen):
                    continue
                seen.add(line.lower())
                # Older examples are scarce. Subsample the rest deterministically.
                if older or len(seen) % 6 == 1:
                    yield word, line, older


def fit(reader):
    rows = [(register.features(word, line), older) for word, line, older in samples(reader)]
    counts = Counter(key for keys, _ in rows for key in keys)
    weights = {k: 0 for k, n in counts.items() if n >= 20}
    for epoch in range(6):
        random.Random(543 + epoch).shuffle(rows)
        for keys, target in rows:
            score = sum(weights.get(k, 0) for k in keys)
            delta = (target - 1 / (1 + math.exp(-score))) * 0.08 / (epoch + 1) ** 0.6
            for key in keys:
                if key in weights:
                    weights[key] += delta
    return {k: round(v, 4) for k, v in weights.items()}


def build(directory):
    target = directory / "senses/register.json"
    if not (target.parent / "sense.onnx").is_file():
        return
    with LexCore(directory, use_senses=False) as reader:
        if reader.data_profile != "enriched" or register.load(target, reader._signature):
            return
        weights = fit(reader)
        with TemporaryDirectory(dir=target.parent) as tmp:
            candidate = Path(tmp) / target.name
            data = [register.VERSION, reader._signature, weights]
            candidate.write_text(json.dumps(data, separators=(",", ":")), encoding="utf-8")
            if not weights or register.load(candidate, reader._signature) != weights:
                raise ValueError("Invalid local register model")
            candidate.replace(target)


if __name__ == "__main__":
    build(data_path())
