import sqlite3,zlib,sys,time
from pathlib import Path
source=Path(sys.argv[1]).resolve()
target=Path(sys.argv[2])
assert not target.exists() and source.is_file()
db=sqlite3.connect(target,uri=True)
db.execute('attach database ? as old', (source.as_uri()+'?mode=ro',))
db.executescript("""
PRAGMA journal_mode=OFF;
PRAGMA synchronous=OFF;
PRAGMA cache_size=-48000;
PRAGMA page_size=8192;
CREATE TABLE entries(key TEXT NOT NULL, word TEXT NOT NULL, entry BLOB NOT NULL);
CREATE TABLE forms (form TEXT, lemma TEXT, PRIMARY KEY(form, lemma)) WITHOUT ROWID;
CREATE TABLE usage_hints (key TEXT PRIMARY KEY, pos TEXT NOT NULL) WITHOUT ROWID;
INSERT INTO forms SELECT * FROM old.forms ORDER BY form,lemma;
INSERT INTO usage_hints SELECT * FROM old.usage_hints ORDER BY key;
""")
db.create_function("pack",1,lambda s:zlib.compress(s.encode(),3) if isinstance(s,str) else s)
db.execute("INSERT INTO entries SELECT key,word,pack(entry) FROM old.entries ORDER BY rowid")
db.execute("CREATE INDEX entry_key ON entries(key)")
db.commit()
print(db.execute('select count(*) from entries').fetchone(),target.stat().st_size)
