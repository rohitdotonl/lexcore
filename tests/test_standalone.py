import unittest

from lexcore import LexCore, plurals


class StandaloneTest(unittest.TestCase):
    def test_requires_exact_adjacent_tags_and_shared_words(self):
        base = dict(tags=["uncountable"], definition="A method for weaving.")
        item = dict(tags=["countable"], definition="A fabric produced by this method.")
        entry = dict(provider="wiktionary", senses=[base, item])
        self.assertEqual(plurals.standalone(item, entry), base["definition"] + " " + item["definition"])
        self.assertIsNone(plurals.standalone(item.copy(), entry))
        for change in [dict(provider="simple/wn"), dict(senses=[base, {}, item])]:
            self.assertIsNone(plurals.standalone(item, entry | change))
        for change in [dict(tags=["uncountable", "rare"]), dict(definition="A different idea."),
                       dict(definition="Synonym of method."), dict(source="simple")]:
            self.assertIsNone(plurals.standalone(item, entry | dict(senses=[base | change, item])))
        item["definition"] = "A process such as weaving."
        self.assertIsNone(plurals.standalone(item, entry))

    def test_study_and_paged_definition_keep_source_identity(self):
        with LexCore() as engine:
            if engine.data_profile != "enriched":
                self.skipTest("Requires enriched data")
            sense = engine.lookup("malapropisms")["groups"][0]["senses"][0]
            self.assertEqual(sense["definition"], "An instance of such use.")
            self.assertIn("inappropriate word", sense["displayDefinition"])
            self.assertTrue(sense["displayDefinition"].endswith(sense["definition"]))
            card = engine.study("malapropism", sense_id=sense["id"])["card"]
            self.assertEqual(card["recall"]["text"], sense["displayDefinition"])
            page = engine.lookup("malapropism", offset=1, limit=1, fields=["displayDefinition"])
            self.assertEqual(page["groups"][0]["senses"][0],
                             {key: sense[key] for key in ("id", "displayDefinition")})
            fire = engine.lookup("fires")["groups"][0]["senses"][0]
            cue = engine.study("fire", sense_id=fire["id"])["card"]["recall"]
            self.assertIn("chemical reaction", cue["text"])
            self.assertNotRegex(cue["text"], r"(?i)\bfire\b")
