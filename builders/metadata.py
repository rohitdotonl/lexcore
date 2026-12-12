"""Build the linguistic index from local, versioned source files."""

import csv
import gzip
import hashlib
import sqlite3
import sys
import zipfile
from collections import defaultdict
from contextlib import closing
from io import BytesIO
from pathlib import Path

from lexcore.spelling import deletions, grams, phonetic


def frequency_bins(path):
    """Read only the array and string encodings in the pinned wordfreq file."""
    stream = BytesIO(gzip.decompress(path.read_bytes()))
    header = b"\xdc\x03!\x82\xa6format\xa2cB\xa7version\x01"
    if stream.read(len(header)) != header:
        raise ValueError("Unsupported frequency format")

    def length(start, stop, sizes):
        code = stream.read(1)[0]
        if start <= code < stop:
            return code - start
        return int.from_bytes(stream.read(sizes[code]), "big")

    for _ in range(800):
        count = length(0x90, 0xa0, {0xdc: 2, 0xdd: 4})
        yield [stream.read(length(0xa0, 0xc0, {0xd9: 1, 0xda: 2, 0xdb: 4})).decode()
               for _ in range(count)]
    if stream.read(1):
        raise ValueError("Unexpected frequency data")


def add_hints(base, metadata):
    """Fill unranked single words from usage counts and learner levels, then apply overrides."""
    with closing(sqlite3.connect(base)) as lex, lex:
        lex.executemany("insert or ignore into usage_hints values(?,?)",
                        metadata.execute("select word,pos from counts where instr(word,' ')=0 group by word,pos order by sum(count) desc, pos"))
        lex.executemany("insert or ignore into usage_hints values(?,?)",
                        metadata.execute("select word,pos from levels where instr(word,' ')=0 order by level,pos"))
        lex.executemany("insert or replace into usage_hints values(?,?)",
                        [("affect","verb"), ("effect","noun"), ("charge","verb"), ("fair","adj"),
                         ("bank","noun"), ("run","verb"), ("live","verb"), ("read","verb")])


def build(base, inputs, target, *, populate_hints=False):
    if target.exists():
        raise FileExistsError(target)
    db = sqlite3.connect(target, uri=True)
    db.execute("attach database ? as lex", (base.resolve().as_uri() + "?mode=ro",))
    db.executescript("""
    pragma journal_mode=off;
    pragma synchronous=off;
    pragma cache_size=-64000;
    create table frequency(word text primary key,zipf integer not null) without rowid;
    create table levels(word text,pos text,level text,primary key(word,pos)) without rowid;
    create table ipa(word text,region text,ipa text,primary key(word,region)) without rowid;
    create table counts(word text,pos text,gloss text,count integer);
    create table vocab(id integer primary key,word text unique,score integer,phone text);
    create table grams(gram text,id integer);
    create table edits(short text,id integer);
    create table joined(fold text,word text);
    create table exceptions(form text,lemma text,pos text,primary key(form,lemma,pos)) without rowid;
    create table provenance(name text primary key,checksum text) without rowid;
    """)
    for cb, words in enumerate(frequency_bins(inputs / "large_en.msgpack.gz")):
        db.executemany(
            "insert or ignore into frequency values(?,?)",
            ((w, 900 - cb) for w in words),
        )
    assert db.execute("select zipf from frequency where word='the'").fetchone() == (
        773,
    )
    names = {
        "adjective": "adj",
        "adverb": "adv",
        "conjunction": "conj",
        "determiner": "det",
        "number": "num",
        "preposition": "prep",
        "pronoun": "pron",
        "interjection": "intj",
        "modal auxiliary": "verb",
        "vern": "verb",
    }
    for source in sorted(inputs.glob("*profile*.csv")):
        with source.open(encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                pos = row["pos"]
                if not pos:
                    continue
                for word in row["headword"].split("/"):
                    db.execute(
                        "insert or ignore into levels values(?,?,?)",
                        (word.lower().strip(), names.get(pos, pos), row["CEFR"]),
                    )
    for region in ["US", "UK"]:
        with (inputs / f"en_{region}.txt").open() as f:
            for line in f:
                word, ipa = line.strip().split("\t", 1)
                db.execute(
                    "insert or ignore into ipa values(?,?,?)",
                    (word.casefold(), region, ipa),
                )
    with zipfile.ZipFile(inputs / "wordnet.zip") as wn:
        counts = defaultdict(list)
        for line in wn.open("wordnet/index.sense"):
            index, offset, _, n = line.decode().split()
            word, code = index.split("%", 1)
            if int(n):
                counts[(code[0], offset)].append((word.replace("_", " "), int(n)))
        for p, code in zip(["noun", "verb", "adj", "adv"], ["1", "2", "3", "4"]):
            for line in wn.open("wordnet/" + p + ".exc"):
                form, *lemmas = line.decode().strip().split()
                db.executemany(
                    "insert or ignore into exceptions values(?,?,?)",
                    ((form, lemma, p) for lemma in lemmas),
                )
            for line in wn.open("wordnet/data." + p):
                if not line[:1].isdigit():
                    continue
                raw, gloss = line.decode().split("|", 1)
                offset, _, kind = raw.split(None, 3)[:3]
                for word, n in counts.get(("5" if kind == "s" else code, offset), []):
                    db.execute(
                        "insert into counts values(?,?,?,?)",
                        (word, p, gloss.strip(), n),
                    )
    if populate_hints:
        db.commit()
        add_hints(base, db)
    db.execute("create index by_word on counts(word,pos)")
    db.execute(
        "insert into joined select replace(replace(key,' ',''),'-',''),key from lex.entries where instr(key,' ') or instr(key,'-') group by key order by key"
    )
    db.execute("create index by_fold on joined(fold)")
    db.execute("""insert into vocab(word,score) select key,coalesce(zipf,200) from
         (select word as key from frequency where zipf>=285 union select key from lex.usage_hints union select distinct key from lex.entries where instr(key,' ')>0)
         left join frequency on key=word where length(key)<=60 and exists(select 1 from lex.entries e where e.key=key)
         order by key""")
    for i, word in db.execute("select id,word from vocab"):
        db.execute("update vocab set phone=? where id=?", (phonetic(word), i))
        db.executemany("insert into grams values(?,?)", ((g, i) for g in grams(word)))
        if len(word) <= 21 and " " not in word:
            db.executemany(
                "insert into edits values(?,?)",
                ((w, i) for w in sorted(deletions(word))),
            )
    db.executescript(
        "create index by_phone on vocab(phone);create index by_gram on grams(gram,id);create index by_edit on edits(short,id);"
    )
    for f in sorted(inputs.iterdir()):
        if f.name.endswith((".zip", ".gz", ".csv", ".txt", ".json", ".bz2", ".jsonl")):
            with f.open("rb") as stream:
                digest = hashlib.file_digest(stream, "sha256").hexdigest()
            db.execute(
                "insert into provenance values(?,?)",
                (f.name, digest),
            )
    db.execute("pragma user_version=1")
    db.execute("analyze main")
    db.commit()
    for t in ("frequency", "levels", "ipa", "counts", "vocab", "exceptions"):
        print(t, db.execute("select count(*) from " + t).fetchone()[0])
    print(target.stat().st_size)
    db.close()


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
