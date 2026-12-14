import io
import unittest
from unittest.mock import Mock, patch

from builders import replay_audit as replay


class ReplayAudit(unittest.TestCase):
    @patch.object(replay, "cases", return_value=[
        (0, "bank", True, "noun", "a", "First sentence."),
        (1, "lead", False, "verb", "b", "Second sentence."),
    ])
    @patch.object(replay, "predict", side_effect=[None, "b", "a", None])
    def test_replays_same_inputs_and_counts_both_directions(self, predict, cases):
        stream = io.StringIO()
        replay.freeze("old", stream)
        stream.seek(0)
        scores = replay.compare("new", stream)
        self.assertEqual(scores["all"], dict(cases=2, before=1, after=1, gained=1, lost=1))
        self.assertEqual(scores["one POS"]["gained"], 1)
        self.assertEqual(scores["verb"]["lost"], 1)
        cases.assert_called_once_with("old")
        self.assertEqual(predict.call_args.args, ("new", "lead", "Second sentence."))

    def test_reject_incomplete_data(self):
        for text in ("", '{"count": 1}\n'):
            with self.assertRaises(ValueError):
                replay.compare(None, io.StringIO(text))

    def test_reject_missing_syntax(self):
        with self.assertRaisesRegex(ValueError, "syntax"):
            replay.require_models(Mock(data_profile="enriched", syntax_model=None))
