"""English MCL-WiC evaluation, using a local copy of the authors' archive."""
import argparse
from collections import Counter, defaultdict
import hashlib
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile

from lexcore import LexCore
from .wic_audit import audit, breakdown

DIGEST = "aae349aa14f82694cdd5558721d056b470fd6a4a20afd443fc2d471799034f1e"
PREFIX = "MCL-WiC/SemEval-2021_MCL-WiC_"


def paired(data, gold):
    labels = {item["id"]: item["tag"] for item in gold}
    if len(labels) != len(gold):
        raise ValueError("Duplicate answer")
    for item in data:
        label = labels.pop(item["id"])
        yield (item["lemma"].casefold(), item["pos"].lower(), item["sentence1"],
               item["sentence2"], {"T": True, "F": False}[label])
    if labels:
        raise ValueError("Unmatched answers")


def cases(path, split):
    if split not in ("dev", "test"):
        raise ValueError("Choose dev or test")
    with path.open("rb") as raw:
        if hashlib.file_digest(raw, "sha256").hexdigest() != DIGEST:
            raise ValueError("Expected MCL-WiC.zip from Zenodo record 5144515")
        with ZipFile(raw) as archive:
            base = f"MCL-WiC/{split}/multilingual/{split}.en-en."
            with ZipFile(BytesIO(archive.read(PREFIX + "all-datasets.zip"))) as data:
                examples = json.loads(data.read(base + "data"))
                if split == "dev":
                    gold = json.loads(data.read(base + "gold"))
            if split == "test":
                with ZipFile(BytesIO(archive.read(PREFIX + "test-gold-data.zip"))) as answers:
                    gold = json.loads(answers.read("test.en-en.gold"))
    yield from paired(examples, gold)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--split", choices=("dev", "test"), default="dev")
    parser.add_argument("--without-senses", action="store_true")
    parser.add_argument("--breakdown", action="store_true", help="Report same and different errors with top-three overlap")
    args = parser.parse_args()
    evaluate = breakdown if args.breakdown else audit
    by_pos = defaultdict(list)
    for row in cases(args.archive, args.split):
        by_pos[row[1]].append(row)
    with LexCore(use_senses=not args.without_senses) as engine:
        total = Counter()
        for pos, rows in sorted(by_pos.items()):
            results = evaluate(engine, rows)
            total.update(results)
            print(pos, results, flush=True)
        print(args.split, engine.data_profile, dict(total))
