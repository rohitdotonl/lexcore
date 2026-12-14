"""Small, offline checks for fresh builds and upgrades."""
import tempfile
import unittest
from pathlib import Path

from builders import full, parents, wiktionary
from install import publish


class BuilderTest(unittest.TestCase):
    def test_parent_definitions_exclude_ambiguous_links(self):
        def record(parent):
            return dict(lang_code="en", word="test", pos="noun",
                        senses=[dict(glosses=[parent, "Especially a short trial."])])
        row = record("An examination.")
        self.assertEqual(len(parents.readings([row, row])), 1)
        self.assertFalse(parents.readings([row, record("A shell."), row]))
        self.assertFalse(parents.readings([dict(row, lang_code="fr")]))

    def test_parent_upgrade_rejects_changed_source_before_publishing(self):
        with tempfile.TemporaryDirectory() as folder:
            data = Path(folder)
            (data / "english.gz").write_bytes(b"wrong archive")
            target = data / "parents.sqlite3"
            target.write_bytes(b"old")
            with self.assertRaisesRegex(ValueError, "Unexpected"):
                parents.upgrade(data, data)
            self.assertEqual(target.read_bytes(), b"old")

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

    def test_invalid_embedding_input_keeps_the_index(self):
        from builders import semantic
        from lexcore import data_path
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for name in ("lexicon.sqlite3", "metadata.sqlite3", "discovery.sqlite3"):
                if not (data_path() / name).exists():
                    self.skipTest("No discovery index")
                (root / name).symlink_to((data_path() / name).resolve())
            (root / "model.safetensors").write_bytes(b"not verified")
            with self.assertRaisesRegex(ValueError, "Unexpected semantic data"):
                semantic.build(root, inputs=root)
            self.assertFalse((root / "semantic/signature").exists())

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
