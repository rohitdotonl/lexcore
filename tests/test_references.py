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

    def test_base_reading_keeps_the_verb_and_sentence(self):
        with LexCore() as reader:
            if not reader.grammar_weights or not reader._vectors():
                self.skipTest("Requires the enriched vector profile")
            sentence = "He broke the glass."
            result = reader.lookup("broke", context=sentence)
            sense = result["groups"][0]["senses"][0]
            self.assertEqual(sense["baseWord"], "break")
            self.assertEqual(sense["baseReading"]["pos"], "verb")
            self.assertIn("fracture", sense["baseReading"]["definition"])
            self.assertEqual(sense["definition"], "simple past of break")
            projected = reader.lookup("broke", context=sentence, fields=["definition"])
            self.assertNotIn("baseReading", projected["groups"][0]["senses"][0])
            for text in ("", "He broke it and broke it again.", "The glass was fragile."):
                entry = reader.lookup("broke", context=text)
                self.assertFalse(any("baseReading" in s for g in entry["groups"] for s in g["senses"]))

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
