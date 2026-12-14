import re
import unittest

from lexcore import LexCore, core
from lexcore.examples import EXAMPLES, READING_EXAMPLES


class ReadingExamplesTest(unittest.TestCase):
    def test_display_preferences_preserve_evidence(self):
        clean = "We walked home together after the show."
        for other in (
            "We walked home in 1789 after the show.",
            "Ye walked home together after the show.",
            "He knoweth the way to walk home.",
            "We walked / beneath the evening sky.",
            "We walked (slowly) along the road (again).",
            "We walked HOME together after the show.",
            "we walked home together after the show",
            "We walked home.",
        ):
            with self.subTest(other=other):
                sense = dict(examples=[other, clean], exampleSources={
                    other: "wiktionary", clean: "wiktionary"})
                self.assertEqual(core.reading_examples(sense), [clean, other])
                self.assertEqual(sense["examples"], [other, clean])
        dated = "We met in 1800 at the inn."
        sources = {dated: "wiktionary"}
        self.assertFalse(core.example_quality(dated, sources)[0])
        self.assertTrue(core.example_quality(dated, sources, display=True)[0])

    def test_reading_sentences(self):
        seen = set()
        for key, lines in EXAMPLES.items():
            for line in lines:
                normalized = line.casefold().rstrip(".!?")
                self.assertNotIn(normalized, seen)
                seen.add(normalized)
                if key in READING_EXAMPLES:
                    self.assertTrue(8 <= len(line.split()) <= 16, line)
                    self.assertRegex(line, r"^[A-Z].*[.!?]$")
                    self.assertRegex(line.casefold(), rf"\b{re.escape(key[0])}\b")
                    self.assertIsNone(core.LESS_READABLE.search(line), line)

    def test_unique_first_reading_attachment(self):
        with LexCore() as engine:
            if engine.data_profile != "enriched":
                self.skipTest("Targets use enriched glosses")
            for (word, fragment), lines in READING_EXAMPLES.items():
                with self.subTest(word=word):
                    result = engine.lookup(word, example_limit=None)
                    senses = [s for g in result["groups"] for s in g["senses"]]
                    first = senses[0]
                    self.assertEqual([s for s in senses if fragment in s["definition"]], [first])
                    self.assertEqual(first["examples"][0], lines[0])
                    for line in lines:
                        self.assertEqual(first["exampleSources"][line], "editorial")
                        self.assertEqual(sum(s["examples"].count(line) for s in senses), 1)
