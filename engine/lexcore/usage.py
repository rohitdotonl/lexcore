"""Present sourced usage tags together without changing the sense or its evidence."""

NOTES = {
    "transitive": "The verb takes a direct object.",
    "intransitive": "The verb can stand without a direct object.",
    "ambitransitive": "The verb can be used with or without a direct object.",
    "reflexive": "The action refers back to the subject, as in “she taught herself”.",
    "countable": "You can count individual items in this sense.",
    "uncountable": "Usually used without a number in this sense.",
    "plural": "Used in the plural.",
    "plural-only": "Used only in the plural in this sense.",
    "plural-normally": "Usually used in the plural.",
    "in-plural": "This meaning occurs in the plural.",
    "attributive": "Used before a noun.",
    "predicative": "Used after a linking verb such as “be” or “seem”.",
    "not-comparable": "Normally used without comparative or superlative forms.",
    "informal": "Mainly used in casual conversation or writing.",
    "formal": "Mainly used in formal speech or writing.",
    "colloquial": "Typical of everyday conversation.",
    "slang": "Very informal and often associated with a particular group.",
    "figuratively": "This meaning uses an image or comparison.",
    "archaic": "An old-fashioned sense that may be used for deliberate effect.",
    "dated": "This use may sound old-fashioned today.",
    "obsolete": "This sense has fallen out of use.",
    "historical": "Refers to something from an earlier period.",
    "rare": "This particular meaning is rarely used.",
    "dialectal": "Used in a particular regional or local variety of English.",
    "nonstandard": "Outside standard usage in this sense.",
    "derogatory": "Expresses a negative judgement and may cause offence.",
    "offensive": "This use can cause offence.",
    "vulgar": "Many readers may find this wording crude.",
    "euphemistic": "A less direct way of referring to a sensitive subject.",
    "literary": "More typical of literary writing than everyday speech.",
    "poetic": "Used especially in poetry.",
}

DISPLAY = {
    "not-comparable": "not normally compared",
    "in-plural": "in the plural",
    "plural-normally": "usually plural",
    "plural-only": "plural only",
    "figuratively": "figurative",
    "ambitransitive": "transitive or intransitive",
}

# Each combined statement replaces two potentially contradictory notes.
BOTH = (
    (
        ("countable", "uncountable"),
        "countable or uncountable",
        "Use the countable form for separate items and the uncountable form for an amount or a general idea.",
    ),
    (("transitive", "intransitive"), DISPLAY["ambitransitive"], NOTES["ambitransitive"]),
    (
        ("attributive", "predicative"),
        "attributive or predicative",
        "Can come before a noun or after a linking verb such as “be”.",
    ),
)
FREQUENCY = {"usually", "often", "sometimes"}


def entries(tags):
    remaining = set(tags)
    for pair, wording, note in BOTH:
        if remaining.issuperset(pair):
            remaining.difference_update(pair)
            if "transitive" in pair:
                remaining.discard("ambitransitive")
            yield pair[0], wording, note
    # Source tags are unordered. Only attach a frequency when the scope is clear.
    qualifiers = remaining & FREQUENCY
    if len(remaining) == 2 and len(qualifiers) == 1:
        tag = next(iter(remaining - qualifiers))
        if tag in {"countable", "uncountable", "transitive", "intransitive", "plural"}:
            freq = next(iter(qualifiers))
            yield tag, f"{freq} {tag}", f"{freq.capitalize()} {tag} in this sense."
            return
    for tag in tags:
        if tag in remaining:
            remaining.remove(tag)
            yield tag, DISPLAY.get(tag, tag), NOTES.get(tag)


def labels(tags):
    return [label for _, label, _ in entries(tags)]


def guidance(tags):
    return [{"label": tag, "explanation": note} for tag, _, note in entries(tags) if note]
