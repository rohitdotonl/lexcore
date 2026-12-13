"""Regional spelling pointers must not replace local readings."""
import unittest
from lexcore import LexCore, core
from builders.regional_audit import audit


class RegionalTest(unittest.TestCase):
    def setUp(self):
        self.engine = LexCore()
        self.addCleanup(self.engine.close)
        if self.engine.data_profile != "enriched":
            self.skipTest("Requires regional spelling pointers")

    def test_first_readings(self):
        counts = audit(self.engine)
        self.assertEqual(counts["pairs"], len(core.REGIONAL))
        self.assertEqual(counts["opposite label"], 0)
        self.assertEqual(counts["redirects"], 0)
        self.assertGreaterEqual(counts["both IPA"], 128)

    def test_borrowed_labels_and_distinct_words(self):
        for key, expected in (("colour", "noun"), ("color", "noun"),
                              ("cheque", "noun"), ("check", "verb")):
            self.assertEqual(self.engine.lookup(key)["groups"][0]["pos"], expected)
        sense = self.engine.lookup("realise")["groups"][0]["senses"][0]
        self.assertIn("US", sense["sourceTags"])
        self.assertNotIn("US", sense["tags"])

    def test_preserve_local_senses(self):
        senses = self.engine.lookup("theatre", pos="noun")["groups"][0]["senses"]
        self.assertIn("stage", senses[0]["definition"])
        self.assertTrue(any("cinema" in s["definition"] for s in senses))
        units = self.engine.lookup("liter", pos="noun")["groups"][0]["senses"]
        self.assertIn("cubic", units[0]["definition"])
        self.assertFalse(any("Chilean tree" in s["definition"] for s in units))

    def test_examples_preserve_recorded_spelling(self):
        result = self.engine.lookup("honour", pos="verb")
        forms = self.engine.example_forms(result)[0]
        self.assertIn("honored", forms)
        self.assertEqual(len(forms), len(set(forms)))
        card = self.engine.study("honour", pos="verb")["card"]
        self.assertEqual(card["sense"]["sourceSpelling"], "honor")
        self.assertIn("honored", card["prompt"]["answers"])
        self.assertNotIn("honored", card["prompt"]["text"])

    def test_qualified_pointer_ignores_order_and_abstains_on_ties(self):
        incoming = [({"definition": "Alternative form of example, tropical fruit."}, {})]
        fruit = ({"definition": "A tropical fruit."}, {})
        tree = ({"definition": "A hardwood tree."}, {})
        for variants in ([tree, fruit], [fruit, tree]):
            self.assertEqual(core.qualified_readings(incoming, variants, "example"), [fruit])
        self.assertFalse(core.qualified_readings(incoming, [fruit, fruit], "example"))
