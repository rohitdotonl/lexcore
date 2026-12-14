import unittest
from unittest.mock import patch

from lexcore import LexCore, core, defaults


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
            defaults.prefer_plural("sample", source, [("noun", pairs)], core.LOW_PRIORITY)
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
            with patch.object(defaults, "prefer_plural", side_effect=AssertionError):
                reader.lookup("belonging")
                reader.lookup("belongings", exact=True)
                reader.lookup("belongings", context="We took our belongings home.")
                reader.lookup("minutes")
