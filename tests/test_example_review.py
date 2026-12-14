"""Check every reviewed placement against both sides of the installed dictionary."""
import unittest
from unittest.mock import patch

from lexcore import LexCore, example_review, identifier
from lexcore.reviewed_links import UNLINKED_GLOSSES


def readings(reader, word, pos):
    result = reader.lookup(word, exact=True, pos=pos, example_limit=None)
    return {s["id"]: s for g in result["groups"] for s in g["senses"]}


class ExampleReview(unittest.TestCase):
    def test_all_source_and_destination_ids(self):
        seen = set()
        with LexCore() as reader:
            if reader.data_profile != "enriched":
                self.skipTest("Needs the enriched dictionary")
            for (word, pos), rows in example_review.LINKS.items():
                with self.subTest(word=word, pos=pos):
                    with patch.dict(example_review.LINKS, clear=True):
                        before = readings(reader, word, pos)
                    after = readings(reader, word, pos)
                    self.assertEqual(set(before), set(after))
                    for origin, old, digest, new in rows:
                        matches = [line for line in before[old]["examples"] if identifier(line) == digest]
                        self.assertEqual(len(matches), 1)
                        line = matches[0]
                        self.assertEqual(before[old]["exampleSources"][line], origin)
                        self.assertNotIn(line, after[old]["examples"])
                        self.assertNotIn(line, after[old]["exampleSources"])
                        if new:
                            self.assertIn(line, after[new]["examples"])
                            self.assertIn(line, after[new]["exampleSources"])
                        gloss = before[old].get("learnerDefinition")
                        if gloss and (old, identifier(gloss)) in UNLINKED_GLOSSES:
                            self.assertNotEqual(after[old].get("learnerDefinition"), gloss)
                            self.assertNotEqual(after[old].get("summary"), gloss)
                            seen.add((old, identifier(gloss)))
        self.assertEqual(seen, UNLINKED_GLOSSES)

    def test_unknown_word_does_nothing(self):
        example_review.apply("unlisted", "verb", [({}, None)])

    def test_match_requires_the_reviewed_provider_and_preserves_existing_credits(self):
        line = "The bank opens after breakfast."
        left = dict(definition="First.", examples=[line], exampleSources={line: "simple"})
        right = dict(definition="Second.", examples=[line], exampleSources={line: "wiktionary"})
        rule = ("wn", identifier("bank", "noun", "first"), identifier(line),
                identifier("bank", "noun", "second"))
        pairs = [(left, None), (right, None)]
        with patch.dict(example_review.LINKS, {("bank", "noun"): [rule]}):
            example_review.apply("bank", "noun", pairs)
            self.assertEqual(left["examples"], [line])
            left["exampleSources"][line] = "wn"
            example_review.apply("bank", "noun", pairs)
            self.assertEqual(left["examples"], [])
            self.assertEqual(right["examples"], [line])
            self.assertEqual(right["exampleSources"][line], "wiktionary")
