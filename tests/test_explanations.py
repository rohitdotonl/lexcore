import unittest
from unittest.mock import patch
from lexcore import LexCore
from lexcore.explanations import PARAPHRASES, circular, explanation, simplify
from builders.explanations import useful


class ExplanationTest(unittest.TestCase):
    def test_no_truncation_or_changed_qualifications(self):
        self.assertEqual(simplify("adj", "Of or pertaining to the Moon."), "Connected with the Moon.")
        self.assertEqual(simplify("noun", "The quality of being loyal."), "Being loyal.")
        for text in ("Of or relating to art; artistic.", "Pertaining to art (rare).",
                     "Of or relating to art, especially music.", "Pertaining to art or science.",
                     "Of or relating to art. Often technical.", "Not pertaining to art."):
            self.assertIsNone(simplify("adj", text))
        self.assertIsNone(simplify("noun", "Pertaining to music."))

    def test_preserve_negation_and_entire_complements(self):
        self.assertEqual(simplify("adj", "Capable of being copied."), "Can be copied.")
        self.assertEqual(simplify("adj", "Unable to be copied."), "Cannot be copied.")
        self.assertEqual(simplify("adj", "Not of or relating to art."), "Not connected with art.")
        self.assertEqual(simplify("noun", "The act of crossing a river."), "Crossing a river.")
        for text in ("Capable of being bent but not broken.", "That cannot be eaten by children.",
                     "Capable of being folded, usually twice.", "Unable to be seen (at night)."):
            self.assertIsNone(simplify("adj", text))
        self.assertIsNone(simplify("noun", "The act of something being lowered."))
        sense = {"id": "new", "definition": "One who browbeats."}
        self.assertIsNone(explanation(sense, "noun", "browbeater"))
        sense["definition"] = "One who writes plays."
        self.assertEqual(explanation(sense, "noun", "playwright")["text"], "Someone who writes plays.")
        self.assertEqual(simplify("adv", "In a similar manner."), "In a similar way.")
        self.assertEqual(simplify("adv", "In an effortless manner."), "In an effortless way.")
        self.assertIsNone(explanation({"id": "new", "definition": "In a patient manner."}, "adv", "patiently"))
        self.assertEqual(simplify("adj", "Devoid of hope."), "Completely without hope.")
        self.assertEqual(simplify("verb", "To cause to become smaller."), "To make smaller.")
        self.assertEqual(simplify("noun", "The absence of light."), "Having no light.")

    def test_candidate_rejections(self):
        original = "A journey that is usually made across the sea."
        for plain in (original, "A trip across the sea.",
                      "A journey is usually [missing]."):
            with self.subTest(plain=plain):
                self.assertFalse(useful(None, "voyage", original, plain))

    def enriched(self):
        engine = LexCore()
        self.addCleanup(engine.close)
        if engine.data_profile != "enriched":
            self.skipTest("Needs enriched definitions")
        return engine

    def test_every_original_is_attached_once(self):
        engine = self.enriched()
        found = []
        for word in sorted({word for word, _ in PARAPHRASES.values()}):
            for group in engine.lookup(word)["groups"]:
                for sense in group["senses"]:
                    aid = sense.get("explanation", {})
                    if aid.get("source") == "lexcore-ai":
                        found.append(sense["id"])
                        self.assertEqual(PARAPHRASES[sense["id"]], (word, aid["text"]))
                        self.assertTrue(aid["text"].endswith("."))
                        self.assertLessEqual(len(aid["text"].split()), 24)
                        self.assertIsNone(explanation(dict(sense, id="edited", definition="New."), group["pos"]))
                        self.assertNotEqual(aid["text"], sense["definition"])
                        self.assertNotIn(word, aid["text"].lower().split())
                        self.assertFalse(circular(word, aid["text"]))
        self.assertCountEqual(found, list(PARAPHRASES))

    def test_circular_recall_cue_credits_its_actual_source(self):
        engine = self.enriched()
        card = engine.study("collaboration")["card"]
        self.assertIn("collaborating", card["sense"]["definition"])
        self.assertEqual(card["recall"], {
            "text": "Working together on something.",
            "answer": "collaboration",
            "source": "lexcore-ai",
        })
        self.assertNotEqual(card["sense"]["source"], card["recall"]["source"])

    def test_same_word_different_readings(self):
        engine = self.enriched()
        senses = engine.lookup("resilient")["groups"][0]["senses"]
        self.assertIn("normal", senses[0]["explanation"]["text"])
        self.assertIn("shape", senses[1]["explanation"]["text"])
        self.assertNotIn("explanation", senses[2])
        for sense in senses[:2]:
            card = engine.study("resilient", sense_id=sense["id"])["card"]
            self.assertEqual(card["sense"]["explanation"], sense["explanation"])
        projected = engine.lookup("resilient", fields=["definition"])["groups"][0]["senses"][0]
        self.assertEqual(set(projected), {"definition", "id"})

    def test_synonym_needs_both_readings(self):
        engine = self.enriched()
        sense = engine.lookup("misfortune")["groups"][0]["senses"][0]
        self.assertEqual(sense["explanation"]["source"], "lexcore-ai")
        for ref in (None, dict(sense["reference"], id="edited")):
            self.assertIsNone(explanation(dict(sense, reference=ref), "noun"))

    def test_changed_pairs_never_inherit_approval(self):
        engine = self.enriched()
        sense = engine.lookup("ignorance")["groups"][0]["senses"][0]
        self.assertEqual(sense["explanation"]["source"], "simple")
        for edit in (dict(learnerDefinition="A different gloss."), dict(id="other"),
                     dict(inflection=True), dict(reference={"definition": "Other."})):
            self.assertIsNone(explanation(dict(sense, **edit), "noun"))
        reading = engine.lookup("waist")["groups"][0]["senses"][0]
        self.assertEqual(reading["explanation"]["source"], "lexcore-ai")
        # The raw learner match must still be rejected without our paraphrase.
        with patch.dict(PARAPHRASES):
            del PARAPHRASES[reading["id"]]
            waist = engine.lookup("waist")["groups"][0]["senses"][0]
        self.assertNotIn("explanation", waist)


class CircularReviewTest(unittest.TestCase):
    def test_related_forms_are_candidates_only(self):
        from builders.circular_audit import circular
        self.assertTrue(circular("cooperation", "The act of cooperating."))
        self.assertTrue(circular("obedience", "Being obedient."))
        self.assertTrue(circular("patiently", "In a patient manner."))
        self.assertFalse(circular("cooperation", "Working together to achieve a shared goal."))
        self.assertFalse(circular("act", "The act of being."))
        self.assertFalse(circular("book", "A book of printed maps."))
