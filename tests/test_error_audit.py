import unittest

from builders.error_audit import position


class ErrorAudit(unittest.TestCase):
    def setUp(self):
        self.groups = [{"pos": "noun", "senses": [{"id": i} for i in range(1, 10)]},
                       {"pos": "verb", "senses": [{"id": 10}]}]

    def test_disjoint_rank_bands(self):
        self.assertEqual([position(self.groups, "noun", i) for i in range(1, 10)],
                         ["first", "unpreviewed 2–3", "unpreviewed 2–3"] + ["4–8"] * 5 + ["9+"])
        self.groups[0]["alternativeId"] = 2
        self.assertEqual(position(self.groups, "noun", 2), "preview")

    def test_wrong_category_and_missing_reading(self):
        self.assertEqual(position(self.groups, "verb", 10), "other category")
        self.assertEqual(position(self.groups, "noun", 11), "missing from leading group")
