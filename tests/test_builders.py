"""Small, offline checks for fresh builds and upgrades."""
import tempfile
import unittest
from pathlib import Path

from builders import full, wiktionary
from install import publish


class BuilderTest(unittest.TestCase):
    def test_shared_pronunciation(self):
        sounds, recordings = wiktionary.pronunciation([
            {"tags": ["Received-Pronunciation", "General-American"], "ipa": "/tʊk/"},
            {"tags": ["US"], "ogg_url": "https://example.org/recording.ogg"},
        ])
        self.assertEqual(sounds, {"UK": "/tʊk/", "US": "/tʊk/"})
        self.assertFalse(recordings)

    def test_reject_modified_input(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder)
            candidate = source / "build"
            candidate.mkdir()
            (source / "english.gz").write_bytes(b"unexpected")
            with self.assertRaisesRegex(ValueError, "Source changed"):
                full.prepare(candidate, source)
            self.assertFalse((candidate / "lexicon.sqlite3").exists())

    def test_failed_upgrade_restores_both_indexes(self):
        with tempfile.TemporaryDirectory() as folder:
            data = Path(folder)
            candidate = data / "stage"
            candidate.mkdir()
            names = ("lexicon.sqlite3", "metadata.sqlite3", "public.sha256")
            for name in names:
                (data / name).write_text("old")
            for name in names[:2]:
                (candidate / name).write_text("new")
            with self.assertRaises(FileNotFoundError):
                publish(candidate, data, names)
            for name in names:
                self.assertEqual((data / name).read_text(), "old")
