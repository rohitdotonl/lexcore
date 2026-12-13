"""Every locally written sentence must attach to its intended reading."""
import re
import unittest
from unittest.mock import patch

from lexcore import LexCore
from lexcore.study_examples import PRACTICE


class PracticeTest(unittest.TestCase):
    def test_all_sentences(self):
        seen = set()
        with LexCore() as engine:
            if engine.data_profile != "enriched":
                self.skipTest("Requires enriched senses")
            for sid, (word, lines) in PRACTICE.items():
                with self.subTest(word=word):
                    card = engine.study(word, sense_id=sid)["card"]
                    self.assertIsNotNone(card)
                    sense = card["sense"]
                    self.assertEqual(sense["examples"], list(lines))
                    self.assertEqual(len(lines), 3)
                    for text in lines:
                        self.assertNotIn(text, seen)
                        seen.add(text)
                        self.assertEqual(sense["exampleSources"][text], "lexcore-ai")
                        self.assertEqual(len(re.findall(r"\b" + re.escape(word) + r"\b", text, re.I)), 1)
                        self.assertTrue(text[0].isupper() and text.endswith((".", "?", "!")))
                        self.assertTrue(4 <= len(text.split()) <= 26 and len(text) <= 160)
                    self.assertEqual(card["patterns"], [])
                    prompt = card["prompt"]
                    self.assertEqual(prompt["source"], "lexcore-ai")
                    self.assertEqual(prompt["text"].replace("____", prompt["answers"][0]), lines[0])

    def test_practice_examples_never_vote_in_ranking(self):
        with LexCore() as engine:
            if engine.data_profile != "enriched":
                self.skipTest("Requires enriched senses")
            sentence = "Could you draft a reply before lunch?"
            def ranking():
                entry = engine.lookup("draft", context=sentence, example_limit=0)
                return [(s["id"], s["contextScore"]) for g in entry["groups"] for s in g["senses"]]
            before = ranking()
            with patch.dict(PRACTICE, clear=True):
                self.assertEqual(before, ranking())
