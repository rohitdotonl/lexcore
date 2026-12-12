"""Lexical evidence only. A tie retains dictionary order."""

import re
from collections import Counter
from hashlib import sha256


def identifier(*values):
    return sha256("\0".join(values).encode()).hexdigest()[:24]


def tokens(text):
    return set(re.findall("[a-z]{3,}", text.casefold())) - {
        "the",
        "and",
        "but",
        "she",
        "her",
        "his",
        "they",
        "them",
        "this",
        "that",
        "with",
        "from",
        "into",
        "was",
        "are",
        "who",
        "which",
        "had",
        "have",
        "has",
        "can",
        "for",
        "not",
        "you",
        "out",
        "about",
        "some",
        "when",
        "would",
        "will",
        "could",
        "our",
        "their",
        "were",
        "been",
        "did",
        "its",
    }


# Guard each cue by a fragment of the intended source definition.
CUES = {
    "bank": [
        ("slope beside a body of water", "river stream lake creek water shore fishing riverside"),
        ("financial institution", "cash money account deposit deposited mortgage loan savings"),
        ("edge of river", "river stream lake creek water shore fishing riverside"),
        (
            "place and borrow",
            "loan mortgage deposit deposited money cash savings account atm",
        ),
    ],
    "lead": [
        ("metal element", "metal poisoning toxic paint pipes pencil element"),
        ("direct with authority", "team project company group"),
        ("guide or conduct in", "guide way path road"),
    ],
    "bass": [
        ("freshwater fish", "caught lake fishing fish river"),
        ("instrument that plays", "guitar strings band play played"),
        ("spectrum of sound", "music sound speaker headphones"),
    ],
    "charge": [
        ("replenish energy", "phone battery laptop charger plug"),
        ("amount of money", "fee cost price bill service"),
        ("formally accuse", "police prosecutor crime fraud theft"),
    ],
    "read": [
        ("simple past", "yesterday ago previously already last"),
        ("interpret letters", "every tomorrow daily usually often"),
    ],
}


def order(db, word, pos, pairs, context):
    seen = {}
    for sense, entry in pairs:
        gloss = " ".join(sense["definition"].casefold().split()).rstrip(".")
        if not gloss:
            continue
        if gloss in seen:
            previous = seen[gloss][0]
            for k in ["examples", "synonyms", "antonyms", "tags"]:
                previous[k] = list(dict.fromkeys(previous[k] + sense[k]))
            previous["exampleSources"].update(sense["exampleSources"])
            previous["relationTargets"].update(sense["relationTargets"])
            continue
        seen[gloss] = (sense, entry)
        sense["id"] = identifier(word, pos, gloss)
    pairs[:] = seen.values()
    counts = [
        (tokens(g.split(";")[0]), n)
        for g, n in db.execute(
            "select gloss,count from counts where word=? and pos=?", (word, pos)
        )
    ]
    query = tokens(context) - tokens(word)
    forms = re.findall("[a-z']+", context.casefold())
    before = (
        forms[forms.index(word) - 1] if word in forms and forms.index(word) > 0 else ""
    )
    inferred = (
        "verb"
        if before in ("to", "will", "can", "should", "must", "would")
        else "noun"
        if before in ("the", "a", "an", "my", "our")
        else ""
    )
    evidence = []
    for sense, _ in pairs:
        words = tokens(sense["definition"]) - tokens(word)
        overlap = max(
            (
                n
                for t, n in counts
                if len(t & words) >= 2 and len(t & words) >= 0.65 * len(t | words)
            ),
            default=0,
        )
        if overlap:
            sense["wordnetCount"] = overlap
        evidence.append(
            (
                words,
                tokens(" ".join(sense["synonyms"])),
                tokens(" ".join(sense["examples"])),
            )
        )
    shared = Counter(w for words, _, _ in evidence for w in words)
    scores = []
    for i, ((sense, entry), (words, syn, examples)) in enumerate(zip(pairs, evidence)):
        score = 0
        if context:
            cues = max(
                (
                    12
                    for fragment, clues in CUES.get(word, [])
                    if fragment in sense["definition"].lower()
                    and query.intersection(clues.split())
                ),
                default=0,
            )
            score = (
                cues
                + 2 * (pos == inferred)
                + sum(4 / shared[w] for w in query & words)
                + 3 * len(query & syn)
                + min(2, len(query & examples))
            )
            if score < 1.5:
                score = 0
            sense["contextScore"] = round(score, 3)
        # Preserve reviewed readings and demote archaic senses.
        priority = sense.pop("_priority")
        scores.append(
            (
                (
                    -score,
                    *priority,
                    0 if i == 0 else 1 + i // 5,
                    -min(10, sense.get("wordnetCount", 0)),
                    i,
                ),
                (sense, entry),
            )
        )
    pairs[:] = [pair for _, pair in sorted(scores)]
