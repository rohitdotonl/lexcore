"""Exercise the experimental comparison without model weights or a network."""
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from builders import teacher_audit as audit


class TeacherAuditTest(unittest.TestCase):
    def test_reject_before_conversion(self):
        with TemporaryDirectory() as folder, patch.object(audit.sense_graph, "convert") as convert:
            inputs = Path(folder)
            (inputs / "model.safetensors").write_bytes(b"unverified")
            with self.assertRaisesRegex(ValueError, "Unexpected file"):
                audit.build(inputs, inputs / "bundle")
            convert.assert_not_called()
            self.assertFalse((inputs / "bundle").exists())

    def test_preserve_both_directions_and_neither(self):
        reader = SimpleNamespace(sense_model=SimpleNamespace(disabled=False))
        rows = [(w, "noun", "a", "line") for w in ("one", "two", "three")]
        with patch.object(audit.context_audit, "predict", side_effect=list("baabbc")):
            total, groups, _ = audit.compare(reader, reader, rows)
        self.assertEqual(total, dict(cases=3, current=1, candidate=1, gain=1, loss=1, changed_both_wrong=1))
        self.assertEqual(groups["noun"], total)

    def test_missing_pairs_and_repeated_headwords(self):
        reader = SimpleNamespace(sense_model=SimpleNamespace(disabled=False))
        rows = [("test", "verb", "a", "b", gold) for gold in (True, False)]
        answers = [(x, False) for x in (None, True, False, True)]
        with patch.object(audit.wic_audit, "predict", side_effect=answers):
            total, _, bounds = audit.compare(reader, reader, rows, paired=True)
        self.assertEqual((total["same_current"], total["same_candidate"]), (0, 1))
        self.assertEqual((total["gain"], total["loss"]), (1, 1))
        self.assertEqual(bounds, (0, 0))

    def test_regional_agreement_can_be_wrong(self):
        reader = SimpleNamespace(sense_model=SimpleNamespace(disabled=False))
        cases = [("goal", "left", "right")]
        with patch.object(audit.paired_audit, "cases", return_value=cases), patch.object(
                audit.paired_audit, "predict", side_effect=["goal", "other", "other", "other"]) as predict:
            counts = audit.regional(reader, reader, [("colour", "color")])
        self.assertEqual(counts["current_uk"], 1)
        self.assertEqual(counts["current_us"], 0)
        self.assertEqual(counts["candidate_agree"], 1)
        self.assertEqual(counts["candidate_both"], 0)
        self.assertTrue(all(call.args[-1] == {"left", "right"} for call in predict.call_args_list))

    def test_worker_failure_invalidates_comparison(self):
        broken = SimpleNamespace(sense_model=SimpleNamespace(disabled=True))
        with patch.object(audit.context_audit, "predict", return_value="a"):
            with self.assertRaisesRegex(RuntimeError, "Model failed"):
                audit.compare(broken, broken, [("word", "noun", "a", "sentence")])
