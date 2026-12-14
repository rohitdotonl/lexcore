from unittest import TestCase

from lexcore import LexCore
from lexcore.comparison import select


class ComparisonTests(TestCase):
    def setUp(self):
        self.source = {"definition": "Moving with great speed.", "synonyms": ["fast"]}
        self.other = {"definition": "Moving at high speed.", "synonyms": ["quick"], "tags": []}

    def choose(self, *readings):
        return select("quick", self.source, "fast", readings)

    def test_tie_and_contraindications(self):
        self.assertIs(self.choose(self.other), self.other)
        self.assertIsNone(self.choose(self.other, self.other | {"definition": "High speed moving."}))
        for extra in [
            {"tags": ["archaic"]},
            {"tags": ["obsolete"]},
            {"inflection": True},
            {"antonyms": ["quick"]},
            {"definition": self.source["definition"]},
        ]:
            self.assertIsNone(self.choose(self.other | extra))

    def test_generic_overlap_is_insufficient(self):
        self.source["definition"] = "Lacking strength and inclined to faint."
        self.assertIsNone(
            self.choose(self.other | {"definition": "Lacking gravity and inclined to joke."})
        )

    def test_comparison_opens_exact_definition(self):
        with LexCore() as reader:
            if reader.data_profile != "enriched":
                self.skipTest("Requires enriched comparisons")
            card = reader.study("costly")["card"]
            target = next(x for x in card["alternatives"] if x["word"] == "dear")
            result = reader.lookup(target["word"])
            matching = [s for g in result["groups"] for s in g["senses"] if s["id"] == target["senseId"]]
            self.assertEqual(len(matching), 1)
            self.assertEqual(matching[0]["definition"], target["definition"])
            self.assertIn("price", target["definition"])
            self.assertIn("UK", target["usageLabels"])

    def test_reject_register_variants_and_empty_cross_references(self):
        for changes in ({"tags": ["rare"]}, {"tags": ["offensive"]},
                        {"baseWord": "quick"}, {"definition": "Quick."}):
            self.assertIsNone(self.choose(self.other | changes))

    def test_card_rank_and_schema(self):
        with LexCore(use_senses=False) as reader:
            if reader.data_profile != "enriched":
                self.skipTest("Requires enriched comparisons")
            for word, expected, excluded in (
                ("optional", "elective", "facultative"),
                ("craving", "hunger", "appetency"),
                ("deceive", "lead astray", "jiff"),
                ("diarrhea", "looseness of the bowels", "diarrhoea"),
            ):
                with self.subTest(word=word):
                    choices = reader.study(word)["card"]["alternatives"]
                    self.assertIn(expected, [x["word"] for x in choices])
                    self.assertNotIn(excluded, [x["word"] for x in choices])
                    self.assertLessEqual(len(choices), 3)
                    for choice in choices:
                        self.assertEqual(set(choice), {"word", "senseId", "definition", "tags",
                                                       "usageLabels", "examples", "exampleSources", "source"})
            choices = reader.study("derelict")["card"]["alternatives"]
            self.assertFalse({"desert", "deserted"} <= {x["word"] for x in choices})
