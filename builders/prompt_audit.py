"""Diagnostic only. Compare in-house practice prompts with unassisted context ranking."""
from collections import Counter

from lexcore import LexCore
from lexcore.study_examples import PRACTICE
from lexcore.study_prompts import PROMPTS
from .context_audit import ranked_groups


def audit(engine, rows):
    counts = Counter()
    for target, (word, line) in rows:
        groups = ranked_groups(engine, word, line)
        ids = [s["id"] for s in groups[0]["senses"]] if groups else []
        counts["cases"] += 1
        counts["first"] += target in ids[:1]
        counts["first three in leading category"] += target in ids[:3]
        counts["correct category"] += target in ids
    if engine.sense_model and engine.sense_model.disabled:
        raise RuntimeError("Offline sense model failed")
    return dict(counts)


if __name__ == "__main__":
    with LexCore() as reader:
        if reader.data_profile != "enriched":
            raise ValueError("Enriched definitions required")
        print("Study only", audit(reader, PROMPTS.items()), flush=True)
        examples = ((key, (word, line)) for key, (word, lines) in PRACTICE.items() for line in lines)
        print("Entry examples", audit(reader, examples))
