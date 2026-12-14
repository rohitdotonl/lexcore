from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from builders import coarse_audit, mcl_audit, wic_audit
from lexcore import LexCore


class PairedMeaningTest(unittest.TestCase):
    def test_mcl_joins_labels_by_id(self):
        rows = [dict(id=k, lemma="Plant", pos="NOUN", sentence1="First.", sentence2="Second.")
                for k in ("a", "b")]
        answers = [dict(id="b", tag="F"), dict(id="a", tag="T")]
        paired = list(mcl_audit.paired(rows, answers))
        self.assertEqual(paired[0], ("plant", "noun", "First.", "Second.", True))
        self.assertFalse(paired[1][-1])
        with self.assertRaises(ValueError):
            list(mcl_audit.paired(rows, answers * 2))
        with self.assertRaises(ValueError):
            list(mcl_audit.paired(rows[:1], answers))

    def test_coarse_agreement_penalizes_missing_answers(self):
        self.assertEqual(coarse_audit.agreement([(0, "a"), (0, "a"), (1, "b")]), (1, 1))
        self.assertEqual(coarse_audit.agreement([(0, "a"), (0, "a"), (1, None)]), (1, 0))
        self.assertEqual(coarse_audit.agreement([(0, None), (0, "a"), (1, "b")]), (0, 0.5))

    def test_unverified_archive_rejected(self):
        with TemporaryDirectory() as tmp:
            file = Path(tmp) / "input.zip"
            file.write_bytes(b"unverified archive")
            with self.assertRaisesRegex(ValueError, "WiC"):
                list(wic_audit.cases(file, "test"))
            with self.assertRaisesRegex(ValueError, "MCL-WiC"):
                list(mcl_audit.cases(file, "test"))

    def test_missing_does_not_count_as_same_or_different(self):
        rows = [("test", "noun", "first", "second", label) for label in (True, False)]
        with patch.object(wic_audit, "predict", return_value=(None, False)):
            result = wic_audit.audit(None, rows)
        self.assertEqual(result["missing"], 2)
        self.assertEqual(result["correct"], 0)

    def test_examples_are_masked_on_both_sides(self):
        with LexCore() as engine:
            first, second = "The cat slept .", "I fed the cat ."
            from lexcore import core

            def lookup(*args, **kwargs):
                pairs = [({"examples": ["The CAT slept.", "I fed the cat!", "Other."]}, {})]
                core.order(None, "cat", "noun", pairs, "")
                self.assertEqual(pairs[0][0]["examples"], ["Other."])
                return {"groups": [{"senses": [{"id": "animal"}]}]}

            with patch.object(engine, "lookup", side_effect=lookup) as mock_lookup, \
                    patch.object(wic_audit.ranking, "order"):
                self.assertEqual(wic_audit.predict(engine, "cat", "noun", first, second),
                                 (True, True))
                self.assertEqual(mock_lookup.call_count, 2)
