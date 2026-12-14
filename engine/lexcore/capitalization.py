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
    if i and model and len(model) == 3:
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
