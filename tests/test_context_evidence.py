import unittest
from unittest.mock import patch

from builders import context_review
from lexcore import context_evidence as evidence


def pair(gloss, score=0, examples=()):
    return (dict(definition=gloss, id=gloss, contextScore=score, examples=list(examples), tags=[]), None)


class EvidenceTests(unittest.TestCase):
    def test_target_safety(self):
        self.assertIsNone(evidence.window("run", "I run and they run.", None))
        self.assertEqual(evidence.window("run", "I run and they run.", (2, 5)), (["i"], ["and", "they", "run"]))
        self.assertIsNone(evidence.window("run", "I *run* fast.", None))
        self.assertEqual(evidence.window("run", "We stopped. Run now!", None), ([], ["now"]))

    def test_causative_and_precedence(self):
        groups = [("noun", [pair("a smile")]), ("verb", [pair("to smile")])]
        args = ("smile", "They made him smile.", None, None)
        self.assertIsNone(evidence.refine(groups, *args, "noun"))
        self.assertEqual(groups[0][0], "noun")
        self.assertEqual(evidence.refine(groups, *args, None), "verb")
        self.assertEqual(groups[0][0], "verb")
        groups.reverse()
        groups[0][1][0][0]["inflection"] = True
        self.assertIsNone(evidence.refine(groups, *args, None))
        self.assertEqual(groups[0][0], "noun")

    def test_adjective_complement(self):
        groups = [("adj", [pair("not busy")]), ("verb", [pair("release")])]
        self.assertIsNone(evidence.refine(groups, "free", "This made them free.", None, None, None))

    def test_domain_needs_two_clues_in_clause(self):
        for line, expected in [
            ("We saw a port near the ship.", "wine"),
            ("The crew left. We saw a port near the ship.", "wine"),
            ("The crew guide the ship into port.", "a place for a vessel"),
        ]:
            pairs = [pair("wine", 2), pair("a place for a vessel")]
            evidence.refine([("noun", pairs)], "port", line, None, None, None)
            self.assertEqual(pairs[0][0]["id"], expected)

    def test_frame_can_promote_tail(self):
        pairs = [pair(str(i), 2) for i in range(10)] + [pair("A garment worn for protection")]
        evidence.refine([("noun", pairs)], "coat", "I wore a coat.", None, None, None)
        self.assertEqual(pairs[0][0]["id"], "A garment worn for protection")
        self.assertEqual(len(pairs), 11)

    def test_example_requires_unique_support_and_close_scores(self):
        line = "We take turns doing chores."
        other = "They take turns doing homework."
        for gap, examples, wins in [(3, [other], True), (4, [other], False), (3, [line], False)]:
            pairs = [pair("first", gap), pair("next", examples=examples)]
            evidence.collocations(pairs, "turns", line, None)
            self.assertEqual(pairs[0][0]["id"] == "next", wins)

    def test_blind_packets(self):
        groups = [dict(pos="noun", senses=[pair("one")[0], pair("two")[0]])]
        with patch.object(context_review, "ranked_groups", return_value=groups):
            rows = context_review.prepare(None, [dict(word="test", sentence="A test.", prediction=1)], 7)
            self.assertNotIn("prediction", rows[0])
            with self.assertRaises(ValueError):
                context_review.score(None, rows)
            rows[0]["answer"] = ["one", "two"]
            self.assertEqual(context_review.score(None, rows)["first"], 1)
            rows[0]["answer"] = "unclear"
            self.assertEqual(context_review.score(None, rows), {"unclear": 1})
