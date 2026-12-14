"""Use the same pre-review study and regional answers when checking editorial changes."""
import argparse
from itertools import chain
from unittest.mock import patch

from lexcore import LexCore, core, example_review
from . import context_audit, paired_audit, sense_audit


# Keep the original example order solely when extracting the reference sentence.
def original_order(sense):
    return sense["examples"]


def frozen(reader, module, *args):
    # Only the provider of reference sentences sees old data. Each prediction
    # sees production links and uses the benchmark's usual sentence masking.
    predict = module.predict
    changes = example_review.LINKS.copy()
    current_order = core.reading_examples

    def current(*values):
        with patch.dict(example_review.LINKS, changes), patch.object(core, "reading_examples", current_order):
            return predict(*values)

    with (patch.dict(example_review.LINKS, clear=True), patch.object(module, "predict", current),
          patch.object(core, "reading_examples", original_order)):
        return module.audit(reader, *args)


def reserved(reader, bucket):
    original = sense_audit.held_out

    def fixed(*args):
        with patch.dict(example_review.LINKS, clear=True):
            rows = list(original(*args))
        yield from rows

    with patch.object(sense_audit, "held_out", fixed):
        return sense_audit.compare(reader, bucket)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bucket", type=int, choices=(0, 1))
    args = parser.parse_args()
    with LexCore() as engine:
        if engine.data_profile != "enriched" or not engine.sense_model:
            raise ValueError("Requires enriched data and --senses")
        if args.bucket is not None:
            print(reserved(engine, args.bucket))
        else:
            print("study", frozen(engine, context_audit), flush=True)
            pairs = list(chain(core.REGIONAL.items(), paired_audit.candidates(engine)))
            print("regional", frozen(engine, paired_audit, pairs))
        if engine.sense_model.disabled:
            raise RuntimeError("Offline sense model failed")
