"""Check reading contrasts in IPA, recording labels and locally synthesised PCM."""
from collections import Counter
from io import BytesIO
import re
import wave

from lexcore import LexCore, audio

# Each case gives the nonverb category and the contrasting feature.
STRESS = "consult incense object permit present proceeds protest record refund subject".split()
ENDING = "aggregate deliberate duplicate estimate separate underestimate".split()
CASES = {
    **{word: ("noun", r"^/ˈ", r"^/[^ˈ]+ˈ") for word in STRESS},
    **{word: ("adj" if word in ("deliberate", "separate") else "noun",
              r"[əɪ]t/$", r"(eɪ|ɛj)t/$") for word in ENDING},
    "lives": ("noun", r"aɪvz", r"lɪvz"),
    "does": ("noun", r"ʊz", r"[əʌ]z"),
}


def pcm(word, row):
    stream = audio.synthesize(word, row["region"], row["ipa"])
    with wave.open(BytesIO(stream)) as wav:
        frames = wav.readframes(wav.getframerate() * 5)
        if len(frames) < 1024:
            raise ValueError(f"No usable speech for {word}")
        return frames


def audit(engine, *, speech=True):
    counts = Counter()
    for word, (pos, first, second) in CASES.items():
        groups = {g["pos"]: g for g in engine.lookup(word)["groups"]}
        for region in ("UK", "US"):
            counts["pairs"] += 1
            rows = [next(row for row in groups[p]["regions"] if row["region"] == region)
                    for p in (pos, "verb")]
            counts["ipa_contrast"] += bool(re.search(first, rows[0]["ipa"])
                                           and re.search(second, rows[1]["ipa"]))
            for i, row in enumerate(rows):
                counts["recordings"] += bool(row["recording"])
                wrong = r"-(noun|adj|adjective)\d*\.ogg$" if i else r"-verb\d*\.ogg$"
                counts["conflicting_labels"] += bool(re.search(wrong, row["recording"], re.I))
            if speech:
                counts["distinct_pcm"] += pcm(word, rows[0]) != pcm(word, rows[1])
    return dict(counts)


if __name__ == "__main__":
    with LexCore() as reader:
        print(audit(reader))
