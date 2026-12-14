"""English part-of-speech selection on unmodified Universal Dependencies sentences."""

import argparse
from collections import Counter
from hashlib import file_digest
from pathlib import Path

from lexcore import LexCore, grammar

SPLITS = {
    "EWT-dev": "ebd876f58675824910a380e1c28145739856a0d595fc44851d577d0e7047f356",
    "EWT": "5b5df91ca23677345b941dc58d81617753e0d2d8bee12094e2a25cead3c18973",
    "GUM": "40854b004a1475412c8cdd0ba9536d77e4876467238d8e035718dd33bd29c1e3",
    "PUD": "befc5e901b58732f2308b1aac5cdd804d938362ab31c9fe400c61c28e8e155d8",
}


def tokens(lines):
    text = ""
    for line in lines:
        if line.startswith("# text = "):
            text = line[9:].strip()
            words = grammar.WORDS.findall(text.casefold())
        elif not line.strip():
            text = ""
        elif text and line[0].isdigit():
            number, form, _, tag, *_ = line.split("\t")
            word = form.casefold()
            if (
                number.isdecimal()
                and tag.lower() in grammar.PARTS
                and len(word) >= 3
                and word.isascii()
                and word.isalpha()
                and 3 <= len(words) <= 100
                and words.count(word) == 1
            ):
                yield word, text, tag.lower()


def cases(path):
    with path.open("rb") as raw:
        digest = file_digest(raw, "sha256").hexdigest()
    if digest not in SPLITS.values():
        raise ValueError("Use a pinned English development or test file")
    with path.open(encoding="utf-8") as lines:
        yield from tokens(lines)


def audit(engine, rows):
    counts = Counter()
    defaults = {}
    for word, text, tag in rows:
        counts["cases"] += 1
        if word not in defaults:
            result = engine.lookup(word, example_limit=0, limit=1)
            defaults[word] = [g["pos"] for g in result.get("groups", [])]
        groups = defaults[word]
        counts["available"] += tag in groups
        if len(set(groups).intersection(grammar.PARTS)) < 2:
            continue
        counts["ambiguous"] += 1
        counts["eligible"] += tag in groups
        result = engine.lookup(word, context=text, example_limit=0, limit=1)
        predicted = result["groups"][0]["pos"]
        counts["default"] += groups[0] == tag
        counts["context"] += predicted == tag
        counts[tag] += 1
        counts[tag + "_correct"] += predicted == tag
    return dict(counts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", type=Path, nargs="+")
    parser.add_argument("--baseline", action="store_true")
    args = parser.parse_args()
    with LexCore(use_senses=False, use_syntax=not args.baseline) as reader:
        if not args.baseline and not reader.syntax_model:
            parser.error("Install --syntax or --senses, or use --baseline")
        for path in args.files:
            print(path.name, audit(reader, cases(path)), flush=True)
