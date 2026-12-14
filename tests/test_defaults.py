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
            self.assertEqual(card["prompt"]["source"], "lexcore-ai")
            self.assertEqual(card["recall"]["text"], card["sense"]["explanation"]["text"])
            self.assertEqual(card["recall"]["source"], "lexcore-ai")

    def test_different_bases_survive_with_both_pronunciations(self):
        for word, noun, verb in (("lives", "life", "live"), ("leaves", "leaf", "leave"),
                                 ("does", "doe", "do")):
            with self.subTest(word=word):
                for pos, root in (("noun", noun), ("verb", verb)):
                    result = self.engine.lookup(word, pos=pos, limit=1)
                    self.assertEqual(result["key"], word)
                    self.assertEqual(result["groups"][0]["senses"][0]["baseWord"], root)
        for pos, vowel in (("noun", "aɪ"), ("verb", "ɪ")):
            for row in self.engine.pronounce("lives", pos=pos)["regions"]:
                self.assertIn(vowel, row["ipa"])

    def test_second_category_also_keeps_editorial_sense(self):
        for word, (pos, target) in defaults.SECONDARY.items():
            first = self.engine.lookup(word, pos=pos)["groups"][0]["senses"][0]
            self.assertEqual(first["id"], target)

    def test_inflections_keep_dictionary_labels_and_other_meanings(self):
        self.engine.syntax_model = (dict(asked="VERB", came="VERB", books="NOUN",
                                         attached="VERB", won="VERB"), {})
        for word, root in (("asked", "ask"), ("came", "come"), ("books", "book"), ("won", "win")):
            with self.subTest(word=word):
                result = self.engine.lookup(word)
                group = result["groups"][0]
                self.assertEqual(group["senses"][0]["baseWord"], root)
                filtered = self.engine.lookup(word, pos=group["pos"])
                self.assertEqual(filtered["groups"][0]["senses"][0]["baseWord"], root)
                self.assertEqual(result["regions"], group["regions"])
        self.assertEqual(self.engine.lookup("attached")["groups"][0]["pos"], "adj")
        books = self.engine.lookup("books", pos="noun")["groups"][0]["senses"]
        self.assertTrue(any("Accounting" in s["definition"] for s in books))

    def test_dialect_and_circular_choices_are_bare_only(self):
        for word, old, new in (("crank", "An ailment", "A bent piece"),
                               ("fortunately", "In a fortunate", "It is (or was")):
            with self.subTest(word=word):
                group = self.engine.lookup(word)["groups"][0]
                first, previous = group["senses"][:2]
                self.assertTrue(first["definition"].startswith(new))
                self.assertTrue(previous["definition"].startswith(old))
                explicit = self.engine.lookup(word, context=previous["definition"])
                self.assertEqual(explicit["groups"][0]["senses"][0]["id"], previous["id"])
                with patch.dict(defaults.FIRST, {word: (group["pos"], previous["id"])}):
                    selected = self.engine.lookup(word, limit=1)["groups"][0]["senses"][0]
                self.assertEqual(selected["id"], previous["id"])

    def test_unsupported_or_specialized_challengers_stay_put(self):
        from lexcore.core import modern_reading

        first = dict(definition="An old use.", tags=["archaic"])
        other = dict(definition="A small container.", tags=[], examples=[])
        for changes in ({}, {"inflection": True, "wordnetCount": 9},
                        {"tags": ["regional"], "wordnetCount": 5},
                        {"definition": "A container.", "wordnetCount": 3}):
            pairs = [(first, None), (other | changes, None)]
            self.assertIsNone(modern_reading("container", pairs))
        other["wordnetCount"] = 2
        self.assertEqual(modern_reading("container", [(first, None), (other, None)]), 1)
