from unittest import TestCase

from builders import pronunciation_audit
from lexcore import LexCore, audio, pronunciation


class ReadingVoiceTests(TestCase):
    def test_unrecognised_readings_keep_the_default_voice(self):
        for word in ("lives", "duplicate", "record", "unlisted"):
            self.assertEqual(audio.voice_input(word, "US", ""), word)

    def test_only_correct_the_selected_category_or_definition(self):
        original = dict(region="US", ipa="/a/", spelling="incense", recording="noun.ogg")
        for key, pos in (("unknown", "verb"), ("unknown", "noun")):
            row = original.copy()
            pronunciation.refine("incense", pos, {"id": key}, row)
            self.assertEqual(row, original)
        row = dict(original, spelling="duplicate")
        pronunciation.refine("duplicate", "noun", {"id": "unknown"}, row)
        self.assertEqual(row["ipa"], "/a/")

    def test_both_accents_distinguish_readings(self):
        with LexCore() as reader:
            if reader.data_profile != "enriched":
                self.skipTest("Requires enriched data")
            result = pronunciation_audit.audit(reader, speech=False)
            self.assertEqual(result["pairs"], 36)
            self.assertEqual(result["ipa_contrast"], result["pairs"])
            self.assertEqual(result["conflicting_labels"], 0)
            for word, (pos, _, _) in pronunciation_audit.CASES.items():
                groups = {g["pos"]: g for g in reader.lookup(word)["groups"]}
                for region in ("US", "UK"):
                    def phones(category):
                        row = next(r for r in groups[category]["regions"] if r["region"] == region)
                        return audio.voice_input(word, region, row["ipa"])
                    with self.subTest(word=word, region=region):
                        self.assertNotEqual(phones(pos), phones("verb"))

    def test_sense_specific_ipa_provenance(self):
        with LexCore() as reader:
            if reader.data_profile != "enriched":
                self.skipTest("Requires enriched data")
            for word in ("corps", "incense", "excise", "permit"):
                for group in reader.lookup(word)["groups"]:
                    for sense in group["senses"]:
                        if sense["id"] in pronunciation.BY_SENSE:
                            self.assertTrue(all(r.get("ipaSource") == "lexcore-ai"
                                                for r in sense["regions"]))
