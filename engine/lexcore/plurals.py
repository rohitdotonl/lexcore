"""Noun countability and verified plural forms, independent of editorial defaults."""

import re


def mass_only(sense):
    tags = set(sense["tags"])
    return "uncountable" in tags and not tags.intersection(
        {"countable", "plural", "in-plural", "plural-only", "plural-normally"})


def count_only(sense, excluded):
    tags = set(sense["tags"])
    return ("countable" in tags and not sense.get("inflection") and not excluded.intersection(tags)
            and not tags.intersection({"uncountable", "nonstandard", "slang", "vulgar", "derogatory",
                                       "offensive", "proscribed", "misspelling"}))


def prefer_plural(source, original, groups, excluded):
    """A direct plural lookup can distinguish a count noun from a mass noun."""
    pos, pairs = groups[0]
    if pos != "noun" or len(pairs) < 2:
        return
    if not plural_link(source, original):
        return
    # Stop at the first competing interpretation. A mixed or unlabelled
    # reading might already fit the plural, even without a separate example.
    for index, (sense, _) in enumerate(pairs[:4]):
        if mass_only(sense):
            continue
        if index and count_only(sense, excluded):
            pairs.insert(0, pairs.pop(index))
        return


def plural_link(source, original):
    return any(
        entry["pos"] == "noun" and source in entry.get("commonLemmas", ())
        and any(set(s["tags"]) == {"form-of", "plural"}
                and s["definition"].casefold().rstrip(".") == "plural of " + source
                for s in entry["senses"])
        for entry in original
    )


def refine(db, source, original, evidence, pairs, excluded):
    """Use number only after a noun has won a genuine sentence comparison."""
    if evidence == original or len(pairs) < 2:
        return
    first, second = pairs[0][0], pairs[1][0]
    gap = first["contextScore"] - second["contextScore"]
    if not 0 <= gap < 12 or not mass_only(first) or not count_only(second, excluded):
        return
    from . import contextual, core

    form = contextual.surface_form(source, evidence, original)
    if not form or not plural_link(source, core.decoded_entries(core.entry_rows(db, form))):
        return
    first["contextScore"] = round(first["contextScore"] - 12, 4)
    pairs.sort(key=lambda pair: -pair[0]["contextScore"])


def standalone(sense, entry):
    """Resolve 'such use' only against an adjacent, unrestricted source reading."""
    readings = entry["senses"]
    if (len(readings) < 2 or readings[1] is not sense or entry.get("provider") != "wiktionary"
            or sense.get("inflection") or set(sense["tags"]) != {"countable"}):
        return None
    previous = readings[0]
    if (set(previous["tags"]) != {"uncountable"} or previous.get("inflection")
            or any(item.get("source", "wiktionary") != "wiktionary" for item in (previous, sense))):
        return None
    base, detail = previous["definition"], sense["definition"]
    if (not base.endswith(".") or len(base) + len(detail) > 395
            or re.search(r"[\[\]{}<>|…]|https?://|\bsenses? \d", base + " " + detail, re.I)
            or re.match(r"(?:Synonym|Alternative|Clipping|Abbreviation|Ellipsis) of ", base, re.I)):
        return None
    match = re.search(r"\b(?:this |such (?:an? )?)(?!as\b)([a-z]+(?: [a-z]+)?)", detail, re.I)
    if not match:
        return None
    words = set(re.findall(r"[a-z]{3,}", base.casefold()))
    targets = set(match[1].casefold().split())
    if targets.intersection({"kind", "type", "sort"}):
        targets = set(re.findall(r"[a-z]{4,}", detail[:match.start()].casefold())) - {"particular", "specific"}
    targets.difference_update({"the", "and", "for", "with", "from", "that", "which"})
    return base + " " + detail if words.intersection(targets) else None
