"""Exercise direct sense evaluation and worker timing without external data."""
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from builders import lexen_audit as audit, teacher_timing as timing


class TransferTest(unittest.TestCase):
    def test_exclude_partial_and_colliding_projections(self):
        links = {"a": 1, "b": 2, "c": 3, "d": 3}
        self.assertEqual(audit.acceptable(links, ["a", "b"]), {1, 2})
        for keys in ([], ["a", "e"], ["a", "c"], ["c", "d"]):
            self.assertFalse(audit.acceptable(links, keys))

    def test_reject_unverified_inputs_before_parsing(self):
        with TemporaryDirectory() as folder:
            source = Path(folder) / "unverified"
            source.write_bytes(b"invalid")
            with self.assertRaisesRegex(ValueError, "Unexpected file"):
                audit.inventory(source)
            with self.assertRaisesRegex(ValueError, "Unexpected file"):
                list(audit.cases(None, source, source, 1, {}))

    def test_hide_matching_example_before_scoring(self):
        sense = {"id": 7, "examples": ["The bank!", "A second sentence."]}

        def lookup(*args, **kwargs):
            audit.core.order(None, "bank", "noun", [(sense, None)], "the bank")
            return {"groups": [{"senses": [sense]}]}

        engine = SimpleNamespace(lookup=lookup, sense_model=SimpleNamespace(disabled=False))
        with patch.object(audit.ranking, "order") as rank:
            self.assertEqual(audit.predict(engine, "bank", "noun", "the bank"), ([7], True))
            rank.assert_called_once()
            self.assertEqual(sense["examples"], ["A second sentence."])

    def test_second_choice_is_separate_from_first(self):
        rows = [("w", "noun", "line", 3, {1, 2}, True)]
        with patch.object(audit, "predict", side_effect=[([3, 1], False), ([2, 3], True)]):
            counts, words, _ = audit.compare(None, None, rows)
        self.assertEqual(words, 1)
        self.assertEqual(counts["reviewed"], counts["total"])
        self.assertEqual(counts["noun"]["current"], 0)
        self.assertEqual(counts["noun"]["current_top2"], 1)
        self.assertEqual(counts["noun"]["gains"], 1)

    def test_alternate_first_worker_and_restore_digest(self):
        def reader():
            return SimpleNamespace(sense_model=SimpleNamespace(worker=object()))

        a, b = reader(), reader()
        original = timing.contextual.FILES.copy()
        rows = [("w", "noun", "first", "second", True)] * 2
        with patch.object(timing, "elapsed", return_value=1) as run, patch.object(timing, "resident"):
            timing.timing(a, b, rows)
            self.assertEqual([call.args[0] for call in run.call_args_list], [a, b, a, b, b, a])
            run.side_effect = [1, RuntimeError("failed")]
            with self.assertRaisesRegex(RuntimeError, "failed"):
                timing.timing(a, b, rows)
        self.assertEqual(timing.contextual.FILES, original)
