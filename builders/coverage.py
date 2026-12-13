"""Measure first-sense coverage independently of editorial correctness."""
from collections import Counter
import os

from lexcore import LexCore


def measure(engine):
    counts = Counter()
    for word in engine.study_words():
        counts["Study words"] += 1
        card = engine.study(word)["card"]
        if card:
            counts["Grammar notes"] += bool(card["grammar"])
            counts["Word family"] += bool(card["family"])
            counts["Synonym comparisons"] += bool(card["alternatives"])
            counts["Observed patterns"] += bool(card["patterns"])
            prompt = card["prompt"]
            counts["Sentence question"] += bool(prompt)
            if card["recall"] and (plain := card["sense"].get("explanation")):
                counts["Plain recall clue"] += card["recall"]["text"] == plain["text"]
            counts["Definition question"] += bool(card["recall"])
            counts["Either practice mode"] += bool(prompt or card["recall"])
            if prompt:
                restored = prompt["text"]
                for answer in prompt["answers"]:
                    restored = restored.replace("____", answer, 1)
                if restored != prompt["sentence"] or not prompt["source"]:
                    raise ValueError(f"Invalid practice question for {word}")
        result = engine.lookup(word, limit=1, example_limit=3)
        groups = result.get("groups")
        if not groups or not groups[0]["senses"]:
            continue
        sense = groups[0]["senses"][0]
        counts["First definition"] += bool(sense["definition"].strip())
        aid = sense.get("explanation")
        counts["Explain simply"] += bool(aid)
        for source in ("simple", "lexcore-ai", "lexcore-rule"):
            counts[f"Explanation from {source}"] += bool(aid and aid["source"] == source)
        counts["Learner definition"] += bool(sense.get("learnerDefinition"))
        counts["Linked expressions"] += bool(result.get("phrases") or result.get("combinations"))
        counts["Inflected forms"] += bool(result.get("inflections"))
        examples = sense["examples"]
        counts["AI practice examples"] += any(sense["exampleSources"][x] == "lexcore-ai" for x in examples)
        counts["At least one example"] += bool(examples)
        counts["Three distinct examples"] += len(set(examples)) == 3
        regions = {r["region"] for r in sense["regions"] if r["ipa"]}
        for region in ("UK", "US"):
            counts[region + " IPA"] += region in regions
        counts["Both transcriptions"] += {"UK", "US"} <= regions
    return counts


def report(engine):
    counts = measure(engine)
    total = counts.pop("Study words", 0)
    if not total:
        raise ValueError("Empty study list")
    rows = [f"## Study coverage ({engine.data_profile})", "", "| Feature | Words |", "|---|---:|"]
    rows.extend(f"| {label} | {count}/{total} |" for label, count in counts.items())
    print(*rows, sep="\n")
    if path := os.getenv("GITHUB_STEP_SUMMARY"):
        with open(path, "a") as output:
            print(*rows, sep="\n", file=output)


if __name__ == "__main__":
    with LexCore() as engine:
        report(engine)
