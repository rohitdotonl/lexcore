"""Frozen reader scorecard for b77b951. Recalculate from counts, without a local installation."""
from statistics import mean

WORDS = """nursery ideology cellar evolve emulation placid worldwide exterior converse database
thrilling bankruptcy vomit corpus certificate wrench gradual transit truthful mediate
regulatory hollow reconsider classy vicious
ceviche regress telegraphic mostly international basketball immigration direct attractive arise
dating artist substantial infestation laboratory skirt dumb comfortable reopen leap
friend willing before heartwarmer small""".split()


def reviewed(exceptions, sample=WORDS):
    failed = exceptions.split()
    if not set(failed) <= set(sample) or len(set(failed)) != len(failed):
        raise ValueError("Unknown or repeated review item")
    return len(sample) - len(failed), len(sample)


# Equal shares within each row. Keep the protocol fixed when evaluating later revisions.
BASELINE = {
    "Definitions": (20, {
        "specific": reviewed("evolve attractive heartwarmer"),
        "accessible": reviewed("emulation database regress immigration attractive dating substantial infestation heartwarmer"),
    }),
    "Context": (20, {"first ID": (381, 500)}),
    "Coverage": (10, {"word and category": (7940, 8078), "occurrences": (26323, 26605)}),
    "Examples": (10, {
        "useful first sentence": reviewed(
            "ideology emulation placid corpus gradual transit truthful ceviche regress telegraphic "
            "international direct attractive arise artist substantial laboratory reopen heartwarmer small"
        ),
        "three distinct examples": (1438, 2637),
    }),
    "Everyday meaning": (10, {
        "likely first meaning": reviewed("transit hollow regress attractive arise substantial"),
        "first category": (15788, 19227),
    }),
    "Learning support": (10, {
        "sentence prompt": (2637, 2637), "definition recall": (2630, 2637),
        "plain explanation": (1437, 2637),
        "informative blank": reviewed(
            "ideology placid worldwide converse corpus gradual transit truthful vicious", WORDS[:25]
        ),
    }),
    "Relations and usage": (8, {
        "useful guidance": reviewed(
            "cellar worldwide thrilling corpus certificate truthful hollow vicious telegraphic "
            "international direct artist substantial comfortable reopen friend heartwarmer"
        ),
        "confusable distinction": (20, 20),
    }),
    "Pronunciation and regions": (5, {
        "UK IPA": (49, 50), "US IPA": (48, 50),
        "regional pairs": (76, 76), "sound checks": (20, 20),
    }),
    "Search and spelling": (4, {
        "reverse first": (98, 120), "reverse top five": (115, 120), "typo top three": (192, 200),
    }),
    "Speed and resources": (3, {"plain under 100 ms": (299, 300), "sentence under 500 ms": (56, 100),
                                "within 2 GB": (0, 1)}),
}


def scores(data):
    if sum(weight for weight, _ in data.values()) != 100:
        raise ValueError("Weights must sum to 100")
    result = {}
    for name, (weight, measures) in data.items():
        if weight <= 0 or not measures or any(not 0 <= hits <= n or n <= 0 for hits, n in measures.values()):
            raise ValueError(f"Invalid score inputs for {name}")
        result[name] = 10 * mean(hits / n for hits, n in measures.values())
    total = sum(result[k] * data[k][0] for k in result) / 100
    return result, total


if __name__ == "__main__":
    rows, total = scores(BASELINE)
    for name, score in rows.items():
        print(f"{name:28} {BASELINE[name][0]:2}%  {score:4.1f}")
    print(f"b77b951 provisional reader index {total:.1f}/10")
