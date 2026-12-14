"""A heading explains a group without replacing or merging any reading."""
import unittest

from lexcore import LexCore, vocabulary


class ReadingSectionsTest(unittest.TestCase):
    def test_only_adjacent_readings_share_a_section(self):
        a = dict(parentDefinition="To flow.")
        b = dict(parentDefinition="To move.")
        page = [a, a, {}, a, a, a, b, b, b]
        self.assertEqual(vocabulary.reading_sections(page), [
            dict(title="To flow.", start=3, count=3), dict(title="To move.", start=6, count=3)])
        for title in ("To do with hands.", "See sense 2.", "Alternative form of test.",
                      "A citation [1].", "Long text " * 9):
            self.assertEqual(vocabulary.reading_sections([dict(parentDefinition=title)] * 3), [])
        self.assertEqual(vocabulary.reading_sections([dict(a, displayDefinition="To flow. More.")] * 3), [])

    def test_page_offsets_and_field_projection(self):
        with LexCore() as reader:
            if not reader._parent_path:
                self.skipTest("Requires the parent index")
            for sentence in ("", "The water will run down the hill."):
                args = dict(pos="verb", context=sentence, exact=True)
                full = reader.lookup("run", **args)["groups"][0]
                self.assertTrue(full["sections"])
                page = reader.lookup("run", **args, offset=2, limit=12)["groups"][0]
                self.assertEqual(page["senses"], full["senses"][2:14])
                for section in page["sections"]:
                    index, size = section["start"], section["count"]
                    members = page["senses"][index:index + size]
                    self.assertEqual(len(members), size)
                    self.assertTrue(all(s["parentDefinition"] == section["title"] for s in members))
                narrow = reader.lookup("run", **args, fields=["id"])["groups"][0]
                self.assertNotIn("sections", narrow)
                self.assertEqual([s["id"] for s in full["senses"]], [s["id"] for s in narrow["senses"]])
