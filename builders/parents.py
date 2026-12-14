"""Index broader Wiktionary definitions without changing existing sense identifiers."""
from contextlib import closing
import gzip
import json
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory

from lexcore import normalized
from lexcore.ranking import identifier


def readings(records):
    parents = {}
    for record in records:
        if record.get("lang_code") != "en":
            continue
        word = normalized(record.get("word"))
        if not word:
            continue
        for sense in record.get("senses", ()):
            glosses = sense.get("glosses", ())
            if len(glosses) < 2 or sense.get("form_of"):
                continue
            broader, leaf = (" ".join(text.split()) for text in glosses[-2:])
            if not 5 <= len(broader) <= 320 or not 2 <= len(leaf) <= 480:
                continue
            key = leaf.casefold().rstrip(".")
            if not key or key == broader.casefold().rstrip("."):
                continue
            sid = identifier(word, record["pos"], key)
            # A merged child can have more than one parent. Never choose by file order.
            if parents.setdefault((word, sid), broader) != broader:
                parents[word, sid] = None
    return [(word, sid, parent) for (word, sid), parent in parents.items() if parent]


def build(source, target):
    if target.exists():
        raise FileExistsError(target)
    with gzip.open(source, "rb") as lines:
        rows = readings(json.loads(line) for line in lines)
    if not rows:
        raise ValueError("No nested definitions")
    with closing(sqlite3.connect(target)) as db:
        db.execute("create table parents(word text,id text,gloss text,primary key(word,id)) without rowid")
        db.executemany("insert into parents values (?,?,?)", sorted(rows))
        db.commit()
        if db.execute("pragma integrity_check").fetchall() != [("ok",)]:
            raise ValueError("Invalid parent index")
    if target.stat().st_size > 16_000_000:
        raise ValueError("Parent definitions exceed size budget")


def upgrade(directory, inputs=None):
    from .full import fetch, sources_with_checksums

    name, url, digest = next(row for row in sources_with_checksums() if row[0] == "english.gz")
    with TemporaryDirectory(dir=directory) as folder:
        stage = Path(folder)
        if fetch(stage, name, url, inputs) != digest:
            raise ValueError("Unexpected English Wiktionary archive")
        build(stage / name, stage / "parents.sqlite3")
        (stage / "parents.sqlite3").replace(directory / "parents.sqlite3")
