import io
import unittest
from unittest.mock import Mock

from builders.reader_audit import context

from builders.reader_score import BASELINE, WORDS, reviewed, scores


class ReaderScoreTest(unittest.TestCase):
    def test_equal_measure_weights_then_category_weights(self):
        rows, total = scores({"a": (80, {"a": (1, 1), "b": (0, 1000)}), "b": (20, {"a": (1, 1)})})
        self.assertEqual(rows, {"a": 5, "b": 10})
        self.assertEqual(total, 6)

    def test_reject_partial_or_impossible_data(self):
        for sample in ({"a": (99, {"x": (1, 1)})}, {"a": (100, {"x": (1, 0)})},
                       {"a": (100, {"x": (3, 2)})}, {"a": (100, {})}):
            with self.assertRaises(ValueError):
                scores(sample)
        for names in ("unknown", "cellar cellar"):
            with self.assertRaises(ValueError):
                reviewed(names)

    def test_changed_snapshot_with_correct_length_fails_before_prediction(self):
        snapshot = Mock()
        snapshot.open.return_value = io.StringIO('[]\n' * 10831 + '{"count": 10831}\n')
        with self.assertRaisesRegex(ValueError, "Changed inputs"):
            context(None, snapshot)

    def test_reference_run(self):
        self.assertEqual(len(set(WORDS)), 50)
        rows, total = scores(BASELINE)
        self.assertEqual(len(rows), 10)
        self.assertAlmostEqual(rows["Context"], 7.62)
        self.assertEqual(round(total, 1), 8.2)
