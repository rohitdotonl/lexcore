"""Measure expression lookup against English UD verb-particle dependencies."""
import argparse
from collections import Counter
from hashlib import file_digest
from pathlib import Path
import re

from lexcore import LexCore, spelling
from . import pos_audit, syntax


def cases(path):
    with path.open("rb") as source:
        digest = file_digest(source, "sha256").hexdigest()
    if digest not in {*pos_audit.SPLITS.values(), syntax.SOURCE}:
        raise ValueError("Expected a pinned English CoNLL-U archive member")
    for block in path.read_text(encoding="utf-8").strip().split("\n\n"):
        lines = block.splitlines()
        text = next((s[9:] for s in lines if s.startswith("# text = ")), "")
        tokens = [s.split("\t") for s in lines if s.partition("\t")[0].isdecimal()]
        counts = Counter(re.findall("[a-z]+", text.lower()))
        for index, (number, form, lemma, tag, *_) in enumerate(tokens):
            word = form.lower()
            if tag != "VERB" or not word.isalpha() or counts[word] != 1:
                continue
            children = [t for t in tokens if t[6] == number and t[7] == "compound:prt"]
            if len(children) == 1:
                particle = children[0]
                yield word, text, lemma.lower() + " " + particle[1].lower(), int(particle[0]) > int(number) + 1
            elif not children and any(t[1].lower() in spelling.PARTICLES for t in tokens[index+2:index+6]):
                yield word, text, None, False


def audit(reader, rows):
    counts = Counter()
    for form, line, phrase, split in rows:
        if not phrase:
            separated = set()
            spelling.expressions(reader.db, form, line, separated=separated)
            counts["controls"] += 1
            counts["flagged"] += bool(separated)
            continue
        result = reader.lookup(form, context=line, limit=1)
        if reader.sense_model and reader.sense_model.disabled:
            raise RuntimeError("Sentence model failed")
        link = result.get("expression", {}).get("word")
        counts["cases"] += 1
        counts["candidates"] += phrase in result.get("expressions", [])
        counts["exact"] += link == phrase
        counts["split"] += split
        counts["split_exact"] += split and link == phrase
        counts["longer"] += bool(link and link.startswith(phrase + " "))
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", type=Path)
    parser.add_argument("--senses", action="store_true")
    args = parser.parse_args()
    with LexCore(use_senses=args.senses) as engine:
        if engine.data_profile != "enriched" or (args.senses and not engine.sense_model):
            parser.error("Install the enriched dictionary and any requested sentence model")
        total = Counter()
        for path in args.files:
            report = audit(engine, cases(path))
            total.update(report)
            print(path.name, dict(report), flush=True)
        print("total", dict(total))
