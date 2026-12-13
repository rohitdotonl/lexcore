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


# Treat a definition's subject differently from incidental words in its examples.
SUBJECTS = {
    "place": r"place|building|room|facility|park|area|establishment|workplace|location",
    "animal": r"animal|organism|creature",
    "instrument": r"instrument|meter|apparatus|device|tool|machine",
    "tool": r"instrument|apparatus|device|tool|machine|implement",
    "book": r"book|volume|collection|dictionary|reference work",
    "study": r"study of|science of|branch of|science that|field of",
    "word": r"word|term|expression",
    "government": r"government|political system|form of rule",
    "feeling": r"feeling|emotion|sense|state of mind",
}


def subject_evidence(category, pattern, word, pos, gloss, field):
    """Distinguish a definition of the requested class from a passing mention."""
    score = 0.
    opening = re.split(r"[.;:]", gloss, maxsplit=1)[0]
    subject = pos == "noun" and pattern.search(opening[:65])
    if category != "study" and re.match(r"^(?:a |the )?(?:person|someone|somebody|one who)\b", opening, re.I):
        subject = False
    if subject and subject.start() < 25:
        score += .35
    if category == "animal" and subject and re.search(r"\b(?:only|chiefly|exclusively|mainly)\b", opening, re.I):
        score += .55
    if category == "instrument" and word.endswith(("meter", "metre")):
        score += .2
    if category == "instrument" and re.match(r"^(?:a |an )?(?:meter|device|instrument)\b", opening, re.I):
        score += .35
    if field and (word.endswith("ist") or re.search(r"\b(person|someone|somebody|one who|scientist who)\b", gloss, re.I)):
        subject = False
    return bool(subject), score


def retrieve(db, text, limit, semantic, model=None, frequency=None):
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
    category = terms[0] if semantic and len(terms) >= 2 and terms[0] in SUBJECTS and not person else ""
    if semantic and re.match(r"^(?:a |the )?word\b", text.casefold()):
        category = "word"
    subject_pattern = re.compile(r"\b(?:" + SUBJECTS[category] + r")\b", re.I) if category else None
    common = {}
    if category == "word":
        terms = ["word", *terms[:11]]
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
    if category and len(terms) > 2:
        complete.insert(1, " AND ".join(literal[1:]))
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
        if semantic and frequency and (person or category or (tier < len(complete) and len(terms) >= 2)):
            if word not in common:
                common[word] = frequency(word)
            # A familiar headword can beat a rare alias within the same evidence tier.
            score += min(common[word], 400) / (660 if category else 480)
            if tier >= len(complete) and category:
                words = set(concepts(gloss))
                score += sum(min(len(t), 9) / 10 for t in terms[1:] if t in words)
            if word in terms:
                score -= 0.4
        if subject_pattern and not negative:
            intent, bonus = subject_evidence(category, subject_pattern, word, pos, gloss, field)
            score += bonus
        if semantic and person and not negative:
            intent = bool(role and not re.search(r"\b(?:person|someone|somebody)['’]s\b", gloss, re.I))
            if re.search(r"\b(?:doctor|worker|professional|specialist|expert|individual) who\b", gloss, re.I):
                intent = pos == "noun"
        # Compare category phrases and their full all-term matches together.
        # A narrow instance can happen to contain the exact clue.
        if category and len(terms) > 2 and tier <= 1:
            tier = 0
        priority = (not intent, tier, not verbatim and not category, -score)
        if word not in hits or priority < hits[word][0]:
            hits[word] = priority, dict(word=word, pos=pos, definition=gloss, source=source)

    for tier, query in enumerate(queries):
        for rank, row in enumerate(search(query, 100)):
            add(*row, tier, rank)
        if category and tier == 0 and len(hits) < 5 and len(queries) > 1:
            continue
        if hits and (not (person or field or negative or category) or any(not p[0] for p, _ in hits.values())):
            break
    if category and len(terms) >= 3 and not any(not p[0] for p, _ in hits.values()):
        # Keep the subject and the most informative remaining concepts, allowing
        # a missing predicate, e.g. "a place where bread is made".
        for omitted in range(1, min(len(literal), 5)):
            query = " AND ".join(x for i, x in enumerate(literal) if i != omitted)
            for rank, row in enumerate(search(query, 30)):
                add(*row, len(complete), rank)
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
        if model and hits:
            for rank, hit in enumerate(model.nearest(db, text, 32)):
                add(hit["word"], hit["pos"], hit["definition"], hit["source"], len(complete), rank)
    return [hit for _, hit in sorted(hits.values(), key=lambda item: item[0])[:limit]]
