"""Time alternating ordinary and extended lookups on WiC development sentences."""
import argparse
from itertools import islice
from pathlib import Path
from statistics import mean, median
from time import perf_counter
from unittest.mock import patch

from lexcore import LexCore, contextual
from .wic_audit import cases


def measure(engine, archive):
    if not engine.sense_model or not engine.grammar_weights:
        raise ValueError("Install the optional sense model")
    timings = {"standard": [], "expanded": []}
    compare = contextual.extend_shortlist
    engine.lookup("bank", context="I went to the bank.")
    for i, (word, pos, sentence, _, _) in enumerate(islice(cases(archive, "dev"), 80)):
        for mode in reversed(timings) if i % 2 else timings:
            with patch.object(contextual, "extend_shortlist", compare if mode == "expanded" else skip):
                start = perf_counter()
                engine.lookup(word, pos=pos, context=sentence, exact=True, limit=1)
                timings[mode].append(1000 * (perf_counter() - start))
    if engine.sense_model.disabled:
        raise RuntimeError("Offline sense model failed")
    for mode, times in timings.items():
        print(f"{mode} (ms) median {median(times):.1f}, p95 {sorted(times)[75]:.1f}, mean {mean(times):.1f}")


def skip(*args):
    pass


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    with LexCore() as reader:
        measure(reader, parser.parse_args().archive)
