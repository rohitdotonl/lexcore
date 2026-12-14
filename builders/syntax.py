"""Fit four-way English POS weights from the pinned UD EWT training split."""

import json
import math
import random
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen

from lexcore.grammar import PARTS
from lexcore.syntax import features, load, terms
from . import names, objects

NAME = "en_ewt-ud-train.conllu"
URL = (
    "https://raw.githubusercontent.com/UniversalDependencies/UD_English-EWT/"
    "491be069d36e378f67c29f183699eea88308ea42/" + NAME
)
SOURCE = "fa6b2c9fc048273ee52f9609bcdc5880df366b6b72847e01a353259ea78c2a37"


def train(lines):
    sentences = []
    sent = []
    tag_counts = defaultdict(Counter)
    for row in lines:
        if row.startswith("#"):
            continue
        if not row.strip():
            if sent:
                sentences.append(sent)
            sent = []
            continue
        num, w, _, pos, *_ = row.split("\t")
        if not num.isdecimal():
            continue
        ws = terms(w)
        for value in ws:
            tag_counts[value][pos] += 1
            sent.append((value, pos.lower() if len(ws) == 1 else ""))
    if sent:
        sentences.append(sent)
    hints = {
        w: counts.most_common(1)[0][0] for w, counts in tag_counts.items() if sum(counts.values()) >= 3
    }
    # Cache references to coefficient rows for the repeated training passes.
    counts = Counter()
    rows = []
    for sent in sentences:
        words = [w for w, p in sent]
        for i, (w, p) in enumerate(sent):
            if p in PARTS and w.isalpha():
                f = features(words, i, hints)
                counts.update(f)
                rows.append((f, PARTS.index(p)))
    weights = {k: [0.0] * 4 for k, n in counts.items() if n >= 4}
    rows = [([weights[k] for k in f if k in weights], y) for f, y in rows]

    for epoch in range(7):
        random.Random(147 + epoch).shuffle(rows)
        for active, target in rows:
            values = [math.exp(sum(column)) for column in zip(*active)]
            total = sum(values)
            delta = [
                ((j == target) - z / total) * (0.07 / (epoch + 1) ** 0.65) for j, z in enumerate(values)
            ]
            for vec in active:
                for j, d in enumerate(delta):
                    vec[j] += d
    return hints, {k: [round(v, 4) for v in vec] for k, vec in weights.items()}


def build(directory, inputs=None):
    """Keep the corpus in memory only. Publish the checked parameters atomically."""
    target = directory / "senses" / "syntax.json"
    if len(load(target) or ()) == 4:
        return
    source = (inputs / NAME).open("rb") if inputs else urlopen(URL, timeout=90)
    with source as stream:
        payload = stream.read(16_000_000)
    if sha256(payload).hexdigest() != SOURCE:
        raise ValueError("Unexpected English Web Treebank training file")
    lines = payload.decode("utf-8").splitlines()
    hints, tags = train(lines)
    weights = hints, tags, names.train(lines, hints), objects.train(lines, hints)
    target.parent.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=target.parent) as work:
        candidate = Path(work) / target.name
        candidate.write_text(json.dumps(weights), encoding="ascii")
        if len(load(candidate) or ()) != 4:
            raise ValueError("Unexpected local grammar model digest")
        candidate.replace(target)
