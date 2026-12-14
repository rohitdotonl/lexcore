"""Check word-only noun choices against unique, attested examples of each plural."""
import argparse
from collections import Counter
from pathlib import Path
import json
import re
from unittest.mock import patch
import zlib

from lexcore import LexCore, defaults
from .noun_audit import digest
from .pos_audit import cases


def candidates(reader):
    roots = set()
    for word, payload in reader.db.execute("select key,entry from entries"):
        entry = json.loads(zlib.decompress(payload))
        if entry["pos"] == "noun" and any(
                "uncountable" in s["tags"] and "countable" not in s["tags"] for s in entry["senses"]):
            roots.add(word)
    seen = set()
    for form, root in reader.db.execute("select form,lemma from forms"):
        if root in roots and form.isalpha() and form not in seen and any(
                f["lemma"] == root and f["pos"] == "noun" and "plural" in f["tags"]
                for f in reader.forms(form)):
            seen.add(form)
            yield form


def audit(reader):
    counts = Counter()
    for form in candidates(reader):
        counts["forms"] += 1
        result = reader.lookup(form, example_limit=None)
        groups = result.get("groups")
        if not groups or result.get("match") != "lemma" or groups[0]["pos"] != "noun":
            continue
        senses = groups[0]["senses"]
        if len(senses) < 2:
            continue
        counts["ambiguous"] += 1
        with patch.object(defaults, "prefer_plural", lambda *args: None):
            previous = reader.lookup(form, example_limit=None)
        before = previous["groups"][0]["senses"]
        if result["key"] != previous["key"] or {s["id"] for s in senses} != {s["id"] for s in before}:
            raise ValueError(f"Changed source or reading IDs for {form}")
        first, updated = before[0]["id"], senses[0]["id"]
        counts["changed"] += first != updated
        match = re.compile(r"(?<![\w-])" + re.escape(form) + r"(?![\w-])", re.I)
        targets = {s["id"] for s in senses if not s.get("inflection") and any(
            match.search(line) and s["exampleSources"][line] != "lexcore-ai"
            for line in s["examples"])}
        if len(targets) == 1:
            counts["scored"] += 1
            counts["before"] += first in targets
            counts["after"] += updated in targets
            if first != updated:
                counts["gain" if updated in targets else "loss" if first in targets else "neither"] += 1
    return counts


def pilot(reader, files):
    """Compare word-only predictions with the two readings reviewed per sentence."""
    labels = json.loads(Path(__file__).with_name("plural_pilot.json").read_text())
    counts = Counter()
    forms = set()
    expected = {(tag, key): (ids, accepted) for tag, key, ids, accepted in labels}
    for tag, path in zip(("EWT", "GUM", "PUD"), files, strict=True):
        for form, line, pos, lemma in cases(path, lemmas=True):
            if pos != "noun" or form == lemma:
                continue
            key = digest(form + "\n" + line)[:20]
            if (tag, key) not in expected:
                continue
            ids, accepted = expected.pop((tag, key))
            with patch.object(defaults, "prefer_plural", lambda *args: None):
                old = reader.lookup(form)
            new = reader.lookup(form)
            before, after = [r["groups"][0]["senses"][0]["id"] for r in (old, new)]
            if new["key"] != lemma or sorted([before, after]) != ids or not set(accepted) <= set(ids):
                raise ValueError(f"Recheck changed choices for {form}")
            counts["cases"] += 1
            counts["before"] += before in accepted
            counts["after"] += after in accepted
            counts["both"] += len(accepted) == 2
            counts["neither"] += not accepted
            forms.add(form)
    if expected or counts["cases"] != len(labels):
        raise ValueError("Incomplete pilot, check the three input files and their order")
    counts["forms"] = len(forms)
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", nargs=3, type=Path, metavar=("EWT", "GUM", "PUD"))
    args = parser.parse_args()
    with LexCore() as engine:
        if engine.data_profile != "enriched":
            raise ValueError("Requires enriched dictionary")
        print(pilot(engine, args.pilot) if args.pilot else audit(engine))
