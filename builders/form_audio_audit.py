"""Compare pronunciation availability when a lookup resolves to a base word."""
from collections import Counter
from lexcore import LexCore, core


def audit(engine):
    results = Counter()
    study = engine.study_words()
    words = {f for f, in engine.db.execute("select distinct form from exceptions")}
    for word in study:
        words.update(engine.language_links(word)["inflections"])
    for form in sorted(words):
        if not form.isalpha():
            continue
        result = engine.lookup(form, limit=1)
        if result.get("match") != "lemma":
            continue
        group = result["groups"][0]
        entries = core.decoded_entries(core.entry_rows(engine.db, form))
        old = next((e for e in entries if e["pos"] == group["pos"]), None)
        before = core.pronunciation_rows(old, None, "") if old else result["regions"]
        after = engine.pronounce(form)["regions"]
        if ({r["region"] for r in after} != {"UK", "US"}
                or any(r["ipa"] and not r.get("ipaSource") for r in after)):
            raise ValueError(f"Incomplete regional metadata for {form}")
        results["forms"] += 1
        results["wrong_spelling_before"] += any(r["spelling"].casefold() != form for r in before)
        results["wrong_spelling_after"] += any(r["spelling"].casefold() != form for r in after)
        results["no_surface_entry"] += "formRegions" not in group
        for label, rows in (("before", before), ("after", after)):
            for region in ("UK", "US"):
                results[label + "_" + region] += any(
                    r["region"] == region and r["ipa"] and r["spelling"].casefold() == form
                    for r in rows)
            results[label + "_audio"] += any(r["recording"] and r["spelling"].casefold() == form for r in rows)
    return dict(results)


if __name__ == "__main__":
    with LexCore() as engine:
        print(audit(engine))
