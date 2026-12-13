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


def surroundings(word, text):
    """Local two-word windows including the headword, for recurring constructions."""
    words = re.findall("[a-z']+", text.casefold())
    return {(offset, words[i + offset]) for i, token in enumerate(words) if token == word
            for offset in (-1, 1) if 0 <= i + offset < len(words)}


def frequent_reading(pairs, evidence, counts, shared):
    """Break a weak default only with a dominant usage count and distinctive words."""
    if len(pairs) < 2 or not counts:
        return None
    first = min((s for s, _ in pairs), key=lambda s: s["_priority"])
    if any(len(s.split()) >= 4 and not re.search(r"ſ|…|\[|\n", s)
           for s in first["examples"]):
        return None
    gloss, count = max(counts, key=lambda row: row[1])
    if count < 10 or count * 2 <= sum(n for _, n in counts):
        return None
    possible = []
    for i, (words, _, _) in enumerate(evidence):
        matched = gloss & words
        if not any(shared[t] == 1 and len(t) >= 4 for t in matched):
            continue
        if len(matched) >= 2 or (count >= 20 and len(words) <= 2 and matched):
            possible.append(i)
    return possible[0] if len(possible) == 1 else None


def local_grammar(forms, index):
    after = forms[index + 1] if 0 <= index < len(forms) - 1 else ""
    before = forms[index - 1] if index > 0 else ""
    # A nearby modal or a complete noun phrase beats a distant topic clue.
    modal = before in ("will", "can", "should", "must", "would", "could", "please")
    determiner = before in ("the", "a", "an", "my", "our", "his", "her", "their")
    strong_noun = determiner and after in ("", "in", "on", "of", "from", "was", "is")
    return before, after, modal, determiner, modal or strong_noun


def order(db, word, pos, pairs, context, model=None):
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
    before, after, modal, determiner, strong = local_grammar(forms, index)
    inferred = (
        "verb"
        if modal or before == "to"
        else "noun"
        if determiner
        else ""
    )
    grammar_weight = 15 if strong else 2
    if not inferred and index >= 0 and any(s["source"] != "oewn" for s, _ in pairs):
        if before in ("we", "they", "you", "i", "never", "don't", "did", "may", "might"):
            inferred = "verb"
        elif before in ("very", "quite", "too", "seems", "became", "rather"):
            inferred = "adj"
        elif after in ("is", "was", "has", "of"):
            inferred = "noun"
        elif word.endswith("ly") and after:
            inferred = "adv"
    window = surroundings(word, context) if context else set()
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
    frequent = frequent_reading(pairs, evidence, counts, shared)
    # With a strong grammatical cue, one or two topic words are often incidental.
    sentence = model and model.sentence_ranking and index >= 0 and len(forms) >= 3
    use_model = model and query and (grammar_weight != 15 or len(query) >= 3)
    vector = model.embed(context, word) if use_model else None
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
            neighbours = set()
            if window and sense["source"] != "oewn":
                for line in sense["examples"]:
                    neighbours.update(surroundings(word, line))
            local = sum(0.6 if t in {"a", "an", "the", "this", "my", "his", "her"} else 2
                        for _, t in window & neighbours)
            additional = tokens(sense.get("learnerDefinition", "")) - words
            score = (
                cues
                + grammar_weight * (pos == inferred)
                + local
                + min(2, len(query & additional))
                + sum(4 / shared[w] for w in query & words)
                + 3 * len(query & syn)
                + min(2, len(query & examples))
            )
            if score < 1.5:
                score = 0
            if vector and sentence:
                score += model.sentence_bonus(vector, word, sense)
            elif vector:
                similarity = model.affinity(vector, word, sense)
                score += max(0, similarity - 0.11) * 12
            sense["contextScore"] = round(score, 3)
        # Preserve reviewed readings and demote archaic senses.
        priority = sense.pop("_priority")
        scores.append(
            (
                (
                    sense["definition"] != context,
                    -score,
                    *priority,
                    i != frequent,
                    0 if i == 0 else 1 + i // 5,
                    -min(10, sense.get("wordnetCount", 0)),
                    i,
                ),
                (sense, entry),
            )
        )
    pairs[:] = [pair for _, pair in sorted(scores)]
