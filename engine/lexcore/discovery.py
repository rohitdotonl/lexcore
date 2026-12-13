"""Offline reverse lookup over definitions and optional Wordnet neighbours."""
import re
import sqlite3

SCHEMA = 4
STOP = frozenset("""
a an the that those this who which what how where when for to in of on and is are was
be being or with from it by as at into its you your i my if has have having someone
somebody something word means meaning person thing used using very can one their they
about like especially usually such often also other than do does
""".split())


def concepts(text):
    return list(dict.fromkeys(
        t for t in re.findall(r"[a-z]+", text.casefold()) if len(t) > 1 and t not in STOP
    ))[:12]


def open_index(path, signature):
    if not path.is_file():
        return None
    try:
        db = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)
    except sqlite3.Error:
        return None
    try:
        if db.execute("select * from build").fetchone() == (SCHEMA, signature):
            for table in ("phrases", "inflections", "neighbours", "meanings"):
                db.execute("select * from " + table + " limit 0")
            db.execute("pragma query_only=on")
            return db
    except sqlite3.Error:
        pass
    db.close()
    return None


def signature(path):
    stat = path.stat()
    return f"{stat.st_size}:{stat.st_mtime_ns}"


def retrieve(db, text, limit, semantic, model=None):
    terms = concepts(text)
    if not terms:
        return []
    # FTS grammar is built exclusively from ASCII words, never from raw input.
    person = bool(re.search(r"\b(?:person|somebody|someone|one) who\b", text, re.I))
    field = bool(re.search(r"\bstudy of\b", text, re.I))
    negative = re.search(r"\b(?:cannot|unable to|can.t|not able to)\s+([a-z]+)", text, re.I)
    negative_term = negative[1].casefold() if negative else None
    if negative:
        negative = re.compile(r"\b(?:cannot|unable to|can.t|not able to)\s+" +
                              re.escape(negative[1]) + r"\b", re.I)
    phrase = re.sub(r"^(?:a|an|the) ", "", " ".join(re.findall(r"[a-z]+", text.casefold())))
    groups = []
    for term in terms:
        choices = [term]
        if semantic:
            if person and term == terms[0]:
                base = term.removesuffix("s")
                choices.extend([base + "or", base + "er", base + "r"])
            roots = db.execute("select lemma from inflections where form=? limit 2", (term,))
            bases = [term] + [r for r, in roots if r.isalpha()]
            if len(bases) == 1 and len(term) > 5 and term.endswith("ed"):
                bases.extend([term[:-1], term[:-2]])
            for root in bases:
                row = db.execute("select related from neighbours where word=?", (root,)).fetchone()
                if row:
                    choices.extend(row[0].split()[:6])
            choices = list(dict.fromkeys(choices))[:9]
        groups.append("(" + " OR ".join('"' + x + '"' for x in choices) + ")")
    literal = ['"' + t + '"' for t in terms]
    complete = [" AND ".join(literal), " AND ".join(groups)]
    if semantic and negative_term and negative_term == terms[-1]:
        prefix = " OR ".join(f'"{phrase} {negative_term}"' for phrase in
                             ("cannot", "unable to", "not able to", "can t"))
        modifiers = [item for item, term in zip(literal, terms)
                     if term not in {"cannot", "unable", "not", "able", negative_term}]
        complete.insert(0, " AND ".join(["(" + prefix + ")", *modifiers]))
    if len(terms) >= 2 and len(phrase.split()) <= 12:
        complete.insert(0, '"' + phrase + '"')
    queries = list(dict.fromkeys(complete))
    hits = {}
    vector = model.embed(text) if model else None

    def search(query, count):
        return db.execute("""select word, pos, gloss, source from meanings
            where meanings match ? order by rank limit ?""", (query, count))

    def add(word, pos, gloss, source, tier, rank):
        role = person and pos == "noun" and re.search(
            r"\b(?:person|somebody|someone|one who|[a-z]+(?:er|or|ist) (?:who|of|and))\b", gloss, re.I)
        subject = field and pos == "noun" and re.search(
            r"\b(?:study of|science of|branch of)\b", gloss, re.I)
        if subject and re.search(r"[’']s?\s+[a-z]", gloss, re.I):
            subject = False
        intent = bool(negative.search(gloss)) if negative else bool(role or subject)
        score = 1 / (rank + 2)
        if vector and tier >= len(complete):
            from .semantic import DOT
            words = set(concepts(gloss))
            coverage = len(set(terms) & words) / len(terms)
            score = (DOT(vector, model.embed(gloss)) + 0.4 * coverage
                     + 0.2 * (terms[-1] in words) + 0.12 * score)
        verbatim = len(terms) >= 2 and phrase in gloss.casefold()
        priority = (not intent, tier, not verbatim, -score)
        if word not in hits or priority < hits[word][0]:
            hits[word] = priority, dict(word=word, pos=pos, definition=gloss, source=source)

    for tier, query in enumerate(queries):
        for rank, row in enumerate(search(query, 100)):
            add(*row, tier, rank)
        if hits and (not (person or field or negative) or any(not p[0] for p, _ in hits.values())):
            break
    # A description often ends in its most discriminating noun. Preserve it in
    # a second retrieval pass rather than matching just the generic opening.
    if person and semantic and not any(not p[0] for p, _ in hits.values()):
        for rank, row in enumerate(search(literal[-1] + ' AND ("who" OR "person" OR "someone")', 40)):
            add(*row, len(complete), rank)
    if not hits and len(terms) > 1:
        partial = [" OR ".join(literal)]
        if len(terms) > 2:
            partial.append(literal[-1] + " AND (" + " OR ".join(literal[:-1]) + ")")
        for query in partial:
            for rank, row in enumerate(search(query, 80)):
                add(*row, len(complete), rank)
        if model:
            for rank, hit in enumerate(model.nearest(db, text, 32)):
                add(hit["word"], hit["pos"], hit["definition"], hit["source"], len(complete), rank)
    return [hit for _, hit in sorted(hits.values(), key=lambda item: item[0])[:limit]]
