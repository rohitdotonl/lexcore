"""Version 3 remains independently decodable, read-only and backward compatible."""
from contextlib import closing
import hashlib
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest
import zlib

from builders import entry_packing
from lexcore import LexCore, codec, core, discovery


class EntryPacking(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.source = Path(temp.name) / "original"
        self.output = self.source.with_name("compressed")
        self.source.mkdir()
        self.base = self.source / "lexicon.sqlite3"
        with closing(sqlite3.connect(self.base)) as db:
            db.executescript("""
                pragma user_version=2;
                create table entries(key text,word text,entry blob);
                create index entry_key on entries(key);
                create table forms(form text,lemma text);
                create table usage_hints(key text,pos text);
                create table supplements(key text,data blob);
                create table combinations(key text,words text);
                insert into forms values('cafés','café');
                insert into usage_hints values('café','noun');
                insert into combinations values('café','["café au lait"]');
            """)
            for rowid, word in ((5, "café"), (11, "Café")):
                data = {"pos": "noun", "senses": [{"definition": word + " ☕"}]}
                db.execute("insert into entries(rowid,key,word,entry) values(?,?,?,?)",
                           (rowid, "café", word, zlib.compress(json.dumps(data, ensure_ascii=False).encode())))
            db.execute("insert into supplements values(?,?)", ("café", zlib.compress(b'[[],[],null]')))
            db.commit()
        meta = self.source / "metadata.sqlite3"
        with closing(sqlite3.connect(meta)) as db:
            db.execute("pragma user_version=1")
        (self.source / "public.sha256").write_text("".join(
            f"{hashlib.sha256(file.read_bytes()).hexdigest()}  {file.name}\n" for file in (self.base, meta)))

    def test_copy_and_read_both(self):
        signature = discovery.file_stamp(self.base)
        (self.source / "grammar.json").write_text(json.dumps([2, signature, {}]))
        index = self.source / "discovery.sqlite3"
        with closing(sqlite3.connect(index)) as db:
            db.execute("create table build(version integer,signature text)")
            db.execute("insert into build values(?,?)", (discovery.SCHEMA, signature))
            db.commit()
        (self.source / "semantic").mkdir()
        (self.source / "semantic/signature").write_text(discovery.file_stamp(index))
        before = self.base.read_bytes()
        entry_packing.stage(self.source, self.output)
        self.assertEqual(before, self.base.read_bytes())
        with LexCore(self.source) as old, LexCore(self.output) as new:
            self.assertEqual(new.db.execute("pragma user_version").fetchone(), (3,))
            self.assertEqual(new.db.execute("select rowid from entries order by rowid").fetchall(), [(5,), (11,)])
            self.assertEqual(core.supplement(new.db, "café"), core.supplement(old.db, "café"))
            query = "select word,entry from entries order by rowid"
            self.assertEqual(core.decoded_entries(old.db.execute(query)), core.decoded_entries(new.db.execute(query)))
            self.assertEqual(json.loads((self.output / "grammar.json").read_text())[1], new._signature)
            with closing(sqlite3.connect(self.output / index.name)) as db:
                self.assertEqual(db.execute("select signature from build").fetchone(), (new._signature,))
            self.assertEqual((self.output / "semantic/signature").read_text(),
                             discovery.index_signatures(self.output / index.name)[0])
            with self.assertRaises(sqlite3.OperationalError):
                new.db.execute("delete from main.entries")
        with self.assertRaises(ValueError):
            entry_packing.stage(self.source, self.output)

    def test_invalid_source_and_stale_sidecar(self):
        (self.source / "grammar.json").write_text('[2,"stale",{}]')
        with self.assertRaisesRegex(ValueError, "Stale"):
            entry_packing.stage(self.source, self.output)
        (self.source / "public.sha256").write_text("")
        with self.assertRaisesRegex(ValueError, "checksum"):
            entry_packing.stage(self.source, self.output)
        self.assertFalse(self.output.exists())

    def test_corruption_fails_closed(self):
        entry_packing.prepare(self.base, self.output)
        with closing(sqlite3.connect(self.output)) as db:
            decode = codec.decoder(db)
            blob = db.execute("select entry from entries limit 1").fetchone()[0]
            for invalid in (blob[:-1], blob + b'x'):
                with self.assertRaises(ValueError):
                    decode(invalid)
            db.execute("update entry_codec set sha256='wrong'")
            with self.assertRaisesRegex(ValueError, "Corrupt"):
                codec.configure(db)

    def test_unsupported_versions_and_compact_conversion(self):
        with closing(sqlite3.connect(self.base)) as db:
            db.execute("create table reading_list(word text)")
            with self.assertRaisesRegex(ValueError, "enriched"):
                entry_packing.prepare(self.base, self.output)
            db.execute("pragma user_version=99")
            with self.assertRaisesRegex(ValueError, "Unsupported"):
                LexCore(self.source)
        self.assertFalse(self.output.exists())

    def test_corrupt_source_is_never_published(self):
        with closing(sqlite3.connect(self.base)) as db:
            db.execute("update entries set entry=x'00' where rowid=11")
            db.commit()
        with self.assertRaises(zlib.error):
            entry_packing.prepare(self.base, self.output)
        self.assertFalse(self.output.exists())
