"""Offline reverse lookup over definitions and optional Wordnet neighbours."""
import re
import sqlite3

SCHEMA = 3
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


def retrieve(db, text, limit, semantic):
    terms = concepts(text)
    if not terms:
        return []
    # FTS grammar is built exclusively from ASCII words, never from raw input.
    person = bool(re.search(r"\b(?:person|somebody|someone|one) who\b", text, re.I))
    field = bool(re.search(r"\bstudy of\b", text, re.I))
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
    queries = list(dict.fromkeys(complete))
    hits = {}
    if len(groups) > 1:
        queries.append(" OR ".join(literal))
    for query in queries:
        partial = query not in complete
        if partial and hits:
            break
        rows = db.execute("""select word, pos, gloss, source from meanings
            where meanings match ? order by rank limit ?""", (query, max(40, limit * 6)))
        for rank, (word, pos, gloss, source) in enumerate(rows):
            role = person and pos == "noun" and re.search(
                r"\b(?:person|somebody|someone|one who|[a-z]+(?:er|or|ist) (?:of|and))\b", gloss, re.I)
            subject = field and pos == "noun" and re.search(
                r"\b(?:study of|science of|branch of)\b", gloss, re.I)
            priority = (not bool(role or subject), query != complete[0], rank)
            if word not in hits or priority < hits[word][0]:
                hits[word] = priority, dict(word=word, pos=pos, definition=gloss, source=source)
        if hits and (not (person or field) or any(not priority[0] for priority, _ in hits.values())):
            break
    return [hit for _, hit in sorted(hits.values(), key=lambda item: item[0])[:limit]]
