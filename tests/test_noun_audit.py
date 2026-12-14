from pathlib import Path
from unittest import TestCase
import json

from builders import noun_audit as audit


class Reader:
    def lookup(self, word, *, context="", pos=None, **options):
        ids = "abc" if not context else ("cab" if pos else "bac")
        return {"groups": [{"pos": "noun", "senses": [
            {"id": sid, "examples": ["Test, example!"]} for sid in ids
        ]}]}


class NounReview(TestCase):
    def test_packet_excludes_echo_and_repeated_headword(self):
        rows = {"duplicate": ("one", "test example"), "b": ("one", "line"),
                "c": ("one", "another"), "d": ("two", "different")}
        packet = list(audit.sample(Reader(), rows, 2, "fixed"))
        self.assertEqual({row[1] for row in packet}, {"one", "two"})
        self.assertNotIn("duplicate", {row[0] for row in packet})
        self.assertEqual(packet, list(audit.sample(Reader(), rows, 2, "fixed")))

    def test_labels_refer_to_presented_order(self):
        senses = [{"id": "third"}, {"id": "first"}, {"id": "second"}]
        self.assertEqual(audit.record("key", senses, "AC"), ["key", ["second", "third"]])
        for invalid in ("", "D", "AA", "a"):
            with self.assertRaises(ValueError):
                audit.record("key", senses, invalid)

    def test_fixed_answers_and_denominators(self):
        rows = {k: (k, "sentence") for k in "xyz"}
        counts = audit.evaluate(Reader(), rows, [["x", ["a", "b"]], ["y", "missing"], ["z", "unclear"]])
        self.assertEqual(counts["sample"], 3)
        self.assertEqual(counts["scored"], 1)
        self.assertEqual(counts["multiple"], 1)
        self.assertEqual(counts["default"], 1)
        self.assertEqual(counts["automatic"], 1)
        self.assertEqual(counts["noun_first"], 0)
        self.assertEqual(counts["noun_top2"], 1)
        for bad in ([["x", ["gone"]]], [["x", "missing"], ["x", "missing"]], [["unknown", "unclear"]]):
            with self.assertRaises(ValueError):
                audit.evaluate(Reader(), rows, bad)
        with self.assertRaises(ValueError):
            audit.evaluate(Reader(), {"x": ("word", "Test example")}, [["x", ["a"]]])

    def test_frozen_pilot(self):
        directory = Path(audit.__file__).with_name("noun_pilot")
        for split in ("GUM", "EWT", "PUD"):
            labels = json.loads((directory / (split + ".json")).read_text())
            self.assertEqual(len(labels), 20)
            self.assertEqual(len(dict(labels)), 20)
            for key, ids in labels:
                self.assertRegex(key, r"^[a-f0-9]{20}$")
                if isinstance(ids, list):
                    self.assertTrue(ids)
                    for sid in ids:
                        self.assertRegex(sid, r"^[a-f0-9]{24}$")
                else:
                    self.assertIn(ids, ("missing", "unclear"))
