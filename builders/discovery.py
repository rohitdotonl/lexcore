"""Build a replaceable search index without modifying the verified dictionary."""
import json
import os
from pathlib import Path
import re
import sqlite3
from tempfile import TemporaryDirectory
from uuid import uuid4
import zlib

from lexcore import LexCore, codec, core, data_path, discovery


def rows(engine, *, extended=False):
    if engine.data_profile == "oewn":
        if extended:
            return
        for word, raw in engine.db.execute("select key,entry from entries order by rowid"):
            entry = json.loads(codec.unpack(raw))
            for sense in entry["senses"]:
                yield word, entry["pos"], sense["definition"], "oewn", sense["synonyms"]
    else:
        supplements = () if extended else engine.db.execute("select key,data from supplements order by key")
        for word, raw in supplements:
            for src, pos, gloss, _, synonyms, _ in json.loads(zlib.decompress(raw))[0]:
                yield word, pos, gloss, src, synonyms
        # Add primary dictionary definitions for common and Wordnet-backed words.
        # Keep source meanings distinct and never index inflection redirects as clues.
        membership = "not in" if extended else "in"
        stream = engine.db.execute(f"""select key,entry from entries where key=word
            and instr(key, ' ')=0 and key {membership} (
                select key from supplements union select word from frequency where zipf>=200
            ) order by rowid""")
        for word, raw in stream:
            entry = json.loads(codec.unpack(raw))
            if entry["pos"] not in {"adj", "adv", "noun", "verb"}:
                continue
            for sense in entry["senses"]:
                gloss = sense["definition"]
                if (sense.get("inflection") or not 8 <= len(gloss) <= 220
                        or core.LOW_PRIORITY.intersection(sense["tags"])
                        or gloss.startswith(("Alternative ", "Synonym of ", "Misspelling of "))):
                    continue
                if extended and (not word.isalpha() or "alt-of" in sense["tags"]
                                 or "spelling of " in gloss.casefold()):
                    continue
                yield word, entry["pos"], gloss, "wiktionary", sense["synonyms"]


def add_language_links(db, engine):
    """Index existing expressions in both directions and attest inflected forms."""
    db.executescript("""
        create table phrases(word text, phrase text, kind text, weight integer,
                             primary key(word, phrase)) without rowid;
        create table inflections(lemma text, form text, primary key(lemma, form)) without rowid;
    """)
    db.executemany("insert or ignore into inflections values(?,?)", engine.db.execute(
        "select lemma,form from forms union all select lemma,form from exceptions"))
    supported = {key for key, in engine.db.execute("select key from supplements where instr(key, ' ')")}
    rows = engine.db.execute(
        "select key,entry from entries where instr(key,' ') and key=word order by rowid")
    for phrase, raw in rows:
        parts = phrase.split()
        if len(parts) > 6:
            continue
        entry = json.loads(codec.unpack(raw))
        kind = entry["pos"]
        curated = kind in ("phrasal", "idiom", "collocation")
        senses = [s for s in entry["senses"] if not s.get("inflection")
                  and not set(s["tags"]).intersection({"archaic", "rare", "obsolete", "dated", "slang", "vulgar", "offensive", "derogatory", "nonstandard"})]
        if not senses:
            continue
        uses = sum(phrase in x.casefold() for s in senses for x in s["examples"])
        if not (curated or phrase in supported or kind == "verb" or entry.get("provider") == "oewn"):
            continue
        weight = 10 * curated + 4 * (phrase in supported) + min(4, uses) + 2 * (kind == "verb")
        links = [(term, phrase, kind, weight) for term in set(parts)
                 if len(term) >= 3 and term not in discovery.STOP]
        db.executemany("""insert into phrases values(?,?,?,?) on conflict(word,phrase)
            do update set kind=excluded.kind, weight=excluded.weight where excluded.weight>weight""", links)


def build(directory, output=None):
    directory = Path(directory)
    output = Path(output or directory)
    base = directory / "lexicon.sqlite3"
    signatures = discovery.signatures(base)
    target = output / "discovery.sqlite3"
    current = discovery.open_index(target.resolve(), signatures)
    if current:
        current.close()
        return
    with TemporaryDirectory(dir=output) as tmp, LexCore(directory) as engine:
        candidate = Path(tmp) / target.name
        db = sqlite3.connect(candidate)
        try:
            db.executescript("""
                create virtual table extended using fts5(word unindexed, pos unindexed,
                    gloss, tokenize='porter unicode61');
                create table build(version integer, signature text);
                create table identity(id text);
                create table neighbours(word text primary key, related text) without rowid;
                create virtual table meanings using fts5(word unindexed, pos unindexed,
                    gloss, source unindexed, tokenize='porter unicode61');
            """)
            add_language_links(db, engine)
            db.execute("insert into build values(?,?)", (discovery.SCHEMA, signatures[0]))
            db.execute("insert into identity values(?)", (uuid4().hex,))
            db.execute("create index by_form on inflections(form,lemma)")
            for word, pos, gloss, src, synonyms in rows(engine):
                db.execute("insert into meanings values(?,?,?,?)", (word, pos, gloss, src))
                if src in ("wn", "oewn") and word.isalpha():
                    related = [t.lower() for t in synonyms if re.fullmatch("[A-Za-z]+", t)]
                    if related:
                        db.execute("""insert into neighbours values(?,?) on conflict(word)
                            do update set related=related || ' ' || excluded.related
                            where length(related)<64""", (word, " ".join(related[:2])))
            db.execute("insert into meanings(meanings) values('optimize')")
            db.executemany("insert into extended values(?,?,?)",
                           ((w, p, g) for w, p, g, _, _ in rows(engine, extended=True)))
            db.execute("insert into extended(extended) values('optimize')")
            db.commit()
            if db.execute("pragma quick_check").fetchone() != ("ok",):
                raise ValueError("Invalid discovery index")
        finally:
            db.close()
        size = sum(p.stat().st_size for p in (base, directory / "metadata.sqlite3", candidate))
        if size > 1_900_000_000 or signatures != discovery.signatures(base):
            raise ValueError("Index budget exceeded or data changed during build")
        os.replace(candidate, target)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    build(data_path(), args.output)
