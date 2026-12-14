"""Compare English sense inventories with one model, masking matching examples."""
import argparse
from collections import Counter
from pathlib import Path
from random import Random

from lexcore import LexCore, contextual, core
from . import dwug_audit, mcl_audit, unseen_audit, wic_audit


class CompactReader:
    """Use compact lexical ordering but share the enriched reader's model and form index."""

    def __init__(self, engine, compact):
        self.engine = engine
        self.compact = compact
        self.sense_model = engine.sense_model

    def lookup(self, word, *, pos, context, exact, limit, example_limit=0):
        result = self.compact.lookup(word, pos=pos, context=context, exact=exact, example_limit=0)
        if not result.get("groups"):
            return {}
        group = result["groups"][0]
        pairs = [(sense, None) for sense in group["senses"]]
        evidence = core.sentence_form(self.engine.db, word, context)
        contextual.rank_sentence(self.sense_model, pairs, word, evidence, context)
        group["senses"] = [sense for sense, _ in pairs[:limit]]
        return result


def interval(words, draws=2000):
    """Paired percentage-point difference. Resample whole headwords, retaining pair weights."""
    if not words:
        raise ValueError("Empty evaluation")
    rng = Random(74)
    totals = list(words.values())
    samples = []
    for _ in range(draws):
        batch = rng.choices(totals, k=len(totals))
        samples.append(100 * sum(d for d, n in batch) / sum(n for d, n in batch))
    samples.sort()
    return round(samples[draws // 40], 2), round(samples[39 * draws // 40], 2)


def compare(engine, alternate, rows):
    counts = Counter()
    words = {}
    for word, pos, first, second, same in rows:
        correct = []
        counts["pairs"] += 1
        for name, reader in (("enriched", engine), ("compact", alternate)):
            answer, masked = wic_audit.predict(reader, word, pos, first, second)
            counts[name + "_missing"] += answer is None
            counts[name + "_masked"] += masked
            counts[name + "_correct"] += answer == same
            counts[name + "_same_correct"] += same and answer == same
            correct.append(answer == same)
        delta = correct[1] - correct[0]
        counts["gains"] += delta > 0
        counts["losses"] += delta < 0
        d, n = words.get(word, (0, 0))
        words[word] = d + delta, n + 1
    return dict(counts), len(words), interval(words)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("compact", type=Path)
    parser.add_argument("dataset", choices=("wic", "mcl", "dwug", "transfer"))
    parser.add_argument("archive", type=Path)
    parser.add_argument("--mcl", type=Path)
    parser.add_argument("--dwug", type=Path)
    args = parser.parse_args()
    if args.dataset == "transfer" and not (args.mcl and args.dwug):
        parser.error("Transfer needs the WiC archive plus --mcl and --dwug")
    with LexCore() as engine, LexCore(args.compact.resolve(), use_senses=False) as compact:
        if not engine.sense_model or engine.data_profile != "enriched" or compact.data_profile != "oewn":
            parser.error("Supply an enriched installation with --senses and a separate compact build")
        alternate = CompactReader(engine, compact)
        if args.dataset == "dwug":
            print(dict(dwug_audit.audit(alternate, args.archive)))
        elif args.dataset == "transfer":
            print(compare(engine, alternate, unseen_audit.cases(engine, args.archive, args.mcl, args.dwug)))
        else:
            module = wic_audit if args.dataset == "wic" else mcl_audit
            print(compare(engine, alternate, module.cases(args.archive, "dev")))
        if engine.sense_model.disabled:
            raise RuntimeError("Offline model failed")
