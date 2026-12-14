"""Regression checks for reader material, projections and valid rare spellings."""

import re
import unittest
from unittest.mock import patch

from lexcore import LexCore
from lexcore.reader_examples import ADDITIONS
from lexcore.study_examples import PRACTICE
from lexcore.study_prompts import PROMPTS


class ReaderMaterialTest(unittest.TestCase):
    def setUp(self):
        self.reader = LexCore(use_senses=False)
        self.addCleanup(self.reader.close)

    def enriched(self):
        if self.reader.data_profile != "enriched":
            self.skipTest("Needs the enriched source readings")

    def test_no_example_processing_for_definitions(self):
        with patch("lexcore.vocabulary.focus_examples", side_effect=AssertionError):
            for fields, limit in ((["definition"], None), (None, 0)):
                result = self.reader.lookup("bank", fields=fields, example_limit=limit)
                sense = result["groups"][0]["senses"][0]
                self.assertTrue(sense["definition"])
                self.assertFalse(sense.get("examples"))
                self.assertFalse(sense.get("exampleSources"))

    def test_additions_match_one_reading_and_preserve_sources(self):
        self.enriched()
        seen = set()
        self.assertFalse(PRACTICE.keys() & ADDITIONS.keys())
        for sid, (word, lines) in ADDITIONS.items():
            with self.subTest(word=word):
                result = self.reader.lookup(word, example_limit=None)
                senses = [s for g in result["groups"] for s in g["senses"]]
                sense, = [s for s in senses if s["id"] == sid]
                forms = self.reader.example_forms(result)[0]
                for line in lines:
                    self.assertNotIn(line.casefold(), seen)
                    seen.add(line.casefold())
                    self.assertNotEqual(line, PROMPTS.get(sid, (None, None))[1])
                    self.assertEqual(sense["exampleSources"][line], "lexcore-ai")
                    self.assertEqual(sum(s["examples"].count(line) for s in senses), 1)
                    self.assertTrue(set(re.findall(r"[a-z'-]+", line.lower())).intersection(forms))
                    self.assertTrue(4 <= len(line.split()) <= 26 and len(line) <= 160)
                    self.assertRegex(line, r"^[A-Z].*[.!?]$")

    def test_alternate_prompts_keep_answers_and_sources(self):
        self.enriched()
        for word in ("regress", "nerves", "mango", "browser", "counter", "telescope"):
            card = self.reader.study(word)["card"]
            prompts = card["prompts"]
            self.assertEqual(card["prompt"], prompts[0])
            self.assertTrue(2 <= len(prompts) <= 3)
            self.assertEqual(len({p["sentence"] for p in prompts}), len(prompts))
            for question in prompts:
                restored = question["text"]
                for answer in question["answers"]:
                    restored = restored.replace("____", answer, 1)
                self.assertEqual(restored, question["sentence"])
                if question["source"] == "lexcore-ai":
                    self.assertNotIn(restored, [p["example"] for p in card["patterns"]])
        mango = self.reader.lookup("mango", example_limit=None)["groups"][0]["senses"]
        self.assertIn("Fruit", mango[0]["definition"])
        tree = next(s for s in mango if "Mangifera indica" in s["definition"])
        self.assertIn("The mango outside our kitchen window finally bore fruit.", tree["examples"])

    def test_preserve_valid_rare_match(self):
        self.enriched()
        result = self.reader.lookup("padle")
        self.assertEqual(result["key"], "padle")
        self.assertEqual(result["match"], "exact")
        self.assertIn("paddle", result["suggestions"])
        self.assertTrue(result["parts"]["paddle"])
        self.assertNotIn("suggestions", self.reader.lookup("padle", exact=True))
        self.assertNotIn("suggestions", self.reader.lookup("padle", context="a padle"))

    def test_pairs_and_regional_forms(self):
        self.enriched()
        self.assertEqual(self.reader.study("remember")["card"]["confused"]["word"], "remind")
        for uk, us in (("colourful", "colorful"), ("vapour", "vapor"), ("pyjamas", "pajamas")):
            for source, partner in ((uk, us), (us, uk)):
                entry = self.reader.lookup(source)
                self.assertEqual(entry["variant"], partner)
                self.assertTrue(all(r["ipa"] for r in entry["regions"]))
