"""Recover exact proper-name entries hidden by the lower-case index key."""
import re

WORDS = re.compile(r"\b[A-Za-z]+\b")
MONTH = re.compile(r"\bmonth of the (?:Gregorian|year|Roman)", re.I)
ENTITY = re.compile(
    r"\b(?:country|continent|capital city|river|island|planet|operating system|programming language)\b",
    re.I,
)


def candidate(word, spelling, context, requested, model):
    if not word.isascii() or not word.isalpha() or len(word) < 2 or requested not in (None, "name"):
        return None
    title = spelling if spelling and spelling.lower() == word else word
    if requested == "name":
        return (title if title != word else word.title(), True)
    if not context:
        return (title, True) if title != word else None
    terms = WORDS.findall(context)
    hits = [i for i, term in enumerate(terms) if term.lower() == word]
    if len(hits) != 1 or not 3 <= len(terms) <= 100:
        return None
    i = hits[0]
    form = terms[i]
    if form == word or not any(t.islower() for t in terms):
        return None
    if i and model and len(model) >= 3:
        match = list(WORDS.finditer(context))[i]
        before = context[:match.start()].rstrip()
        if before.endswith((".", "?", "!", "/", ":")):
            return form, False
        # A common noun can be part of a title or a historical quotation.
        if re.search(r"\b(?:a|an)(?:\s+[a-z]+)?$", before, re.I) or (
            terms[i - 1].lower() == "the" and terms[i + 1:i + 2] == ["of"]
        ):
            return form, False
        score = sum(model[2].get(k, 0) for k in features(terms, i, model[0]))
        return form, score
    return form, False


def find(db, word, spelling, context, requested, model):
    from .core import decoded_entries

    choice = candidate(word, spelling, context, requested, model)
    if not choice:
        return [], False
    form, signal = choice
    rows = db.execute("select word,entry from entries where key=? and word=? order by rowid", (word, form))
    entries = [r for r in decoded_entries(rows) if r["pos"] == "name" and not r.get("lemmaOnly")]
    if not entries:
        return [], False
    glosses = [s["definition"] for e in entries for s in e["senses"]]
    prefer = True
    if requested != "name":
        if context and any(MONTH.search(g) for g in glosses):
            prefer = bool(re.search(r"\b(?:in|on|during|since|by|until|last|next|this|early|late|mid)\s+"
                                    + word + r"\b|\b" + word + r"\s+(?:\d|is\b.*\bmonth\b)", context, re.I))
        elif context:
            # Many ordinary words also occur as names of people and small towns.
            # A personal name needs independent evidence from the training corpus.
            personal = re.search(r"\b(?:surname|given name)\b", glosses[0], re.I)
            threshold = 1.5 if ENTITY.search(glosses[0]) else 2.5
            prefer = signal > threshold and (not personal or model[0].get(word) == "PROPN")
        else:
            # A surname or a small settlement alone shouldn't displace a common word.
            prefer = form.isupper() or bool(MONTH.search(glosses[0]) or ENTITY.search(glosses[0]))
    return entries, prefer


def features(terms, index, hints):
    """Case and grammar around one token, shared by training and inference."""
    form = terms[index]
    a, b = (["", ""] + terms)[index:index + 2]
    c, d = (terms + ["", ""])[index + 1:index + 3]

    def tag(term):
        return hints.get(term.lower(), "?" if term else "#")

    def case(term):
        return "u" if term.isupper() else "c" if term.istitle() else "l" if term else "#"

    h = tag(form)
    return (
        "bias", "word:" + form, "h" + h, "cs" + case(form), "s" + str(index == 0),
        "b" + b.lower(), "c" + c.lower(), "A" + tag(a), "B" + tag(b), "C" + tag(c), "D" + tag(d),
        "H" + h + case(form), "K" + h + str(index == 0), "bb" + tag(b) + h, "cc" + tag(c) + h,
        "w" + case(b) + case(c), "x" + case(a) + case(b) + case(c) + case(d),
        "ll" + case(b) + tag(b), "rr" + case(c) + tag(c), "v" + h + case(b) + case(c),
        "sfx" + form[-2:], "sf" + form[-3:],
    )


LANGUAGE = re.compile(
    r"^(?:(?:The|An?) (?:[\w()-]+ ){0,5}language\b|[\w -]+, an? official language\b|Modern Standard [\w -]+, [^.;]{0,90}\blanguage\b)", re.I,
)
ORIGIN = re.compile(r"^(?:Of,?|In or relating to|From|Native to|Relating to|Related to|Pertaining to) [^.;]{0,75}\b[A-Z][a-z]{2,}\b")
SPEECH = re.compile(
    r"\b(?:speak(?:s|ing)?|spoke|spoken|learn(?:s|ing|ed|t)?|study|studying|studied|"
    r"teach(?:es|ing)?|taught|understand|understood|fluent in|translated? into) (?:some |a little )?$", re.I,
)


def current_language(sense):
    from .core import LOW_PRIORITY

    gloss = sense["definition"]
    if LOW_PRIORITY.intersection(sense["tags"]) or set(sense["tags"]) & {
        "dated", "offensive", "derogatory", "historical", "with-definite-article"
    }:
        return False
    return LANGUAGE.match(gloss) and not re.search(
        r"\b(?:programming|scripting|computer|markup|extinct|jargon|formerly|dead|attested only)\b",
        gloss, re.I) and not re.search(r"\bancient\b", gloss.split(",")[0], re.I)


def language_rows(db, word, spelling, context, requested):
    """Choose a title-case language or demonym backed by source definitions."""
    from .core import decoded_entries

    if not word.isascii() or not word.isalpha() or len(word) < 3:
        return None
    title = word.title()
    speech = False
    if context:
        if title not in context:
            return None
        matches = list(re.finditer(r"\b" + word + r"\b", context, re.I))
        if len(matches) != 1 or matches[0][0] != title:
            return None
        hit = matches[0]
        before = context[:hit.start()].strip()
        speech = bool(SPEECH.search(before + " "))
        if not before and requested != "adj" and re.match(
                r"\s+(?:the|a|an|your|my|his|her|our|their|it|them|this|these)\b", context[hit.end():], re.I):
            return None
    elif spelling != title:
        return None
    rows = db.execute("select word,entry from entries where key=? and word=? order by rowid",
                      (word, title)).fetchall()
    entries = decoded_entries(rows)
    if requested and not any(e["pos"] == requested for e in entries):
        return None
    adjective = any(e["pos"] == "adj" and ORIGIN.match(e["senses"][0]["definition"]) for e in entries)
    language = next((s["definition"] for e in entries if e["pos"] in ("noun", "name")
                     for s in e["senses"] if current_language(s)), "")
    demonym = any(e["pos"] == "noun" and re.match(
        r"^(?:An? |The )?(?:native|inhabitant|citizen|person|resident|people) (?:of|from) (?:the (?:country of )?)?[A-Z]",
        e["senses"][0]["definition"]) for e in entries)
    # A dated sense can identify a distinct spelling without becoming the first reading.
    older = any(e["pos"] == "name" and LANGUAGE.match(e["senses"][0]["definition"])
                and not re.search(r"\b(?:extinct|attested only)\b", e["senses"][0]["definition"], re.I)
                for e in entries)
    if not (adjective and (language or demonym or older) or language and (speech or "official language" in language)):
        return None
    if not language and not db.execute(
            "select 1 from entries where key=? and word=?", (word, word)).fetchone():
        return None
    if context and not before and not requested and any(
            e["pos"] == "verb" for e in decoded_entries(db.execute(
                "select word,entry from entries where key=? and word=?", (word, word)))
    ) and not re.match(r"\s+(?:[a-z]+\s+)?(?:is|are|was|were|has|have)\b", context[hit.end():]):
        return None
    return rows, language, speech


def prefer_language(db, ordered, definition, context, speech, word, model):
    title = word.title()
    if context and re.search(r"\b[Tt]he " + title + r"\s+(?:are|have|were|do|did|will|can)\b", context):
        ordered.sort(key=lambda row: row[0] != "noun")
        return
    if context:
        following = re.search(r"\b" + title + r"\s+([a-z]+)\b", context)
        if following and following[1] not in {"today", "yesterday", "tomorrow"}:
            next_word = following[1]
            hint = db.execute("select pos from usage_hints where key=?", (next_word,)).fetchone()
            if (hint and hint[0] == "noun") or (not hint and model and model[0].get(next_word) == "NOUN"):
                ordered.sort(key=lambda row: row[0] != "adj")
                return
        if not speech and not re.search(r"\b(?:in|into|from) " + title + r"\b|^" + title + r" is ", context):
            return
    if not definition:
        ordered.sort(key=lambda row: row[0] != "adj")
        return
    for i, (_, pairs) in enumerate(ordered):
        for j, (sense, _) in enumerate(pairs):
            if sense["definition"] == definition:
                pairs.insert(0, pairs.pop(j))
                ordered.insert(0, ordered.pop(i))
                return
