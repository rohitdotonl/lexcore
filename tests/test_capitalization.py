"""Names and ordinary meanings share a library key, not grammatical details."""
import unittest

from lexcore import LexCore


class CapitalizationTest(unittest.TestCase):
    def setUp(self):
        self.reader = LexCore()
        self.addCleanup(self.reader.close)
        if self.reader.data_profile != "enriched":
            self.skipTest("Needs case-specific source entries")

    def test_calendar_names_and_common_words(self):
        for word, ordinal, pos in (("March", "third", "verb"), ("May", "fifth", "verb"),
                                   ("June", "sixth", "verb"), ("August", "eighth", "adj")):
            with self.subTest(word=word):
                result = self.reader.lookup(word)
                first, *others = result["groups"]
                self.assertEqual((result["word"], result["key"]), (word, word.lower()))
                self.assertEqual(first["pos"], "name")
                self.assertIn(ordinal + " month", first["senses"][0]["definition"])
                self.assertTrue(all(g["spelling"] == word.lower() for g in others))
                self.assertEqual(self.reader.lookup(word.lower())["groups"][0]["pos"], pos)
                self.assertEqual(self.reader.lookup(word, pos=pos)["groups"][0]["pos"], pos)

    def test_initial_capital_does_not_force_a_name(self):
        for word in ("Apple", "Book"):
            self.assertEqual(self.reader.lookup(word)["groups"][0]["pos"], "noun")
        for word, question in (("May", "May I help you?"), ("Can", "Can we stay here?")):
            self.assertEqual(self.reader.lookup(word, context=question)["groups"][0]["pos"], "verb")
        self.assertEqual(self.reader.lookup("may", context="We depart in May.")["word"], "May")

    def test_explicit_name_and_study(self):
        group = self.reader.lookup("java", pos="name")["groups"][0]
        self.assertEqual(group["spelling"], "Java")
        card = self.reader.study(group["spelling"], sense_id=group["senses"][0]["id"])["card"]
        self.assertEqual((card["word"], card["pos"]), ("Java", "name"))
        for field in ("family", "combinations", "inflections"):
            self.assertFalse(card[field])

    def test_context_uses_capitalized_word_in_sentence(self):
        if len(self.reader.syntax_model or ()) != 3:
            self.skipTest("Needs upgraded syntax")
        result = self.reader.lookup("turkey", context="We went to Turkey on holiday.")
        self.assertEqual(result["word"], "Turkey")
        self.assertIn("country", result["groups"][0]["senses"][0]["definition"])
        self.assertEqual(self.reader.lookup("turkey", context="They cooked a turkey.")["word"], "turkey")

    def test_language_names_and_capitalised_suggestions(self):
        for word in ("English", "French", "Spanish", "German", "Greek", "Dutch", "Welsh", "Polish", "Arabic"):
            with self.subTest(word=word):
                result = self.reader.lookup(word)
                self.assertEqual(result["word"], word)
                self.assertIn("language", result["groups"][0]["senses"][0]["definition"])
                suggestions = self.reader.suggest(word)
                self.assertIn(word, suggestions["suggestions"])
                self.assertIn(result["groups"][0]["pos"], suggestions["parts"][word])
        self.assertIn("polish", self.reader.suggest("polish")["suggestions"])
        self.assertIn("Britain", self.reader.lookup("British")["groups"][0]["senses"][0]["definition"])
        self.assertIn("India", self.reader.lookup("Indian")["groups"][0]["senses"][0]["definition"])

    def test_language_ipa_and_card_are_distinct_from_common_word(self):
        spoken = self.reader.lookup("polish", context="She speaks Polish.")
        self.assertEqual(spoken["groups"][0]["pos"], "noun")
        self.assertEqual(self.reader.lookup("polish", context="We tried Polish food.")["groups"][0]["pos"], "adj")
        common = self.reader.lookup("Polish", context="Polish the silver before dinner.")
        self.assertEqual(common["groups"][0]["pos"], "verb")
        self.assertEqual([row["region"] for row in spoken["regions"]], ["UK", "US"])
        for a, b in zip(spoken["regions"], common["regions"], strict=True):
            self.assertTrue(a["ipa"] and b["ipa"])
            self.assertNotEqual(a["ipa"], b["ipa"])
        card = self.reader.study("Polish")["card"]
        self.assertEqual(card["word"], "Polish")
        self.assertEqual(card["inflections"], [])

    def test_subject_of_study_or_modifier(self):
        for word in ("French", "Polish", "Hindi", "English"):
            with self.subTest(word=word):
                spoken = self.reader.lookup(word, context=f"They speak {word} at home.")["groups"][0]
                self.assertIn("language", spoken["senses"][0]["definition"])
                self.assertNotIn("obsolete", spoken["senses"][0]["tags"])
                category = self.reader.lookup(word, context=f"We studied {word} literature.")["groups"][0]
                self.assertEqual(category["pos"], "adj")
