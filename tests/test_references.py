import unittest

from lexcore import LexCore, vocabulary


class ReferenceTests(unittest.TestCase):
    def test_ambiguous_target_needs_unique_reverse_evidence(self):
        first = {"synonyms": []}
        other = {"synonyms": ["Bike"]}
        self.assertIs(vocabulary.referenced_reading("bike", [first, other]), other)
        self.assertIsNone(vocabulary.referenced_reading("bike", [first, first]))
        self.assertIsNone(vocabulary.referenced_reading("bike", [other, other]))
        self.assertIs(vocabulary.referenced_reading("bike", [first]), first)

    def test_qualified_text_is_not_an_unqualified_link(self):
        for line in (
            "Ellipsis of web browser, especially on mobile.",
            "Not a clipping of a word.",
            "Clipping of examination; a school test.",
            "Abbreviation of A. Another sense.",
        ):
            self.assertIsNone(vocabulary.SHORT_FORM.fullmatch(line))

    def test_preserve_short_form_and_exact_reading(self):
        with LexCore() as reader:
            if reader.data_profile != "enriched":
                self.skipTest("Requires Wiktionary forms")
            for word, target in (
                ("browser", "web browser"),
                ("bike", "bicycle"),
                ("ad", "advertisement"),
            ):
                result = reader.lookup(word)
                sense = next(
                    s
                    for s in result["groups"][0]["senses"]
                    if s.get("reference", {}).get("word") == target
                )
                self.assertIn(target, sense["definition"])
                reference = sense["reference"]
                linked = reader.study(target, sense_id=reference["id"])["card"]["sense"]
                self.assertEqual(linked["definition"], reference["definition"])
                self.assertEqual(linked["source"], reference["source"])
                self.assertNotEqual(sense["id"], reference["id"])
            self.assertNotIn("reference", reader.lookup("math")["groups"][0]["senses"][0])
