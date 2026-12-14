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
        self.assertEqual(self.worker.call_count, 2)
        self.worker.assert_called_with("They *lead* us.", list("10234567"))
        self.assertEqual([i for _, i in self.pairs], [1, 0, *range(2, 10)])

    def test_never_recheck_a_pair_without_new_definitions(self):
        worker = Mock(return_value=[3, 3, 1, 0])
        self.assertTrue(contextual.refine(worker, self.pairs, "lead", "They lead us."))
        self.assertEqual(worker.call_count, 2)
        worker.assert_called_with("They *lead* us.", list("01345678"))
        self.assertEqual([i for _, i in self.pairs], list(range(10)))

    def test_later_definition_must_beat_both_leaders(self):
        first = [1, 4, 2, 0, 0, 0, 0, 0, -1]
        for scores, expected in (([2, 3, 7, 0, -1], 8), ([2, 3, 5, 0, -1], 1),
                                 ([2, 3, 8, 0, 9], 1), (None, 1)):
            pairs = [(dict(s), i) for s, i in self.pairs]
            worker = Mock(side_effect=[first, scores])
            self.assertTrue(contextual.refine(worker, pairs, "lead", "They lead us."))
            worker.assert_called_with("They *lead* us.", list("1289"))
            self.assertEqual(pairs[0][1], expected)
            self.assertCountEqual([i for _, i in pairs], range(10))

    def test_reserved_tail_cannot_enter_the_second_prompt(self):
        self.pairs[8][0]["definition"] = "[MASK]"
        self.assertTrue(self.refine([1] * 8 + [0]))
        self.assertEqual(self.worker.call_count, 1)

    def test_decisive_shortlist_skips_the_extra_pass(self):
        self.assertTrue(self.refine([5, 2, 0, -1]))
        self.assertEqual(self.worker.call_count, 1)

    def test_close_binary_comparison_reverses_both_definitions(self):
        pairs = self.pairs[:2]
        worker = Mock(side_effect=[[2, 1.5, -1], [3, 0, -1]])
        self.assertTrue(contextual.refine(worker, pairs, "lead", "They lead us."))
        worker.assert_called_with("They *lead* us.", ["1", "0"])
        self.assertEqual(pairs[0][1], 1)
        self.assertEqual(pairs[0][0]["contextScore"], 15.25)

    def test_decisive_binary_comparison_stays_single_pass(self):
        worker = Mock(return_value=[2, 0, -1])
        self.assertTrue(contextual.refine(worker, self.pairs[:2], "lead", "They lead us."))
        self.assertEqual(worker.call_count, 1)

    def test_abstention_on_second_pass_preserves_first_pass(self):
        for missing in (None, [1, 2, 3], [0, 1], [float("nan"), 1, 0]):
            pairs = [({"definition": str(i), "contextScore": 0}, i) for i in range(2)]
            worker = Mock(side_effect=[[1, 2, 0], missing])
            self.assertTrue(contextual.refine(worker, pairs, "lead", "They lead us."))
            self.assertEqual([(s["contextScore"], i) for s, i in pairs], [(5, 1), (0, 0)])

    def test_close_choice_filters_and_gap(self):
        a = {"tags": [], "contextScore": 9, "definition": "Shape."}
        b = {"tags": [], "contextScore": 4, "definition": "Style."}
        self.assertTrue(contextual.close_readings(a, b, {"rare"}))
        for change in (dict(tags=["rare"]), dict(tags=["vulgar"]), dict(contextScore=3),
                       dict(definition="a" * 101), dict(inflection=True),
                       dict(definition="Synonym of style.")):
            self.assertFalse(contextual.close_readings(a, dict(b, **change), {"rare"}))

    def test_older_reading_can_offer_a_short_unmarked_alternative(self):
        excluded = {"obsolete", "archaic", "dated", "rare"}
        b = {"tags": [], "contextScore": 4, "definition": "A promise."}
        for tag in contextual.OLDER_USAGE:
            a = {"tags": [tag], "contextScore": 19, "definition": "A pledge."}
            self.assertTrue(contextual.close_readings(a, b, excluded))
            self.assertFalse(contextual.close_readings(dict(a, contextScore=20), b, excluded))
            self.assertFalse(contextual.close_readings(dict(a, tags=[tag, "rare"]), b, excluded))
            for blocked in (tag, "rare", "offensive"):
                self.assertFalse(contextual.close_readings(a, dict(b, tags=[blocked]), excluded))
            self.assertFalse(contextual.close_readings(a, dict(b, definition="a" * 101), excluded))

    def test_alternative_id_must_be_on_the_same_page(self):
        def close(model, pairs, *args):
            pairs[0][0]["contextScore"] = 10
            pairs[1][0]["contextScore"] = 9
            return True

        with LexCore(use_senses=False) as engine, patch.object(contextual, "rank_sentence", close):
            if not engine.grammar_weights:
                self.skipTest("Requires enriched readings")
            engine.sense_model = Mock()
            def lookup(**kwargs):
                return engine.lookup("bank", pos="noun", context="They visited the bank.", **kwargs)["groups"][0]
            group = lookup(limit=2)
            self.assertEqual(group["alternativeId"], group["senses"][1]["id"])
            self.assertNotIn("alternativeId", lookup(limit=1))
            self.assertNotIn("alternativeId", lookup(offset=1))
            self.assertNotIn("alternativeId", engine.lookup("bank")["groups"][0])

    def test_form_scoring_preserves_the_surface_word_and_links(self):
        predict = Mock(return_value=None)
        contextual.rank_sentence(predict, self.pairs, "go", "He go home.", "He went home.")
        predict.assert_called_once_with("He *went* home.", list("01234567"))
        self.pairs[0][0]["inflection"] = True
        self.assertFalse(
            contextual.rank_sentence(predict, self.pairs, "went", "He went home.", "He went home.")
        )
        self.assertEqual(predict.call_count, 1)

    def test_inflected_words_preserve_strong_dictionary_leads(self):
        predict = Mock(return_value=None)
        self.pairs[0][0]["contextScore"] = 11
        contextual.rank_sentence(predict, self.pairs, "go", "He go home.", "He went home.")
        predict.assert_called_once_with("He *went* home.", list("0123"))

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
