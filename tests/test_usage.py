import unittest

from lexcore import LexCore, usage


class UsageTests(unittest.TestCase):
    def test_both_constructions(self):
        for tags, label, _ in usage.BOTH:
            for order in (tags, tags[::-1]):
                self.assertEqual(usage.labels(order), [label])
                self.assertEqual(len(usage.guidance(order)), 1)
        self.assertEqual(
            usage.guidance(["ambitransitive"])[0]["explanation"],
            usage.guidance(["transitive", "intransitive"])[0]["explanation"],
        )

    def test_scope_and_unknown_tags(self):
        self.assertEqual(usage.labels(["uncountable", "usually"]), ["usually uncountable"])
        tags = ["UK", "rare", "sometimes", "transitive"]
        self.assertEqual(usage.labels(tags), tags)
        self.assertEqual(len(usage.guidance(tags)), 2)
        self.assertEqual(usage.labels(["archaic", "unknown"]), ["archaic", "unknown"])
        self.assertEqual(usage.labels([]), [])

    def test_lookup_fields_and_study_card(self):
        with LexCore() as reader:
            if reader.data_profile != "enriched":
                self.skipTest("Requires enriched tags")
            for word, label in (
                ("paper", "countable or uncountable"),
                ("eat", "transitive or intransitive"),
                ("read", "transitive or intransitive"),
            ):
                card = reader.study(word)["card"]
                self.assertIn(label, card["sense"]["usageLabels"])
                self.assertEqual(len(card["grammar"]), 1)
                sense = reader.lookup(word, fields=["usageLabels"])["groups"][0]["senses"][0]
                self.assertEqual(set(sense), {"id", "usageLabels"})
                self.assertIn(label, sense["usageLabels"])
            self.assertEqual(
                set(reader.lookup("paper")["groups"][0]["senses"][0]["tags"]),
                {"countable", "uncountable"},
            )
