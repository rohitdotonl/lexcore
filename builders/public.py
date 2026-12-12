"""Generate both SQLite indexes from a single checksum-pinned OEWN release."""

import gzip
import hashlib
import json
import shutil
import sqlite3
import sys
import urllib.request
import xml.etree.ElementTree as ET
import zlib
from collections import defaultdict
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
from lexcore import LexCore, normalized
from lexcore.spelling import deletions, grams, phonetic

URL = "https://en-word.net/downloads/english-wordnet-2026.xml.gz"
SHA = "4be64823834af267cb311995bcd46fca7a64f1c7d5b5f21c3fd747f78b861c5c"
POS = {"n": "noun", "a": "adj", "s": "adj", "v": "verb", "r": "adv"}


def records(path):
    with gzip.open(path) as stream:
        for event, node in ET.iterparse(stream, events=("start", "end")):
            if event == "start" and node.tag == "Lexicon":
                root = node
            if event == "end" and node.tag in ("LexicalEntry", "Synset"):
                yield node
                root.clear()


def sentence(value):
    text = " ".join(value.split())
    return text[:1].upper() + text[1:] + ("" if text.endswith((".", "!", "?")) else ".")


def populate(db, source):
    db.executescript("""
        CREATE TABLE entries(key TEXT, word TEXT, entry BLOB);
        CREATE TABLE forms(form TEXT, lemma TEXT, PRIMARY KEY(form,lemma)) WITHOUT ROWID;
        CREATE TABLE usage_hints(key TEXT PRIMARY KEY, pos TEXT) WITHOUT ROWID;
        CREATE TABLE supplements(key TEXT PRIMARY KEY, data BLOB) WITHOUT ROWID;
        CREATE TABLE combinations(key TEXT PRIMARY KEY, words TEXT) WITHOUT ROWID;
        CREATE TABLE reading_list(word TEXT PRIMARY KEY) WITHOUT ROWID;
        PRAGMA user_version=2;
    """)
    # Keep only synset text and membership in memory. Stream entries on the second pass.
    meanings, members = {}, defaultdict(list)
    for item in records(source):
        if item.tag == "Synset":
            gloss = item.findtext("Definition")
            if gloss:
                meanings[item.get("id")] = (sentence(gloss), [
                    sentence(x.text) for x in item.findall("Example") if x.text
                ])
        else:
            word = item.find("Lemma").get("writtenForm")
            for sense in item.findall("Sense"):
                members[sense.get("synset")].append(word)

    for item in records(source):
        if item.tag != "LexicalEntry":
            continue
        lemma = item.find("Lemma")
        word = lemma.get("writtenForm")
        key, pos = normalized(word), POS.get(lemma.get("partOfSpeech"))
        if not key or not pos:
            continue
        sounds = {}
        for sound in lemma.findall("Pronunciation"):
            region = {"GB": "UK", "US": "US", None: ""}.get(sound.get("variety"))
            if region is not None and sound.text:
                sounds.setdefault(region, "/" + sound.text.strip("/") + "/")
        senses, seen = [], set()
        for sense in item.findall("Sense"):
            ref = sense.get("synset")
            if ref not in meanings:
                continue
            definition, examples = meanings[ref]
            if definition in seen:
                continue
            seen.add(definition)
            synonyms = [w for w in members[ref] if normalized(w) != key]
            senses.append(dict(definition=definition, examples=examples, tags=[],
                               inflection=False, synonyms=synonyms, antonyms=[]))
        if not senses:
            continue
        entry = dict(pos=pos, senses=senses, sounds=sounds, recordings={}, provider="oewn",
                     commonLemmas=[], etymology="", lemmaOnly=False)
        payload = zlib.compress(json.dumps(entry, separators=(",", ":")).encode(), 3)
        db.execute("INSERT INTO entries VALUES(?,?,?)", (key, word, payload))
        db.execute("INSERT OR IGNORE INTO usage_hints VALUES(?,?)", (key, pos))
        if word == key and key.isalpha() and 5 <= len(key) <= 13 and senses[0]["examples"]:
            db.execute("INSERT OR IGNORE INTO reading_list VALUES(?)", (key,))
        for form in item.findall("Form"):
            term = normalized(form.get("writtenForm"))
            if term and term != key:
                db.execute("INSERT OR IGNORE INTO forms VALUES(?,?)", (term, key))
    db.execute("CREATE INDEX entry_key ON entries(key)")


def metadata(db):
    db.executescript("""
        CREATE TABLE meta.frequency(word TEXT PRIMARY KEY, zipf INTEGER);
        CREATE TABLE meta.levels(word TEXT, pos TEXT, level TEXT);
        CREATE TABLE meta.ipa(word TEXT, region TEXT, ipa TEXT);
        CREATE TABLE meta.counts(word TEXT, pos TEXT, gloss TEXT, count INTEGER);
        CREATE TABLE meta.exceptions(form TEXT, lemma TEXT, pos TEXT);
        CREATE TABLE meta.vocab(id INTEGER PRIMARY KEY,word TEXT UNIQUE,score INTEGER,phone TEXT);
        CREATE TABLE meta.grams(gram TEXT,id INTEGER);
        CREATE TABLE meta.edits(short TEXT,id INTEGER);
        CREATE TABLE meta.joined(fold TEXT,word TEXT);
        CREATE TABLE meta.provenance(name TEXT PRIMARY KEY,checksum TEXT);
        INSERT INTO meta.joined SELECT replace(replace(key,' ',''),'-',''),key
            FROM usage_hints WHERE instr(key,' ') OR instr(key,'-') ORDER BY key;
        CREATE INDEX meta.by_fold ON joined(fold);
        PRAGMA meta.user_version=1;
    """)
    db.execute("INSERT INTO meta.provenance VALUES(?,?)", (URL, SHA))
    sql = "SELECT key FROM usage_hints WHERE length(key)<=60 ORDER BY key"
    for i, (word,) in enumerate(db.execute(sql), 1):
        db.execute("INSERT INTO meta.vocab VALUES(?,?,?,?)", (i, word, 0, phonetic(word)))
        db.executemany("INSERT INTO meta.grams VALUES(?,?)", ((g, i) for g in grams(word)))
        if len(word) <= 21 and " " not in word:
            db.executemany("INSERT INTO meta.edits VALUES(?,?)",
                           ((w, i) for w in sorted(deletions(word))))
    db.executescript("""
        CREATE INDEX meta.by_phone ON vocab(phone);
        CREATE INDEX meta.by_gram ON grams(gram,id);
        CREATE INDEX meta.by_edit ON edits(short,id);
    """)


def copy_notices(directory):
    shutil.copyfile(ROOT / "PUBLIC-DATA.txt", directory / "PUBLIC-DATA.txt")
    for notice in ("CC-BY-4.0.txt", "oewn-2026.txt"):
        shutil.copyfile(ROOT / "docs/sources" / notice, directory / notice)


def build(directory, archive=None):
    directory = Path(directory)
    if any((directory / name).exists() for name in ("lexicon.sqlite3", "metadata.sqlite3")):
        raise FileExistsError("Build into an empty directory")
    directory.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=directory) as temp:
        stage = Path(temp)
        if archive is None:
            archive = stage / "wn.gz"
            with urllib.request.urlopen(URL, timeout=60) as response:
                archive.write_bytes(response.read(32 * 1024**2))
        with Path(archive).open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != SHA:
                raise ValueError("Unexpected Open English Wordnet archive")
        with closing(sqlite3.connect(stage / "lexicon.sqlite3")) as db:
            db.execute("ATTACH ? AS meta", (str(stage / "metadata.sqlite3"),))
            for schema in ("main", "meta"):
                db.execute(f"PRAGMA {schema}.journal_mode=OFF")
                db.execute(f"PRAGMA {schema}.synchronous=OFF")
            populate(db, archive)
            metadata(db)
            db.commit()
        with LexCore(stage) as engine:
            for schema in ("main", "meta"):
                if engine.db.execute(f"PRAGMA {schema}.integrity_check").fetchall() != [("ok",)]:
                    raise ValueError("Index integrity check failed")
            if not engine.lookup("dictionary").get("groups") or not engine.study_words():
                raise ValueError("Empty dictionary")
            print(engine.db.execute("SELECT count(*) FROM usage_hints").fetchone()[0], "headwords")
        copy_notices(directory)
        for name in ("lexicon.sqlite3", "metadata.sqlite3"):
            (stage / name).rename(directory / name)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--archive", type=Path)
    args = parser.parse_args()
    build(args.output, args.archive)
