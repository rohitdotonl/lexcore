from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock, patch

from lexcore import LexCore, contextual


class ContextualTests(TestCase):
    def test_mark_one_word(self):
        self.assertEqual(contextual.marked("lead", "Lead us home."), "*Lead* us home.")
        for line in (
            "lead",
            "lead and lead",
            "she led them",
            "leaders are here",
            "They *lead* us",
            "We lead [MASK] now",
            "lead" + " us" * 100,
        ):
            self.assertEqual(contextual.marked("lead", line), "")

    def setUp(self):
        self.pairs = [({"definition": str(i), "contextScore": 10 - i}, i) for i in range(10)]

    def refine(self, values):
        self.worker = Mock(return_value=values)
        return contextual.refine(self.worker, self.pairs, "lead", "They lead us.")

    def test_shortlist_and_truncated_prompt(self):
        self.assertTrue(self.refine([0, 2, -1]))
        self.worker.assert_called_once_with("They *lead* us.", list("01234567"))
        self.assertEqual([i for _, i in self.pairs], [1, 0, *range(2, 10)])

    def test_form_scoring_preserves_the_surface_word_and_links(self):
        predict = Mock(return_value=None)
        contextual.rank_sentence(predict, self.pairs, "go", "He go home.", "He went home.")
        predict.assert_called_once_with("He *went* home.", list("0123"))
        self.pairs[0][0]["inflection"] = True
        self.assertFalse(
            contextual.rank_sentence(predict, self.pairs, "went", "He went home.", "He went home.")
        )
        self.assertEqual(predict.call_count, 1)

    def test_abstention_keeps_original_scores(self):
        for values in (
            None,
            {},
            [1, 2],
            [1, 3, 3],
            [1, 2, float("nan")],
            [0, 2, float("inf")],
            ["x", 0, 1],
            [1] * 10,
        ):
            self.assertFalse(self.refine(values))
            self.assertEqual([s["contextScore"] for s, _ in self.pairs], list(range(10, 0, -1)))

    def test_no_execution_with_missing_or_corrupt_assets(self):
        with TemporaryDirectory() as tmp, patch("subprocess.Popen") as popen:
            for state in ("missing", "corrupt"):
                model = contextual.LocalModel(Path(tmp), Path(tmp))
                if state == "corrupt":
                    (Path(tmp) / "sense.onnx").write_bytes(b"invalid")
                self.assertIsNone(model("test", []))
                self.assertTrue(model.disabled)
                model.close()
            popen.assert_not_called()

    def test_installed_worker(self):
        with LexCore(use_senses=False) as baseline:
            self.assertIsNone(baseline.sense_model)
        with LexCore() as engine:
            model = engine.sense_model
            if not model or not engine.grammar_weights:
                self.skipTest("Requires the optional sense profile")
            engine.lookup("bank")
            self.assertIsNone(model.worker)
            engine.lookup("bank", pos="noun", context="They deposited cash at the bank.")
            self.assertFalse(model.disabled)
            child = model.worker
            self.assertIsNotNone(child)
            engine.lookup("bank", context="We walked along the river bank.")
            self.assertIs(model.worker, child)
        self.assertIsNotNone(child.poll())
