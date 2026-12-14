"""Every locally written sentence must attach to its intended reading."""
import re
import unittest
from unittest.mock import patch

from lexcore import LexCore
from lexcore.study_examples import PRACTICE
from lexcore.study_prompts import PROMPTS


class PracticeTest(unittest.TestCase):
    def test_prompt_only_sentences_preserve_the_entry(self):
        with LexCore() as engine:
            if engine.data_profile != "enriched":
                self.skipTest("Requires enriched senses")
            seen = set()
            for sid, (word, line) in PROMPTS.items():
                with self.subTest(word=word):
                    card = engine.study(word, sense_id=sid)["card"]
                    self.assertTrue(card["sense"]["examples"])
                    self.assertNotIn(line, card["sense"]["examples"])
                    self.assertNotIn(line, [item["example"] for item in card["patterns"]])
                    self.assertNotIn(line, seen)
                    seen.add(line)
                    self.assertTrue(4 <= len(line.split()) <= 26 and len(line) <= 160)
                    self.assertTrue(line[0].isupper() and line.endswith((".", "!", "?")))
                    prompt = card["prompt"]
                    self.assertEqual(prompt["source"], "lexcore-ai")
                    self.assertEqual(prompt["sentence"], line)
                    self.assertEqual(prompt["answers"][0].casefold(), word)
                    self.assertEqual(prompt["text"].replace("____", prompt["answers"][0]), line)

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
