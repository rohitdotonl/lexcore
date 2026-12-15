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

    def test_prompt_normalization_preserves_canonical_sense(self):
        sense = dict(id="original", definition="A  legal\nclaim.", tags=["law"],
                     parentDefinition="A demand.", synonyms=["assertion"])
        pairs = [(sense, None)]
        self.assertEqual(contextual.definitions(pairs), ["A legal claim."])
        self.assertEqual(sense["definition"], "A  legal\nclaim.")
        self.assertEqual(sense["id"], "original")

    def test_reordered_scores_keep_ids_with_their_definitions(self):
        pairs = [(dict(id=i, definition=text, contextScore=0), None)
                 for i, text in enumerate(("Metal.", "A clue.", "To guide."))]
        worker = Mock(return_value=[1, 2, 6, 0])
        self.assertTrue(contextual.refine(worker, pairs, "lead", "They lead us home."))
        worker.assert_called_once_with("They *lead* us home.", ["Metal.", "A clue.", "To guide."])
        self.assertEqual([(s["id"], s["definition"]) for s, _ in pairs],
                         [(2, "To guide."), (1, "A clue."), (0, "Metal.")])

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

    def test_close_leader_competes_with_actual_runner_up(self):
        pairs = [(dict(id=i, definition=str(i), contextScore=score), None)
                 for i, score in enumerate((3.5, 2, 1))]
        worker = Mock(side_effect=[[2, 0, 2, -1], [4, 0, -1]])
        self.assertTrue(contextual.refine(worker, pairs, "lead", "They lead us."))
        self.assertEqual(worker.call_count, 2)
        worker.assert_called_with("They *lead* us.", ["2", "0"])
        self.assertEqual([s["id"] for s, _ in pairs], [2, 0, 1])
        self.assertEqual([s["contextScore"] for s, _ in pairs], [16, 8.5, 2])

    def test_multi_sense_recheck_preserves_abstentions(self):
        for response in (None, [0, 1], [1, 2, 3], [1, 2, 3, 0], [float("nan"), 1, 0]):
            with self.subTest(response=response):
                pairs = [(dict(s), i) for s, i in self.pairs[:3]]
                worker = Mock(side_effect=[[2, 2, 0, -1], response])
                self.assertTrue(contextual.refine(worker, pairs, "lead", "They lead us."))
                self.assertEqual(worker.call_count, 2)
                self.assertEqual([s["contextScore"] for s, _ in pairs], [20, 19, 8])

    def test_skip_recheck_after_overtake_or_wide_margin(self):
        for values in ([2, 2.4, 0, -1], [2, 1.69, 0, -1]):
            pairs = [(dict(s), i) for s, i in self.pairs[:3]]
            worker = Mock(return_value=values)
            self.assertTrue(contextual.refine(worker, pairs, "lead", "They lead us."))
            self.assertEqual(worker.call_count, 1)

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

    def test_mark_with_span_on_repeated_words_and_long_paragraphs(self):
        self.assertEqual(
            contextual.marked("can", "Can you open the can?", span=(0, 3)),
            "*Can* you open the can?",
        )
        self.assertEqual(
            contextual.marked("can", "Can you open the can?", span=(17, 20)),
            "Can you open the *can*?",
        )
        pad = "The morning was quiet and clear. " * 20
        long_text = pad + "We deposited cash at the bank downtown. " + pad
        start = long_text.index("bank")
        marked = contextual.marked("bank", long_text, span=(start, start + 4))
        self.assertIn("*bank*", marked)
        self.assertLessEqual(len(contextual.TARGET.findall(marked)), 80)

    def test_unique_paragraph_target_at_either_edge_and_middle(self):
        pad = "The rain stopped just before we reached the old town square. " * 15
        sentence = "Please book a room near the station."
        for text in (sentence + " " + pad, pad + sentence + " " + pad, pad + sentence):
            with self.subTest(start=text.index("book")):
                start = text.index("book")
                line = contextual.marked("book", text)
                self.assertEqual(line, contextual.marked("book", text, (start, start + 4)))
                self.assertIn("Please *book* a room near the station.", line)
                self.assertTrue(line.startswith(("The rain", "Please")))
                self.assertTrue(line.endswith(("square.", "station.")))
                self.assertLessEqual(len(contextual.TARGET.findall(line)), 80)
                worker = Mock(return_value=[1, 2, -1])
                contextual.rank_sentence(worker, self.pairs[:2], "book", text, text)
                self.assertEqual(worker.call_args_list[0].args[0], line)

    def test_sentence_edges_and_surface_offsets(self):
        for sep in (". ", "? ", "! ", "\n"):
            sentence = "Book a room beside the very last station"
            text = "A long walk from home" + sep + sentence + sep + "We arrived at noon"
            start = text.index("Book")
            window, span = contextual.focus_window(text, (start, start + 4), 8)
            self.assertEqual(window, sentence + sep.strip())
            self.assertEqual(window[slice(*span)], "Book")

    def test_full_paragraph_ambiguity_and_reserved_tokens(self):
        pad = "Some guests arrived early. " * 42
        for text in ("I book a book. " + pad, "Please book now. " + pad + "A book fell.",
                     "[MASK] " + pad + "Please book now.", "Please book now. " + pad + "*"):
            self.assertEqual(contextual.marked("book", text), "")
        text = "Please book now. " + pad + "A book fell."
        start = text.rindex("book")
        self.assertIn("A *book* fell.", contextual.marked("book", text, (start, start + 4)))

    def test_over_budget_target_sentence(self):
        text = "We set off. " + "rain " * 90 + "bank " + "wind " * 90 + "stopped."
        line = contextual.marked("bank", text)
        self.assertEqual(len(line.split()), 80)
        self.assertIn("*bank*", line)

    def test_rescue_pos_promotes_only_decisive_alternative(self):
        ordered = [
            ("noun", [({"definition": "a metal container", "contextScore": 5}, None)]),
            ("verb", [({"definition": "to be able to", "contextScore": 4}, None)]),
        ]
        # Weak lead (< 1.5) stays put.
        worker = Mock(return_value=[1.0, 2.0, -1.0])
        self.assertFalse(contextual.rescue_pos(worker, ordered, "can", "Can you help?", "Can you help?"))
        self.assertEqual(ordered[0][0], "noun")
        # Decisive lead (>= 1.5) promotes the second POS.
        worker = Mock(return_value=[0.5, 3.0, -1.0])
        self.assertTrue(contextual.rescue_pos(worker, ordered, "can", "Can you help?", "Can you help?"))
        self.assertEqual(ordered[0][0], "verb")

    def test_rescue_third_category_in_one_bounded_prompt(self):
        groups = [(pos, [({"definition": pos + str(i)}, None) for i in range(4)])
                  for pos in ("noun", "verb", "adj", "adv")]
        worker = Mock(return_value=[1, 0, 0, 2, 1, 1, 0, 3, -1])
        line = "The brief meeting ended early."
        self.assertTrue(contextual.rescue_pos(worker, groups, "brief", line, line))
        worker.assert_called_once_with("The *brief* meeting ended early.",
                                       ["noun0", "noun1", "noun2", "verb0", "verb1",
                                        "verb2", "adj0", "adj1"])
        self.assertEqual([g[0] for g in groups], ["adj", "noun", "verb", "adv"])

    def test_finite_form_with_lexical_senses_keeps_its_pronunciation(self):
        verbs = [({"definition": "simple past of read", "inflection": True}, None),
                 ({"definition": "To interpret"}, None)]
        groups = [("verb", verbs), ("noun", [({"definition": "A reading"}, None)])]
        worker = Mock()
        line = "I read yesterday."
        self.assertFalse(contextual.rescue_pos(worker, groups, "read", line, line))
        worker.assert_not_called()

    def test_rescue_keeps_form_link_and_rejects_truncation(self):
        form = {"definition": "past participle of tire", "inflection": True}
        verbs = [(form, None)]
        groups = [("verb", verbs), ("adj", [({"definition": "Sleepy"}, None)])]
        line = "The tired child sat down."
        worker = Mock(return_value=[0, 3])
        base = Mock(return_value=[({"definition": "To exhaust"}, None)])
        self.assertFalse(contextual.rescue_pos(worker, groups, "tired", line, line,
                                              base_candidates=base))
        worker.return_value = [0, 3, -1]
        self.assertTrue(contextual.rescue_pos(worker, groups, "tired", line, line,
                                             base_candidates=base))
        self.assertEqual(worker.call_args.args[1], ["To exhaust", "Sleepy"])
        self.assertIs(groups[1][1][0][0], form)

    def test_lookup_span_validation_and_disambiguation(self):
        with LexCore() as engine:
            for bad in ([0], (3, 3), (-1, 2), (0, 99), ("0", "3")):
                with self.assertRaises(ValueError):
                    engine.lookup("can", context="Can you?", span=bad)
            if not engine.sense_model or not engine.grammar_weights:
                self.skipTest("Requires the optional sense profile")
            sentence = "Can you open the can?"
            verb = engine.lookup("can", context=sentence, span=(0, 3), limit=1)
            noun = engine.lookup("can", context=sentence, span=(17, 20), limit=1)
            self.assertEqual(verb["groups"][0]["pos"], "verb")
            self.assertEqual(noun["groups"][0]["pos"], "noun")

    def test_asymmetric_teacher_escalation(self):
        with TemporaryDirectory() as tmp:
            student = contextual.LocalModel(Path(tmp), Path(tmp))
            teacher = contextual.LocalModel(Path(tmp), Path(tmp))
            student.teacher = teacher
            # When 150m agrees with the pre-ranked leader (index 0) by 1.7 > 1.5, skip teacher.
            student._query = Mock(return_value=[3.7, 2.0, -1.0])
            teacher._query = Mock(return_value=[1.0, 4.0, -1.0])
            self.assertEqual(student("line", ["a", "b"]), [3.7, 2.0, -1.0])
            teacher._query.assert_not_called()
            # When 150m overrides the pre-ranked leader (index 1) by 1.7 <= 2.0, escalate to teacher.
            student._query = Mock(return_value=[2.0, 3.7, -1.0])
            self.assertEqual(student("other line", ["a", "b"]), [1.35, 3.895, -1.0])
            teacher._query.assert_called_once()




class ClusterShortlistTests(TestCase):
    def test_prioritize_unrepresented_clusters_then_fill_in_order(self):
        pairs = [(dict(id=i, definition=str(i), contextScore=10-i), i) for i in range(10)]
        worker = Mock(side_effect=[[1, 1, 1, -1], None])
        contextual.rank_sentence(worker, pairs, "lead", "They lead us.", "They lead us.",
                                 clusters={0: "a", 2: "b", 3: "b", 5: "a", 7: "c"})
        worker.assert_called_with("They *lead* us.", list("01467893"))
        self.assertEqual([index for _, index in pairs], list(range(10)))


class ParagraphScoringTests(TestCase):
    def test_automatic_paragraph_shortlist_still_expands_on_close_scores(self):
        text = "We walked for an hour. " * 35 + "We deposited money at the bank."
        pairs = [(dict(id=i, definition=str(i), contextScore=10-i), i) for i in range(8)]
        worker = Mock(side_effect=[[1, 1, 0, 0, -1], None])
        contextual.rank_sentence(worker, pairs, "bank", text, text)
        self.assertEqual(worker.call_args_list[0].args,
                         ("We deposited money at the *bank*.", list("0123")))
        self.assertEqual(worker.call_args_list[1].args[1], list("014567"))

    def test_short_target_keeps_neighbouring_evidence(self):
        text = "The money arrived today. " * 35 + "Bank it!"
        self.assertEqual(contextual.marked("bank", text), "The money arrived today. *Bank* it!")
        text = "rain " * 101 + "stopped. Bank it! " + "wind " * 105
        self.assertIn("*Bank* it!", contextual.marked("bank", text))


class InferenceCacheTests(TestCase):
    def test_suspend_preserves_both_caches_until_close(self):
        with TemporaryDirectory() as tmp, LexCore(use_senses=False) as reader:
            reader.suspend_inference()
            with self.assertRaises(ValueError):
                reader.suspend_inference(fallback_only="no")
            model = reader.sense_model = contextual.LocalModel(Path(tmp))
            teacher = model.teacher = contextual.LocalModel(Path(tmp))
            model._query = Mock(return_value=[2., 2., -1.])
            teacher._query = Mock(return_value=[1., 4., -1.])
            primary = model.worker = Mock()
            secondary = teacher.worker = Mock()
            args = ("a sentence", ["a", "b"])
            expected = model(*args)
            reader.suspend_inference(fallback_only=True)
            self.assertIs(model.worker, primary)
            self.assertIsNone(teacher.worker)
            secondary.stdin.close.assert_called_once()
            reader.suspend_inference()
            reader.suspend_inference()
            primary.stdin.close.assert_called_once()
            self.assertIsNone(model.worker)
            self.assertEqual(model(*args), expected)
            model._query.assert_called_once()
            teacher._query.assert_called_once()
            model("another sentence", args[1])
            self.assertEqual(model._query.call_count, 2)
        self.assertFalse(model._scores or teacher._scores)

    def test_preview_defers_only_missing_teacher_scores(self):
        with TemporaryDirectory() as tmp:
            model = contextual.LocalModel(Path(tmp))
            model.teacher = contextual.LocalModel(Path(tmp))
            model._query = Mock(return_value=[2.0, 3.7, -1.0])
            model.teacher._query = Mock(return_value=[1.0, 4.0, -1.0])
            args = ("a private sentence", ["a", "b"])
            preview = contextual.Preview(model)
            self.assertEqual(preview(*args), [2.0, 3.7, -1.0])
            self.assertTrue(preview.pending)
            model.teacher._query.assert_not_called()
            self.assertEqual(model(*args), [1.35, 3.895, -1.0])
            cached = contextual.Preview(model)
            self.assertEqual(cached(*args), [1.35, 3.895, -1.0])
            self.assertFalse(cached.pending)
            model._query.assert_called_once()
            model.teacher._query.assert_called_once()
            model.close()
            self.assertFalse(model._scores or model.teacher._scores)

    def test_progressive_emits_before_first_miss_only_and_returns_blended_scores(self):
        with TemporaryDirectory() as tmp:
            model = contextual.LocalModel(Path(tmp))
            model.teacher = contextual.LocalModel(Path(tmp))
            model._query = Mock(return_value=[2.0, 3.7, -1.0])
            model.teacher._query = Mock(return_value=[4.0, 1.0, -1.0])
            seen = []
            pairs = [({"definition": str(i), "contextScore": 10 - i}, None) for i in range(2)]
            def receive(gloss):
                model.teacher._query.assert_not_called()
                seen.append(gloss)
            live = contextual.Progressive(model, pairs, receive)
            args = ("sentence", ["0", "1"])
            self.assertEqual(live(*args), [3.3, 1.945, -1.0])
            self.assertEqual(live("another", ["1", "0"]), model(*args))
            self.assertEqual(seen, ["1"])
            cached = contextual.Progressive(model, pairs, self.fail)
            self.assertEqual(cached(*args), model(*args))
            self.assertEqual(model.teacher._query.call_count, 2)
            model.close()

    def test_progressive_without_models_uses_one_lookup(self):
        with LexCore(use_senses=False) as reader:
            options = dict(context="The river bank.", span=(10, 14))
            expected = reader.lookup("bank", **options)
            with patch.object(reader, "_lookup", wraps=reader._lookup) as run:
                result = reader.lookup_progressively("bank", on_preview=self.fail, **options)
                run.assert_called_once()
                self.assertEqual(result, expected)
            with self.assertRaises(TypeError):
                reader.lookup_progressively("bank", on_preview=None, **options)

    def test_score_cache_is_bounded_ordered_and_isolated(self):
        with TemporaryDirectory() as tmp:
            model = contextual.LocalModel(Path(tmp))
            model._query = Mock(side_effect=[None, [5, 1, 0], [1, 5, 0]])
            args = ("private", ["a", "b"])
            self.assertIsNone(model(*args))
            model(*args)[0] = 0
            self.assertEqual(model(*args), [5, 1, 0])
            self.assertEqual(model("private", ["b", "a"]), [1, 5, 0])
            self.assertNotIn("private", repr(model._scores))
            model._query = Mock(return_value=[9, 0, 0])
            for i in range(256):
                model(str(i), args[1])
            self.assertEqual(len(model._scores), 256)
            self.assertEqual(model(*args), [9, 0, 0])

    def test_preview_without_model_is_final(self):
        with LexCore(use_senses=False) as engine:
            expected = engine.lookup("bank", context="The river bank.")
            self.assertNotIn("refinementPending", expected)
            self.assertEqual(engine.lookup("bank", context="The river bank.", preview=True),
                             dict(expected, refinementPending=False))
            with self.assertRaises(ValueError):
                engine.lookup("bank", preview="no")
