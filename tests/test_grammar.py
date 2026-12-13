"""Checks for local training, safe fallback and disjoint evaluation."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from builders import grammar as trainer
from builders.grammar_audit import reserved
from lexcore import LexCore, grammar


class GrammarTest(unittest.TestCase):
    def test_word_is_hidden(self):
        hint = {"we": "pron", "the": "article"}.get
        self.assertEqual(grammar.features("book", "We book the room.", hint),
                         grammar.features("reserve", "We reserve the room.", hint))
        self.assertFalse(grammar.features("book", "A book", hint))
        self.assertFalse(grammar.features("book", "Book a book.", hint))
        self.assertFalse(grammar.features("book", "They booked the room.", hint))

    def test_fallback_and_validation(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "grammar.json"
            self.assertEqual(grammar.load(path, "ok"), {})
            for rows in ([], {"key": [1]}, {"key": [1, 2, 3, float("nan")]},
                         {"key": [0, 0, 0, "n"]}):
                path.write_text(json.dumps([grammar.VERSION, "ok", rows]))
                self.assertEqual(grammar.load(path, "ok"), {})
            path.write_text("{")
            self.assertEqual(grammar.load(path, "ok"), {})
            weights = {"lwe": [0, 1, 0, 0]}
            path.write_text(json.dumps([grammar.VERSION, "ok", weights]))
            self.assertEqual(grammar.load(path, "ok"), weights)
            self.assertEqual(grammar.load(path, "changed"), {})

    def test_training_excludes_reserved_and_rare_signals(self):
        rows = ([(2, "book", "verb", "We book the table.")] * 40 +
                [(0, "pass", "noun", "My pass is missing.")] * 50 +
                [(1, "book", "noun", "My book is missing.")] * 50 +
                [(4, "run", "verb", "They run all day.")])
        with LexCore() as engine, patch.object(trainer, "samples", return_value=rows):
            weights = trainer.fit(engine)
            self.assertIn("lwe", weights)
            self.assertNotIn("lmy", weights)
            self.assertNotIn("lthey", weights)
            scores = grammar.adjustments(engine.db, weights, "drive", "We drive the car.",
                                         {"noun", "verb"})
            self.assertGreater(scores["verb"], scores["noun"])
            self.assertGreaterEqual(scores["noun"], -8)
            self.assertEqual(weights, trainer.fit(engine))

    def test_reserved_sentences_exclude_duplicates(self):
        rows = [(0, "play", "noun", "We saw a play."),
                (0, "tip", "noun", "Leave a tip."),
                (0, "tip", "verb", "Leave a tip."),
                (0, "lead", "noun", "They took the lead."),
                (3, "saw", "verb", "we saw a play.")]
        self.assertEqual(list(reserved(rows)), [("lead", "noun", "They took the lead.")])

    def test_second_reserved_bucket_is_disjoint(self):
        rows = [(0, "bank", "noun", "At the bank."),
                (1, "book", "verb", "Please book a room.")]
        self.assertEqual(list(reserved(rows, bucket=1)), [rows[1][1:]])
        with self.assertRaises(ValueError):
            list(reserved(rows, bucket=2))

    def test_selected_definition_cannot_be_overridden(self):
        with LexCore() as engine:
            result = engine.lookup("bank")
            target = result["groups"][-1]["senses"][0]
            with patch("lexcore.core.adjustments", return_value={result["groups"][-1]["pos"]: -8}):
                match = engine.lookup("bank", context=target["definition"])
            self.assertEqual(target["id"], match["groups"][0]["senses"][0]["id"])


class SentenceFormsTest(unittest.TestCase):
    def test_one_attested_form_only(self):
        from lexcore.core import sentence_form
        with LexCore() as engine:
            def anchor(line):
                return sentence_form(engine.db, "go", line)

            self.assertEqual(anchor("He went home."), "He go home.")
            for text in ("Went home.", "He went and went.", "Go where I went.",
                         "They walked home.", "They gozxed home.", "We wentworth home."):
                self.assertEqual(anchor(text), text)

    def test_attested_does_not_imply_standard(self):
        with LexCore() as engine:
            if engine.data_profile != "enriched":
                self.skipTest("Requires Wiktionary usage labels")
            result = engine.lookup("goed", exact=True, context="He goed home.")
            self.assertIn("nonstandard", result["groups"][0]["senses"][0]["tags"])

    def test_explicit_form_link(self):
        from lexcore.vocabulary import form_reference
        with LexCore() as engine:
            if engine.data_profile != "enriched":
                self.skipTest("Requires Wiktionary form glosses")
            sentence = "He broke the glass."
            result = engine.lookup("broke", context=sentence, exact=True, pos="verb")
            sense = next(s for s in result["groups"][0]["senses"] if s.get("baseWord"))
            self.assertEqual(sense["baseWord"], "break")
            self.assertEqual(sense["definition"], "simple past of break")
            self.assertEqual(result["key"], "broke")
            for changes in (dict(tags=["nonstandard"]), dict(definition="simple past of play"),
                            dict(definition="simple past of break (regional)"), dict(inflection=False)):
                self.assertIsNone(form_reference(engine.db, "broke", "verb", sense | changes))

    def test_inflection_in_context(self):
        with LexCore() as engine:
            if not engine.grammar_weights or not engine._vectors():
                self.skipTest("Requires enriched data with local vectors")
            for word, sentence, fragment in (
                ("book", "They booked a table for dinner.", "reserve"),
                ("break", "He broke the glass.", "fracture"),
            ):
                with self.subTest(word=word):
                    group = engine.lookup(word, context=sentence)["groups"][0]
                    self.assertEqual(group["pos"], "verb")
                    self.assertIn(fragment, group["senses"][0]["definition"])


class RankAuditTest(unittest.TestCase):
    def test_only_the_selected_category_counts(self):
        from builders.rank_audit import classify
        group = dict(pos="verb", senses=[
            dict(id="a", contextScore=4.001), dict(id="b", contextScore=2.001),
            dict(id="c", contextScore=0)])
        other = dict(pos="noun", senses=[dict(id="d", contextScore=15)])
        self.assertEqual(classify([group, other], "b", "verb"), ("2 to under 5", 2))
        self.assertEqual(classify([group, other], "d", "noun"), ("2 to under 5", None))
        self.assertEqual(classify([other], "d", "noun"), ("one reading", 1))
        self.assertEqual(classify([], "a", "verb"), ("missing", None))
        group["senses"][0]["contextScore"] = 2.001
        self.assertEqual(classify([group], "c", "verb"), ("tie", 3))


class DefinitionTest(unittest.TestCase):
    def test_glosses_only_compete_within_a_part_of_speech(self):
        from lexcore.semantic import Vectors
        model = Vectors.__new__(Vectors)
        model.sentence_ranking = True
        model.embed = lambda text, word: (1., 0.) if "river" in text else (0., 1.)

        def entry(definition, score):
            return ({"definition": definition, "contextScore": score}, None)

        groups = [("noun", [entry("cash", 2), entry("river shore", 1)]),
                  ("verb", [entry("turn", 14), entry("river", 1)])]
        for line in ("river bank", "a bank by a river bank", "by the river"):
            model.refine_definitions(groups, "bank", line)
            self.assertEqual(groups[0][1][0][0]["definition"], "cash")
        model.refine_definitions(groups, "bank", "a bank by the river")
        self.assertEqual([pos for pos, _ in groups], ["noun", "verb"])
        self.assertEqual(groups[0][1][0][0]["definition"], "river shore")
        self.assertEqual(groups[1][1][0][0]["definition"], "turn")


class UsageTest(unittest.TestCase):
    def rank(self, line, pos, word, labels, scores):
        senses = [({"tags": tags, "contextScore": score, "index": index}, None)
                  for index, (tags, score) in enumerate(zip(labels, scores, strict=True))]
        groups = [("adj", []), (pos, senses)]
        grammar.refine_usage(groups, word, line)
        self.assertEqual(groups[0][0], "adj")
        return [sense["index"] for sense, _ in senses]

    def test_object_and_countability(self):
        labels = [["intransitive"], ["transitive"]]
        self.assertEqual(self.rank("I open the gate.", "verb", "open", labels, [2, 1]), [1, 0])
        self.assertEqual(self.rank("The gates open.", "verb", "open", labels, [1, 2]), [0, 1])
        labels = [["countable"], ["uncountable"]]
        self.assertEqual(self.rank("We need more paper.", "noun", "paper", labels, [2, 1]), [1, 0])
        self.assertEqual(self.rank("She wrote a paper.", "noun", "paper", labels, [1, 2]), [0, 1])

    def test_ambiguous_or_stronger_evidence(self):
        labels = [["transitive"], ["intransitive"]]
        for line in ("We open.", "They open it when gates open.", "It will be open."):
            self.assertEqual(self.rank(line, "verb", "open", labels, [2, 1]), [0, 1])
        self.assertEqual(self.rank("The gates open.", "verb", "open", labels, [9, 1]), [0, 1])
        self.assertEqual(self.rank("The gates open.", "verb", "open",
                                   [labels[0], [], ["transitive", "intransitive"]], [2, 1, 0]), [0, 1, 2])
