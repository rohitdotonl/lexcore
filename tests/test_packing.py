"""Verified upgrades operate on copies and preserve spelling pairs."""
from contextlib import closing
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest

from builders import packing


class PackingTest(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.source = Path(folder.name) / "old"
        self.candidate = self.source.with_name("candidate")
        with closing(sqlite3.connect(self.source)) as db:
            db.executescript("""
                create table grams(gram text,id integer);
                create table edits(short text,id integer);
                create table joined(fold text,word text);
                create table vocab(id integer primary key,word text);
                insert into vocab values(42,'colour');
                insert into grams values('col',42),('col',17);
                insert into edits values('color',42);
                insert into joined values('icecream','ice cream'),('icecream','ice-cream');
                pragma user_version=1;
            """)

    def test_upgrade_only_once(self):
        original = self.source.read_bytes()
        self.assertTrue(packing.prepare(self.source, self.candidate))
        self.assertEqual(self.source.read_bytes(), original)
        with closing(sqlite3.connect(self.candidate)) as db:
            self.assertTrue(packing.packed(db))
            self.assertEqual(db.execute("pragma user_version").fetchone(), (1,))
            self.assertEqual(db.execute("select word from vocab where id=42").fetchone(), ("colour",))
            self.assertEqual(db.execute("select id from grams where gram='col' order by id").fetchall(),
                             [(17,), (42,)])
            self.assertEqual(db.execute("select count(*) from joined").fetchone(), (2,))
        other = self.source.with_name("other")
        self.assertFalse(packing.prepare(self.candidate, other))
        self.assertFalse(other.exists())

    def test_duplicate_pair_fails_without_changing_source(self):
        with closing(sqlite3.connect(self.source)) as db:
            db.execute("insert into edits values('color',42)")
            db.commit()
        original = self.source.read_bytes()
        with self.assertRaises(sqlite3.IntegrityError):
            packing.prepare(self.source, self.candidate)
        self.assertEqual(self.source.read_bytes(), original)
