import unittest
from lexcore import LexCore
from lexcore.explanations import ORIGINAL, explanation, simplify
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
        for word in ("pragmatic nostalgia obfuscate ambiguous meticulous benevolent tenacious "
                     "ubiquitous resilient ambivalent apprehensive impartial frugal plausible "
                     "candid concise profound diligent assertive eloquent futile transient").split():
            for group in engine.lookup(word)["groups"]:
                for sense in group["senses"]:
                    aid = sense.get("explanation", {})
                    if aid.get("source") == "lexcore-ai":
                        found.append(sense["id"])
                        self.assertNotEqual(aid["text"], sense["definition"])
                        self.assertNotIn(word, aid["text"].lower().split())
        self.assertCountEqual(found, list(ORIGINAL))

    def test_same_word_different_readings(self):
        engine = self.enriched()
        senses = engine.lookup("resilient")["groups"][0]["senses"]
        self.assertIn("shape", senses[0]["explanation"]["text"])
        self.assertNotIn("explanation", senses[1])
        self.assertIn("normal", senses[2]["explanation"]["text"])
        card = engine.study("resilient", sense_id=senses[2]["id"])["card"]
        self.assertEqual(card["sense"]["explanation"], senses[2]["explanation"])
        projected = engine.lookup("resilient", fields=["definition"])["groups"][0]["senses"][0]
        self.assertEqual(set(projected), {"definition", "id"})

    def test_changed_pairs_never_inherit_approval(self):
        engine = self.enriched()
        sense = engine.lookup("ignorance")["groups"][0]["senses"][0]
        self.assertEqual(sense["explanation"]["source"], "simple")
        for edit in (dict(learnerDefinition="A different gloss."), dict(id="other"),
                     dict(inflection=True), dict(reference={"definition": "Other."})):
            self.assertIsNone(explanation(dict(sense, **edit), "noun"))
        waist = engine.lookup("waist")["groups"][0]["senses"][0]
        self.assertNotIn("explanation", waist)
