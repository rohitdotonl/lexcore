"""Time both pinned WSD graphs through the same single-reader worker protocol."""
import argparse
from pathlib import Path
from random import Random
from statistics import median, quantiles
from time import perf_counter
from unittest.mock import patch

from lexcore import LexCore, contextual
from . import mcl_audit, teacher_audit, wic_audit


def sample(wic, mcl):
    rows = []
    for audit, archive in ((wic_audit, wic), (mcl_audit, mcl)):
        pool = list(audit.cases(archive, "dev"))
        rows.extend(Random(84071).sample(pool, 60))
    Random(905).shuffle(rows)
    return rows


def resident(model):
    path = Path("/proc") / str(model.worker.pid) / "status"
    if path.is_file():
        for row in path.read_text().splitlines():
            if row.startswith("VmRSS:"):
                return int(row.split()[1])
    return None


def elapsed(reader, word, pos, sentence):
    start = perf_counter()
    reader.lookup(word, pos=pos, context=sentence, exact=True, limit=1)
    duration = 1000 * (perf_counter() - start)
    if reader.sense_model.disabled:
        raise RuntimeError("Model failed during timing")
    return duration


def timing(current, teacher, rows):
    readers = [("current", current), ("candidate", teacher)]
    times = {name: [] for name, _ in readers}
    results = {}
    for name, reader in readers:
        graph = teacher_audit.GRAPH if name == "candidate" else contextual.FILES["sense.onnx"]
        # The benchmark runs in one thread. Scope the expected graph digest to
        # the worker's initial validation. Keep tokenizer and label checks intact.
        with patch.dict(contextual.FILES, {"sense.onnx": graph}):
            cold = elapsed(reader, "bank", "noun", "She put her money in the bank.")
        if reader.sense_model.worker is None:
            raise RuntimeError("Warmup did not start the worker")
        results[name] = dict(cold_ms=round(cold, 1))
    for i, (word, pos, sentence, _, _) in enumerate(rows):
        for name, reader in (reversed(readers) if i % 2 else readers):
            times[name].append(elapsed(reader, word, pos, sentence))
    for name, reader in readers:
        values = times[name]
        results[name].update(cases=len(values), median_ms=round(median(values), 1),
                             p95_ms=round(quantiles(values, n=20)[18], 1),
                             worker_rss_kib=resident(reader.sense_model))
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bundle", type=Path)
    parser.add_argument("wic", type=Path)
    parser.add_argument("mcl", type=Path)
    args = parser.parse_args()
    with LexCore() as current, LexCore() as teacher:
        if not current.sense_model or not current.sense_model.register_weights:
            parser.error("Install --senses before evaluation")
        teacher.sense_model = contextual.LocalModel(args.bundle.resolve())
        teacher.sense_model.register_weights = current.sense_model.register_weights
        print(timing(current, teacher, sample(args.wic, args.mcl)))
