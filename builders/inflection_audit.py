"""Paired first-sense recovery on examples with one attested inflection."""
import argparse
from collections import Counter
import re
from unittest.mock import patch

from lexcore import LexCore, core
from .context_audit import ranked_groups, predict


def surface_form(db, word, line):
    anchored = core.sentence_form(db, word, line)
    pattern = re.compile(r"[^\W\d_]+")
    original = pattern.findall(line.casefold())
    changed = pattern.findall(anchored.casefold())
    return next(x for x, y in zip(original, changed, strict=True) if x != y)


def audit(engine, surface=False):
    counts = Counter()
    for word in engine.study_words():
        result = engine.lookup(word, example_limit=None)
        if result.get("key") != word:
            continue
        senses = [(s, g["pos"]) for g in result["groups"] for s in g["senses"]
                  if not s.get("inflection")]
        if len(senses) < 2:
            continue
        labels = {s["id"]: pos for s, pos in senses}
        seen = Counter(x.casefold() for s, _ in senses for x in s["examples"])
        for sense, pos in senses:
            line = next((x for x in sense["examples"] if seen[x.casefold()] == 1
                         and sense["exampleSources"].get(x) != "lexcore-ai"
                         and 4 <= len(x.split()) <= 24 and x.endswith((".", "?", "!"))
                         and core.sentence_form(engine.db, word, x) != x), None)
            if not line:
                continue
            if surface:
                form = surface_form(engine.db, word, line)
                groups = ranked_groups(engine, form, line, limit=1)
                result = groups[0]["senses"][0] if groups else {}
                if groups and (alternative := groups[0].get("formAlternativeId")):
                    other = next(s for group in groups for s in group["senses"] if s["id"] == alternative)
                    counts["alternatives"] += 1
                    counts["alternative_bases"] += other["baseWord"] == word
                    counts["alternative_targets"] += other.get("baseReading", {}).get("id") == sense["id"]
                counts["cases"] += 1
                counts["direct"] += result.get("id") == sense["id"]
                counts["pointers"] += bool(result.get("inflection"))
                counts["linked"] += bool(result.get("baseWord"))
                counts["base"] += result.get("baseWord") == word
                if reading := result.get("baseReading"):
                    counts["targets"] += 1
                    counts["target_matches"] += reading["id"] == sense["id"]
                    if reading["preview"]:
                        counts["previews"] += 1
                        counts["preview_matches"] += reading["id"] == sense["id"]
                continue
            with patch.object(core, "sentence_form", lambda db, key, text: text):
                old = predict(engine, word, line)
            new = predict(engine, word, line)
            target = sense["id"]
            counts["cases"] += 1
            counts["old_pos"] += labels.get(old) == pos
            counts["new_pos"] += labels.get(new) == pos
            counts["old_exact"] += old == target
            counts["new_exact"] += new == target
            counts["gains"] += old != target == new
            counts["losses"] += old == target != new
    return dict(counts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--surface", action="store_true", help="Look up the form in the sentence")
    parser.add_argument("--without-senses", action="store_true", help="Disable optional sentence reranking")
    args = parser.parse_args()
    with LexCore(use_senses=not args.without_senses) as engine:
        print(engine.data_profile, audit(engine, args.surface))
