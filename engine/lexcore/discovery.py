"""Offline reverse lookup over definitions and optional Wordnet neighbours."""
import re
import sqlite3
from contextlib import closing

SCHEMA = 5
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


def accepts(signature, stored):
    """Compare a stored binding with one signature or any of several equivalents."""
    return stored == signature if isinstance(signature, str) else stored in signature


def open_index(path, signature):
    if not path.is_file():
        return None
    try:
        db = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)
    except sqlite3.Error:
        return None
    try:
        build = db.execute("select * from build").fetchone()
        if build and len(build) == 2 and build[0] == SCHEMA and accepts(signature, build[1]):
            for table in ("phrases", "inflections", "neighbours", "meanings", "extended"):
                db.execute("select * from " + table + " limit 0")
            db.execute("pragma query_only=on")
            return db
    except sqlite3.Error:
        pass
    db.close()
    return None


# The installer verifies the lexicon against one of these before writing it.
RECEIPTS = ("public.sha256", "release.sha256")


def file_stamp(path):
    stat = path.stat()
    return f"{stat.st_size}:{stat.st_mtime_ns}"


def signatures(path):
    """Bindings for a lexicon, preferred first.

    The verified checksum survives copying and restoring. The file stamp keeps
    older derived files valid and covers builds without an installer receipt.
    """
    stamp = file_stamp(path)
    for name in RECEIPTS:
        try:
            lines = (path.resolve().parent / name).read_text().splitlines()
        except (OSError, ValueError):
            continue
        for line in lines:
            digest, _, target = line.partition("  ")
            if target == path.name and re.fullmatch("[0-9a-f]{64}", digest):
                return f"sha256:{digest}:{path.stat().st_size}", stamp
    return (stamp,)


def index_signatures(path):
    """Bindings for a discovery index, preferring the ID stored when it was built."""
    stamp = file_stamp(path)
    try:
        with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as db:
            row = db.execute("select id from identity").fetchone()
    except sqlite3.Error:
        row = None
    return (row[0], stamp) if row else (stamp,)


# Treat a definition's subject differently from incidental words in its examples.
SUBJECTS = {
    "place": r"place|building|room|facility|park|area|establishment|workplace|location|institution|center|centre",
    "animal": r"animal|organism|creature",
    "instrument": r"instrument|meter|apparatus|device|tool|machine",
    "tool": r"instrument|apparatus|device|tool|machine|implement",
    "book": r"book|volume|collection|dictionary|reference work|account|story",
    "study": r"study of|science of|branch of|science that|field of",
    "word": r"word|term|expression",
    "government": r"government|political system|form of rule|state ruled",
    "collection": r"collection|group|set|selection|series",
    "feeling": r"feeling|emotion|sense|state of mind|longing|yearning",
}


def subject_evidence(category, pattern, word, pos, gloss, field):
    """Distinguish a definition of the requested class from a passing mention."""
    score = 0.
    opening = re.split(r"[.;:]", gloss, maxsplit=1)[0]
    subject = pos == "noun" and pattern.search(opening[:65])
    if category != "study" and re.match(
        r"^(?:a |the )?(?:person|someone|somebody|one who)\b(?! or (?:an? )?(?:" + SUBJECTS[category] + r")\b)",
        opening, re.I,
    ):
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
    profession = bool(semantic and person and not negative)
    # In role descriptions the action distinguishes occupations sharing an
    # object ("writes books" versus "translates books").
    action = re.compile(r"\bwho\s+" + terms[0] + r"\b", re.I) if profession else None
    common = {}
    if category == "word":
        terms = ["word", *terms[:11]]
    groups = []
    lemma_groups = []
    for term in terms:
        choices = [term]
        if semantic:
            if person and term == terms[0]:
                base = term.removesuffix("s")
                stem = base.removesuffix("e")
                choices.extend([base + "or", base + "er", base + "r", stem + "or", stem + "er"])
            roots = db.execute("select lemma from inflections where form=? limit 2", (term,))
            bases = [term] + [r for r, in roots if r.isascii() and r.isalpha()]
            lemma_groups.append("(" + " OR ".join(f'"{base}"' for base in bases) + ")")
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
    expanded_query = complete[-1]
    expanded_tier = queries.index(expanded_query) if semantic and expanded_query in queries else len(queries)
    semantic_tier = len(complete)
    hits = {}
    vector = model.embed(text) if model else None

    def search(query, count):
        return db.execute("""select word, pos, gloss, source from meanings
            where meanings match ? order by rank limit ?""", (query, count))

    def add(word, pos, gloss, source, tier, rank):
        if vector and tier == expanded_tier and expanded_tier > 0:
            tier = semantic_tier
        role = person and pos == "noun" and re.search(
            r"\b(?:person|somebody|someone|one who|[a-z]+(?:er|or|ist) who)\b|^(?:an?|the) [a-z]+(?:er|or|ist) and\b", gloss, re.I)
        subject = field and pos == "noun" and re.search(
            r"\b(?:study of|science of|branch of)\b", gloss, re.I)
        if subject and re.search(r"[’']s?\s+[a-z]", gloss, re.I):
            subject = False
        intent = bool(negative.search(gloss)) if negative else bool(role or subject)
        score = 1 / (rank + 2)
        if vector and tier >= semantic_tier:
            from .semantic import DOT
            words = set(concepts(gloss))
            coverage = len(set(terms) & words) / len(terms)
            score = (DOT(vector, model.embed(gloss))
                     + 0.45 * DOT(vector, model.embed(word))
                     + 0.65 * coverage
                     + 0.45 * (terms[-1] in words) + 0.12 * score)
        verbatim = len(terms) >= 2 and phrase in gloss.casefold()
        if semantic and frequency and (person or category or (tier < len(complete) and len(terms) >= 2)):
            if word not in common:
                common[word] = frequency(word)
            # A familiar headword can beat a rare alias within the same evidence tier.
            score += min(common[word], 400) / (660 if category else 480)
            if tier >= semantic_tier and vector and action and action.search(gloss):
                score += .1
            if tier >= len(complete) and category:
                words = set(concepts(gloss))
                score += sum(min(len(t), 9) / 10 for t in terms[1:] if t in words)
            if word in terms:
                score -= 0.4
        if subject_pattern and not negative:
            intent, bonus = subject_evidence(category, subject_pattern, word, pos, gloss, field)
            score += bonus
        if profession:
            intent = bool(role and not re.search(r"\b(?:person|someone|somebody)['’]s\b", gloss, re.I))
            if re.search(r"\b(?:doctor|worker|professional|specialist|expert|individual) who\b", gloss, re.I):
                intent = pos == "noun"
        # Compare category phrases and their full all-term matches together.
        # A narrow instance can happen to contain the exact clue.
        if profession and tier < len(complete):
            # A stemmed phrase match may refer to a different noun. Compare
            # literal concepts across complete matches before accepting it.
            found = set(concepts(gloss))
            score += sum(t in found for t in terms) / len(terms)
            if terms[-1] in found:
                score += .45
            if intent and re.search(r"\bwho\b", gloss, re.I):
                score += .2
            if tier <= 1:
                tier = 0
        if category in {"place", "study", "feeling", "collection", "government", "tool"} and not negative:
            found = set(concepts(gloss))
            if vector:
                from .semantic import DOT
                score += 1.5 * DOT(vector, model.embed(word))
            for term in terms[1:]:
                if term in found:
                    if term not in common:
                        common[term] = frequency(term) if frequency else 0
                    score += max(.1, min(.8, (600 - common[term]) / 240))
        if category and len(terms) > 2 and tier <= 1:
            tier = 0
        priority = (not intent, tier, not verbatim and not category and not profession, -score)
        if word not in hits or priority < hits[word][0]:
            hits[word] = priority, dict(word=word, pos=pos, definition=gloss, source=source)

    for tier, query in enumerate(queries):
        for rank, row in enumerate(search(query, 100)):
            add(*row, tier, rank)
        if tier == 0 and len(queries) > 1 and ((category and len(hits) < 5) or profession):
            continue
        if hits and (not (person or field or negative or category) or any(not p[0] for p, _ in hits.values())):
            break
    # Only a whole definition can compete directly with common readings.
    # Phrase fragments in obscure entries must not short-circuit retrieval.
    if len(terms) >= 2:
        allow_partial = not hits
        for rank, (word, pos, gloss) in enumerate(db.execute(
                """select word, pos, gloss from extended
                   where extended match ? order by rank limit 32""", (" AND ".join(literal),))):
            normalized = re.sub(r"^(?:a|an|the) ", "", " ".join(re.findall("[a-z]+", gloss.casefold())))
            if normalized == phrase:
                add(word, pos, gloss, "wiktionary", 0, rank)
            elif allow_partial and set(terms).issubset(concepts(gloss)):
                add(word, pos, gloss, "wiktionary", len(complete) - 1, rank + 8)
    if category and len(terms) >= 3 and sum(not p[0] for p, _ in hits.values()) < 4:
        # Keep the subject and the most informative remaining concepts, allowing
        # a missing predicate, e.g. "a place where bread is made".
        for omitted in range(1, min(len(literal), 5)):
            query = " AND ".join(x for i, x in enumerate(literal) if i != omitted)
            for rank, row in enumerate(search(query, 30)):
                add(*row, len(complete), rank)
    if category and len(terms) >= 3 and sum(not p[0] for p, _ in hits.values()) < 4:
        # A place may be defined as a building or institution. Look for the
        # subject class alongside the most informative words from the description.
        classes = [w for w in SUBJECTS[category].split("|") if w.isalpha()]
        anchors = sorted(terms[1:], key=lambda w: frequency(w) or 350)[:2] if frequency else [terms[-1]]
        if classes:
            # Broad single-anchor matches have weak evidence. With vectors,
            # reserve most of the candidate budget for full descriptions.
            breadth = 8 if vector else 35
            class_clause = "(" + " OR ".join('"' + w + '"' for w in classes) + ")"
            for anchor in anchors:
                query = '"' + anchor + '" AND ' + class_clause
                for rank, row in enumerate(search(query, breadth)):
                    add(*row, len(complete), rank)
    # A description often centres on its defining verb or its final noun.
    if person and semantic and sum(not p[0] for p, _ in hits.values()) < 3:
        breadth = 8 if vector else 40
        for anchor in dict.fromkeys((literal[-1], literal[0])):
            for rank, row in enumerate(search(anchor + ' AND ("who" OR "person" OR "someone")', breadth)):
                add(*row, len(complete), rank)
    # Try all concepts with their attested inflections before abandoning
    # conjunction. Do not displace an existing complete match.
    if not hits and lemma_groups and len(terms) > 1:
        query = " AND ".join(lemma_groups)
        if any(" OR " in group for group in lemma_groups):
            for rank, row in enumerate(search(query, 40)):
                add(*row, len(complete), rank)
    if not hits and len(terms) > 1:
        partial = [" OR ".join(literal)]
        if len(terms) > 2:
            partial.append(literal[-1] + " AND (" + " OR ".join(literal[:-1]) + ")")
        for query in partial:
            for rank, row in enumerate(search(query, 80)):
                add(*row, len(complete), rank)
    if model and hits and len(terms) > 1:
        # A generic query has no subject test, so a full page of literal
        # results already suffices. Roles need the right kind of answer.
        strong = any(not p[0] and p[1] < semantic_tier for p, _ in hits.values())
        needs_intent = person or category or negative
        if len(hits) < limit or (needs_intent and not strong):
            for rank, hit in enumerate(model.nearest(db, text, 32)):
                add(hit["word"], hit["pos"], hit["definition"], hit["source"], semantic_tier, rank)
    return [hit for _, hit in sorted(hits.values(), key=lambda item: item[0])[:limit]]
