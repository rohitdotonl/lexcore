import unittest
from unittest.mock import patch

from lexcore import LexCore, core, plurals


class PluralChoices(unittest.TestCase):
    def test_only_unqualified_plural_links_and_clear_count_nouns(self):
        def promoted(extra=(), label=("countable",), intervening=None):
            source = [{"pos": "noun", "commonLemmas": ["sample"],
                       "senses": [{"tags": ["form-of", "plural", *extra], "definition": "plural of sample"}]}]
            first = ({"tags": ["uncountable"]}, None)
            candidate = ({"tags": list(label)}, None)
            pairs = [first, candidate]
            if intervening is not None:
                pairs.insert(1, ({"tags": list(intervening)}, None))
            plurals.prefer_plural("sample", source, [("noun", pairs)], core.LOW_PRIORITY)
            return pairs[0] is candidate

        self.assertTrue(promoted())
        self.assertTrue(promoted(intervening=["uncountable"]))
        self.assertFalse(promoted(extra=["obsolete"]))
        self.assertFalse(promoted(intervening=[]))
        self.assertFalse(promoted(intervening=["countable", "uncountable"]))
        for tag in ("uncountable", "rare", "slang", "offensive", "proscribed"):
            self.assertFalse(promoted(label=["countable", tag]))

    def test_lookup_and_card_agree_without_changing_single_word_or_context(self):
        with LexCore() as reader:
            if reader.data_profile != "enriched":
                self.skipTest("Requires enriched plural annotations")
            for word, fragment in (("belongings", "owned"), ("buildings", "structure"), ("videos", "recording")):
                result = reader.lookup(word)
                sense = result["groups"][0]["senses"][0]
                self.assertIn(fragment, sense["definition"].lower())
                self.assertEqual(reader.study(word)["card"]["sense"]["id"], sense["id"])
            with patch.object(plurals, "prefer_plural", side_effect=AssertionError):
                reader.lookup("belonging")
                reader.lookup("belongings", exact=True)
                reader.lookup("belongings", context="We took our belongings home.")
                reader.lookup("minutes")

    def test_context_needs_confirmed_plural_and_close_scores(self):
        def choose(surface="samples", gap=8, other=(), first=(), marker="plural"):
            a = {"tags": ["uncountable", *first], "contextScore": 20}
            b = {"tags": ["countable", *other], "contextScore": 20 - gap}
            pairs = [(a, None), (b, None)]
            rows = [{"pos": "noun", "commonLemmas": ["sample"], "senses": [
                {"definition": "plural of sample", "tags": ["form-of", marker]}]}]
            with patch.object(core, "entry_rows", return_value=[]), patch.object(
                    core, "decoded_entries", return_value=rows):
                plurals.refine(None, "sample", "We took " + surface, "We took sample",
                                        pairs, core.LOW_PRIORITY)
            return pairs[0][0] is b

        self.assertTrue(choose())
        self.assertFalse(choose("sample"))
        self.assertFalse(choose(marker="singular"))
        self.assertFalse(choose(gap=12))
        self.assertFalse(choose(first=["plural"]))
        self.assertFalse(choose(other=["uncountable"]))
        self.assertFalse(choose(other=["rare"]))

    def test_verb_and_singular_noun_stay_intact(self):
        with LexCore() as reader:
            if not reader.sense_model or reader.data_profile != "enriched":
                self.skipTest("Requires the full sentence model")
            for word, line, pos in (("records", "She records music in the studio.", "verb"),
                                    ("news", "This news surprised the children.", "noun")):
                with patch.object(plurals, "refine", lambda *args: None):
                    before = reader.lookup(word, context=line)
                current = reader.lookup(word, context=line)
                self.assertEqual(current["groups"][0]["pos"], pos)
                self.assertEqual(current["groups"], before["groups"])
