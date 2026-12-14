"""Reading choices must preserve sense identity, credits and explicit requests."""

from unittest import TestCase
from unittest.mock import patch

from lexcore import LexCore, defaults


class FirstReadingTest(TestCase):
    def setUp(self):
        self.engine = LexCore(use_senses=False)
        self.addCleanup(self.engine.close)
        if self.engine.data_profile != "enriched":
            self.skipTest("Enriched readings required")

    def test_every_preference_resolves_once(self):
        for word, (pos, sid) in defaults.FIRST.items():
            with self.subTest(word=word):
                result = self.engine.lookup(word)
                group = result["groups"][0]
                self.assertEqual(group["pos"], pos)
                self.assertEqual(group["senses"][0]["id"], sid)
                ids = [s["id"] for s in group["senses"]]
                self.assertEqual(len(set(ids)), len(ids))
                self.assertEqual(self.engine.lookup(word, limit=1)["groups"][0]["senses"][0]["id"], sid)

    def test_stale_id_and_explicit_gloss(self):
        with patch.dict(defaults.FIRST, alienate=("verb", "edited")):
            old = self.engine.lookup("alienate")["groups"][0]["senses"][0]
        self.assertIn("property", old["definition"])
        self.assertNotEqual(old["id"], defaults.FIRST["alienate"][1])
        match = self.engine.lookup("alienate", context=old["definition"])
        self.assertEqual(match["groups"][0]["senses"][0]["id"], old["id"])

    def test_supplement_credit_and_fallback(self):
        for word, provider in defaults.RESTORE.items():
            with self.subTest(word=word):
                first = self.engine.lookup(word)["groups"][0]["senses"][0]
                self.assertEqual(first["source"], "oewn" if provider == "wn" else "simple")
                for row in first["regions"]:
                    self.assertNotEqual(row.get("ipaSource"), first["source"])
                with patch.dict(defaults.RESTORE, {word: "missing"}):
                    result = self.engine.lookup(word)
                ids = {s["id"] for g in result["groups"] for s in g["senses"]}
                self.assertNotIn(first["id"], ids)

    def test_recall_when_source_is_a_reference_without_a_short_example(self):
        for word in ("menacing", "whisky"):
            card = self.engine.study(word)["card"]
            self.assertIsNone(card["prompt"])
            self.assertEqual(card["recall"]["text"], card["sense"]["explanation"]["text"])
            self.assertEqual(card["recall"]["source"], "lexcore-ai")
