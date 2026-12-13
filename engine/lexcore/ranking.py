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
    "light": [
        ("little actual weight", "carry lift pack suitcase backpack luggage heavy weight bag feather"),
        ("little physical weight", "carry lift pack suitcase backpack luggage heavy weight bag feather"),
        ("source of illumination", "lamp bulb candle torch flashlight"),
    ],
    "spring": [
        ("water springing from", "mountain water stream drank drink fresh mineral underground"),
        ("flow of ground water", "mountain water stream drank drink fresh mineral underground"),
        ("season of", "flowers bloom blossom march april winter summer autumn"),
        ("elastic mechanical", "mattress coil suspension mechanism compressed"),
        ("metal elastic", "mattress coil suspension mechanism compressed"),
    ],
    "fine": [
        ("issue a fine", "speeding parking traffic penalty"),
        ("fee levied as punishment", "pay paid paying speeding parking traffic penalty"),
        ("money extracted as a penalty", "pay paid paying speeding parking traffic penalty"),
    ],
    "draft": [
        ("written work", "essay article manuscript novel report editor revision revised submitted"),
    ],
    "bow": [
        ("knot with two loops", "tied tie ribbon shoelaces laces gift wrapping"),
    ],
    "wound": [
        ("of wind", "clock watch thread spool string yarn rope coil scarf around"),
        ("an injury", "healed healing bandage cut stitches bleeding"),
    ],
    "charge": [
        ("of a crime that", "judge court criminal dismissed charges jury indictment"),
        ("criminal law", "judge court criminal dismissed charges jury indictment"),
        ("price charged", "fee cost price bill service"),
        ("replenish energy", "phone battery laptop charger plug"),
        ("amount of money", "fee cost price bill service"),
        ("make an accusatory", "police prosecutor crime fraud theft"),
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
    index = forms.index(word) if word in forms else -1
    after = forms[index + 1] if 0 <= index < len(forms) - 1 else ""
    before = forms[index - 1] if index > 0 else ""
    # A nearby modal or a complete noun phrase beats a distant topic clue.
    modal = before in ("will", "can", "should", "must", "would", "could", "please")
    determiner = before in ("the", "a", "an", "my", "our", "his", "her", "their")
    strong_noun = determiner and after in ("", "in", "on", "of", "from", "was", "is")
    inferred = (
        "verb"
        if modal or before == "to"
        else "noun"
        if determiner
        else ""
    )
    grammar_weight = 15 if modal or strong_noun else 2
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
                + grammar_weight * (pos == inferred)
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
