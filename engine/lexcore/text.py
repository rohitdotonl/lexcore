"""Shared word normalisation and gloss vocabulary."""
import re
import unicodedata


WORD = re.compile(r"[^\W\d_]+(?:[ '-][^\W\d_]+)*\Z")

LOW_PRIORITY = {
    "archaic",
    "obsolete",
    "dated",
    "rare",
    "uncommon",
    "nonstandard",
    "historical",
}

PART_OF_SPEECH_ORDER = {"noun": 0, "verb": 1, "adj": 2, "adv": 3}

# Only use external examples with a matched meaning. A shared headword alone
# is insufficient (e.g. a financial bank versus the side of a river).
STOP = {
    "with",
    "from",
    "when",
    "that",
    "into",
    "used",
    "this",
    "which",
    "someone",
    "something",
    "person",
    "people",
    "being",
    "what",
    "having",
    "about",
    "other",
    "your",
    "some",
    "especially",
    "such",
    "have",
    "they",
    "their",
    "than",
    "where",
    "thing",
    "very",
    "also",
    "often",
    "usually",
    "another",
    "more",
    "like",
}


def normalized(value):
    if not isinstance(value, str):
        return ""
    value = (
        value.strip().strip('“”"‘’.,!?():;').translate(str.maketrans("‐‑–—", "----"))
    )
    value = (
        unicodedata.normalize("NFC", " ".join(value.split()))
        .replace("’", "'")
        .casefold()
    )
    return value if len(value) <= 80 and WORD.fullmatch(value) else ""


def keywords(text, word):
    return (
        set(re.findall(r"[a-z]{4,}", text.casefold()))
        - STOP
        - {word, word + "s", word + "ed", word + "ing"}
    )


def short(value, size=480):
    return " ".join(value.split())[:size] if isinstance(value, str) else ""
