"""Find short explanations that depend on knowing the same word family."""
import argparse
from collections import Counter
import json

from lexcore import LexCore
from lexcore.explanations import circular


def audit(engine, details=False):
    counts = Counter()
    for word in engine.study_words():
        result = engine.lookup(word, limit=1, example_limit=0)
        if not result.get("groups"):
            continue
        sense = result["groups"][0]["senses"][0]
        counts["checked"] += 1
        if not circular(word, sense["definition"]):
            continue
        counts["flagged"] += 1
        aid = sense.get("explanation", {}).get("text")
        status = "missing" if not aid else "also flagged" if circular(word, aid) else "alternative"
        counts[status] += 1
        if details:
            print(json.dumps(dict(word=word, id=sense["id"], definition=sense["definition"],
                                  explanation=aid, status=status), ensure_ascii=False))
    return dict(counts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    with LexCore() as engine:
        print(json.dumps(audit(engine, args.details)))
