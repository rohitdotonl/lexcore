"""Read-only vocabulary queries shared by clients."""
import re


def example_forms(db, result):
    """Match only attested inflections of the displayed headword in these examples."""
    head = result["key"].split()
    terms = set(head)
    tokens = {
        token
        for group in result["groups"]
        for sense in group["senses"]
        for example in sense["examples"]
        for token in re.findall(r"[^\W\d_]+(?:['-][^\W\d_]+)*", example.casefold().replace("’", "'"))
    }
    matches = {word: [word] for word in terms}
    # Only use variants explicitly supplied by an inherited reading. A general
    # spelling pair can also contain unrelated meanings, e.g. check and cheque.
    if len(head) == 1:
        variants = {s["sourceSpelling"] for g in result["groups"] for s in g["senses"]
                    if s.get("sourceSpelling")}
        for other in sorted(variants - terms):
            matches[other] = matches[head[0]]
            if other in tokens:
                matches[other].append(other)
        terms.update(variants)
    candidates = sorted(tokens - terms)
    for start in range(0, len(candidates), 300):
        chunk = candidates[start:start + 300]
        slots = ",".join("?" for _ in chunk)
        rows = db.execute(
            f"SELECT form,lemma FROM forms WHERE form IN ({slots}) "
            f"UNION SELECT form,lemma FROM exceptions WHERE form IN ({slots})",
            chunk + chunk,
        )
        for form, lemma in rows:
            if lemma in terms:
                matches[lemma].append(form)
    return [list(dict.fromkeys(matches[word])) for word in head]


def study_words(db):
    """Return a deterministic list of intermediate and advanced headwords."""
    if db.execute("SELECT 1 FROM main.sqlite_master WHERE type='table' AND name='reading_list'").fetchone():
        return tuple(row[0] for row in db.execute("SELECT word FROM reading_list ORDER BY word"))
    words = db.execute("""
        SELECT DISTINCT levels.word FROM levels JOIN frequency USING(word)
        WHERE level IN ('B2','C1','C2') AND zipf BETWEEN 300 AND 465
          AND pos IN ('noun','adj','verb','adv') AND length(levels.word) BETWEEN 5 AND 13
          AND levels.word NOT GLOB '*[^a-z]*'
        ORDER BY levels.word
    """).fetchall()
    return tuple(row[0] for row in words)


def focus_examples(db, result):
    """A synonym's example is not an example of this headword."""
    key = result["key"]
    if not key.isalpha():
        return
    senses = [s for g in result["groups"] for s in g["senses"]]
    spelling = re.compile(r"(?<![\w-])" + re.escape(key) + r"(?![\w-])", re.I)
    pending = [s for s in senses if any(not spelling.search(x) for x in s["examples"])]
    if not pending:
        return
    for source in {s.get("sourceSpelling") for s in pending}:
        selected = [s for s in pending if s.get("sourceSpelling") == source]
        forms = example_forms(db, {"key": key, "groups": [{"senses": selected}]})[0]
        match = re.compile(r"(?<![\w-])(?:" + "|".join(map(re.escape, forms)) + r")(?![\w-])", re.I)
        for sense in selected:
            sense["examples"] = [x for x in sense["examples"] if match.search(x)]
            if source:
                sense["examples"].sort(key=lambda line: not spelling.search(line))


REFERENCE = re.compile(
    r"(?:alternative (?:spelling|form)|synonym|(?:american|british) standard spelling)"
    r" of ([a-z'-]+(?: [a-z'-]+)*?)(?: in its various senses)?\.", re.I
)


SHORT_FORM = re.compile(
    r"(?:clipping|ellipsis|abbreviation|initialism|acronym|short(?:ened)? form)"
    r" of ([a-z'-]+(?: [a-z'-]+)*)[.]?", re.I
)


def referenced_reading(word, readings):
    """One unambiguous sense, or a single sense explicitly pointing back."""
    if len(readings) == 1:
        return readings[0]
    reverse = [s for s in readings if any(label.casefold() == word for label in s["synonyms"])]
    return reverse[0] if len(reverse) == 1 else None


def reference(db, word, pos, sense):
    """Resolve one explicit reference, keeping the source gloss and part of speech."""
    from . import core
    short = SHORT_FORM.fullmatch(sense["definition"])
    match = short or REFERENCE.fullmatch(sense["definition"])
    if not match:
        return None
    target = core.normalized(match[1])
    if not target or target == word or not db.execute(
            "select 1 from entries where key=? limit 1", (target,)).fetchone():
        return None
    # core.lookup does not expand references, so cycles cannot recurse.
    result = core.lookup(db, target, exact=True)
    if result.get("key") != target:
        return None
    for group in result.get("groups", []):
        if group["pos"] != pos:
            continue
        if short or sense["definition"].casefold().startswith("synonym of "):
            other = referenced_reading(word, group["senses"])
        else:
            other = group["senses"][0]
        if (not other or other.get("inflection") or REFERENCE.fullmatch(other["definition"])
                or SHORT_FORM.fullmatch(other["definition"])
                or core.LOW_PRIORITY.intersection(other["tags"])):
            return None
        return dict(word=target, label=match[1], id=other["id"], definition=other["definition"],
                    source=other["source"])
    return None


FORM_GLOSS = re.compile(
    r"(?:simple past(?: and past participle)?|past participle|past|plural|"
    r"present participle(?: and gerund)?|third-person singular simple present indicative)"
    r" of ([a-z]+)\.?"
)


def form_reference(db, word, pos, sense):
    """Require agreement between an unqualified gloss, form index and entry."""
    from . import core
    if (not sense.get("inflection") or pos not in ("noun", "verb")
            or not word.isalpha() or core.LOW_PRIORITY.intersection(sense["tags"])):
        return None
    match = FORM_GLOSS.fullmatch(sense["definition"])
    if not match:
        return None
    target = match[1]
    if target == word or not db.execute(
            "select 1 from forms where form=? and lemma=? "
            "union all select 1 from exceptions where form=? and lemma=? and pos=?",
            (word, target, word, target, pos)).fetchone():
        return None
    entries = core.decoded_entries(core.entry_rows(db, target))
    if any(entry["pos"] == pos and any(not s.get("inflection") for s in entry["senses"])
           for entry in entries):
        return target
    return None


def split_form(db, word, entries):
    """Keep both readings of forms like lives when the noun and verb roots differ."""
    if not {"noun", "verb"} <= {e["pos"] for e in entries}:
        return False
    roots = {"noun": set(), "verb": set()}
    for entry in entries:
        pos = entry["pos"]
        if pos in roots:
            for sense in entry["senses"]:
                if base := form_reference(db, word, pos, sense):
                    roots[pos].add(base)
    return (len(roots["noun"]) == len(roots["verb"]) == 1
            and roots["noun"] != roots["verb"])


def base_reading(engine, word, base, pos, sentence, sense_model):
    """Keep the attested part of speech when following one form in context."""
    from . import contextual, core

    if not engine.grammar_weights or not contextual.marked(word, sentence):
        return None
    if core.sentence_form(engine.db, base, sentence) == sentence:
        return None
    # Call core once. Public lookup would recursively expand more form pointers.
    result = core.lookup(engine.db, base, exact=True, context=sentence, requested_pos=pos,
                         model=engine._vectors(), grammar_weights=engine.grammar_weights,
                         sense_model=sense_model)
    if result.get("key") != base:
        return None
    for group in result.get("groups", []):
        if group["pos"] != pos:
            continue
        readings = group["senses"]
        best = readings[0]
        if (best.get("inflection") or core.LOW_PRIORITY.intersection(best["tags"])
                or REFERENCE.fullmatch(best["definition"]) or SHORT_FORM.fullmatch(best["definition"])):
            return None
        # A gap is evidence for a preview, never a calibrated probability.
        gap = best["contextScore"] - readings[1]["contextScore"] if len(readings) > 1 else None
        return {"word": base, "pos": pos, "id": best["id"], "definition": best["definition"],
                "source": best["source"], "preview": gap is None or gap >= 12}
    return None


# Explicit complements only. Neither a shared stem nor an inferred synonym
# is enough evidence for a link between two grammatical categories.
COMPLEMENTS = {
    "adv": (
        ("adj", re.compile(r"In an? ([a-z]+) (?:way|manner)\.")),
        ("adj", re.compile(r"In a (?:way|manner) that is (?:not )?([a-z]+)\.")),
        ("noun", re.compile(r"(?:In terms of|By means of|With regard to|In the manner of) (?:an? )?([a-z]+)\.")),
    ),
    "noun": (
        ("adj", re.compile(
            r"(?:The )?(?:[Qq]uality|[Ss]tate|[Cc]ondition|[Ss]tate or quality|[Ss]tate or condition|"
            r"[Cc]ondition or state|[Qq]uality or state|[Pp]roperty) of being ([a-z]+)\."
        )),
        ("noun", re.compile(
            r"(?:Absence of|Lack of|The absence of|The lack of|One who studies|The study of|"
            r"(?:One|Someone|A person) who (?:studies or practi[cs]es|practi[cs]es|speciali[sz]es in)|"
            r"A female|A male|A type of|A kind of|One who is not an?) ([a-z]+)\."
        )),
    ),
    "adj": (
        ("noun", re.compile(
            r"(?:Of or (?:relating|pertaining) to|Pertaining to|Relating to|Without|"
            r"Characteristic of|Resembling(?: or characteristic of)?) (?:(?:an?|the) )?([a-z]+)\."
        )),
        ("adj", re.compile(r"(?:Not|Excessively|Somewhat|Extremely|Very) ([a-z]+)\.")),
    ),
}


def complement(pos, definition):
    for category, pattern in COMPLEMENTS.get(pos, ()):
        if match := pattern.fullmatch(definition):
            return category, match[1]
    return None


def gloss_reading(db, word, pos, sense):
    """A supporting definition for a term in a short gloss. Never a synonym."""
    from . import core
    from .explanations import circular

    if sense.get("inflection"):
        return None
    # Use the definition actually displayed for an already resolved spelling.
    # Never walk another reference while constructing the supporting term.
    gloss = sense.get("reference", sense)["definition"]
    link = complement(pos, gloss)
    if not link:
        return None
    category, target = link
    if target in (word, sense.get("reference", {}).get("word")) or len(target) < 3:
        return None
    if not db.execute("select 1 from entries where key=? limit 1", (target,)).fetchone():
        return None
    entry = core.lookup(db, target, exact=True)
    if entry.get("key") != target:
        return None
    if (pos == "noun" or category == pos) and target.endswith(("ed", "ing")) and any(
        group["pos"] == "verb" for group in entry.get("groups", [])
    ):
        return None
    readings = [s for g in entry.get("groups", []) if g["pos"] == category for s in g["senses"]]
    if len(readings) != 1:
        return None
    other = readings[0]
    gloss = other["definition"]
    if (other.get("inflection") or core.LOW_PRIORITY.intersection(other["tags"])
            or {"offensive", "vulgar", "derogatory", "slur", "alt-of", "misspelling"}.intersection(other["tags"])
            or len(gloss) > 160 or REFERENCE.fullmatch(gloss.rstrip(".") + ".") or SHORT_FORM.fullmatch(gloss)
            or re.match(r"(?:alternative|misspelling|synonym|abbreviation|ellipsis|clipping)\b.*?\bof ", gloss, re.I)
            or re.search(r"\b(?:" + re.escape(word) + "|" + target + r")\b", gloss, re.I)
            or circular(target, gloss) or complement(category, gloss)):
        return None
    return dict(word=target, pos=category, id=other["id"], definition=gloss, source=other["source"])


def display_definition(sense, parent=None):
    """Complete a dependent clause without changing its stable source identity."""
    gloss = sense["definition"]
    if sense.get("inflection") or sense.get("reference") or sense["source"] != "wiktionary":
        return None
    # A trailing introducer originally led to subentries. Preserve the raw gloss.
    text = re.sub(r"\s+, ", ", ", gloss)
    text = re.sub(r", (?:especially|particularly|specifically):?$", ".", text)
    if (parent and len(parent) + len(text) < 460 and not parent.startswith(("Alternative ", "Synonym of "))
            and re.match(r"^(?:especially|particularly|specifically|in particular|followed by|such an?)\b",
                         text, re.I)):
        base = re.sub(r"\s+, ", ", ", parent).rstrip(".,:; ")
        if re.match(r"^(?:especially|particularly|specifically|in particular)\b", text, re.I):
            text = base + ", " + text[0].lower() + text[1:]
        else:
            text = base + ". " + text[0].upper() + text[1:]
    return text if text != gloss else None


def reading_sections(senses):
    """Label consecutive subsenses without changing order or equivalence."""
    if len(senses) < 3:
        return []
    sections = []
    start = 0
    while start < len(senses):
        title = senses[start].get("parentDefinition")
        end = start + 1
        while end < len(senses) and senses[end].get("parentDefinition") == title:
            end += 1
        if (title and end - start >= 3 and len(title) <= 76 and title[0].isalpha()
                and not re.search(r"[\[\]{}<>|…]|https?://|\bsenses? \d|^(?:To do with|Alternative|Synonym of)\b",
                                  title, re.I)
                and sum(s.get("displayDefinition", "").startswith(title.rstrip(".:"))
                        for s in senses[start:end]) < end - start):
            sections.append(dict(start=start, count=end - start, title=title))
        start = end
    return sections
