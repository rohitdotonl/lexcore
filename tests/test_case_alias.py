import unittest
from lexcore import LexCore, case_alias, core


class CaseAliasTest(unittest.TestCase):
    def test_pointers_must_agree_and_change_only_case(self):
        def spelling(*glosses):
            return case_alias.target("abc", [{"spelling": "abc", "senses": [
                {"definition": text} for text in glosses]}])
        pointer = "Alternative letter-case form of ABC."
        self.assertEqual(spelling(pointer, "Alternative form of ABC."), "ABC")
        for other in ("Alternative form of Abc.", "A separate definition.",
                      "Alternative form of XYZ.", "Alternative form of abc."):
            self.assertIsNone(spelling(pointer, other))

    def test_initialisms_keep_canonical_spelling_and_history_key(self):
        with LexCore() as reader:
            if reader.data_profile != "enriched":
                self.skipTest("Requires an enriched dictionary")
            for spelling, phrase in (("FAQ", "frequently asked"), ("DNA", "deoxyribonucleic"),
                                     ("CEO", "chief executive"), ("BRB", "be right back"),
                                     ("IMO", "in my opinion"), ("ATM", "teller machine"),
                                     ("Caps Lock", "input mode")):
                key = spelling.lower()
                for query in (key, spelling):
                    with self.subTest(query=query):
                        result = reader.lookup(query)
                        self.assertEqual((result["word"], result["key"]), (spelling, key))
                        group = result["groups"][0]
                        sense = group["senses"][0]
                        self.assertEqual(group["spelling"], spelling)
                        self.assertIn(phrase, sense["definition"])
                        card = reader.study(key, sense_id=sense["id"])["card"]
                        self.assertEqual(card["word"], spelling)
                        self.assertEqual(card["sense"]["id"], sense["id"])

    def test_existing_pointer_bookmarks_are_still_readable(self):
        with LexCore() as reader:
            if reader.data_profile != "enriched":
                self.skipTest("Requires an enriched dictionary")
            legacy = core.lookup(reader.db, "faq", exact=True, follow_case=False)
            pointer = legacy["groups"][0]["senses"][0]
            card = reader.study("faq", sense_id=pointer["id"])["card"]
            self.assertEqual(card["sense"]["definition"], pointer["definition"])
            self.assertIsNone(reader.study("faq", sense_id="unknown")["card"])
            self.assertIsNone(reader.study("faq", sense_id=pointer["id"], pos="verb")["card"])
