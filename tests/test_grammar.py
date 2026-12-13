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

    def test_selected_definition_cannot_be_overridden(self):
        with LexCore() as engine:
            result = engine.lookup("bank")
            target = result["groups"][-1]["senses"][0]
            with patch("lexcore.core.adjustments", return_value={result["groups"][-1]["pos"]: -8}):
                match = engine.lookup("bank", context=target["definition"])
            self.assertEqual(target["id"], match["groups"][0]["senses"][0]["id"])
