"""Store each spelling pair once. Only transform private staging copies."""
from contextlib import closing
from pathlib import Path
import shutil
import sqlite3


TABLES = {
    "grams": ("gram", "id", "integer"),
    "edits": ("short", "id", "integer"),
    "joined": ("fold", "word", "text"),
}


def packed(db):
    return {name for schema, name, kind, _, wr, _ in db.execute("pragma main.table_list")
            if schema == "main" and kind == "table" and wr} >= TABLES.keys()


def prepare(source: Path, candidate: Path):
    """Upgrade a verified metadata file without modifying an installed database."""
    with closing(sqlite3.connect(source.resolve().as_uri() + "?mode=ro", uri=True)) as old:
        if packed(old):
            return False
    with source.open("rb") as src, candidate.open("xb") as out:
        shutil.copyfileobj(src, out)
    with closing(sqlite3.connect(candidate)) as db:
        db.executescript("pragma journal_mode=off; pragma synchronous=off;")
        for name, (first, second, kind) in TABLES.items():
            columns = f"{first},{second}"
            db.execute(f"create table replacement({first} text,{second} {kind},"
                       f"primary key({columns})) without rowid")
            db.execute(f"insert into replacement select {columns} from {name} order by {columns}")
            db.execute(f"drop table {name}")
            db.execute(f"alter table replacement rename to {name}")
        db.commit()
        db.execute("vacuum")
        db.execute("analyze")
        db.commit()
        if not packed(db) or db.execute("pragma integrity_check").fetchall() != [("ok",)]:
            raise ValueError("Invalid packed spelling index")
    return True
