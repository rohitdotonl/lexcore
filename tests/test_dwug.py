"""Synthetic votes only. No corpus material is redistributed."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from builders.dwug_audit import decisions, tables, broader_gloss
from builders.unseen_audit import select


def vote(a, b, person, value):
    return dict(identifier1=a, identifier2=b, annotator=person, judgment=str(value))


class UsageRatingsTest(unittest.TestCase):
    def test_unordered_pairs_and_abstentions(self):
        votes = [vote("b", "a", "p", 3), vote("a", "b", "q", 4),
                 vote("a", "b", "r", 0), vote("a", "x", "p", 2), vote("x", "a", "q", 1)]
        self.assertEqual(list(decisions(votes)), [(("a", "b"), True), (("a", "x"), False)])

    def test_skip_single_voter_self_pairs_and_split_votes(self):
        votes = [vote("a", "b", "p", 2), vote("b", "a", "p", 1),
                 vote("b", "b", "p", 4), vote("b", "b", "q", 4),
                 vote("x", "y", "p", 1), vote("y", "x", "q", 4)]
        self.assertEqual(list(decisions(votes)), [])

    def test_unknown_archive_rejected(self):
        with TemporaryDirectory() as work:
            path = Path(work) / "unverified.zip"
            path.write_bytes(b"unverified")
            with self.assertRaises(ValueError):
                list(tables(path))

    def test_supporting_gloss_comparison_preserves_identity(self):
        a = dict(id="a", definition="one", parentDefinition="Shared.")
        b = dict(id="b", definition="two", reference=dict(definition="shared"))
        self.assertEqual(broader_gloss(a), broader_gloss(b))
        self.assertNotEqual(a["id"], b["id"])

    def test_holdout_is_disjoint_order_independent_and_label_blind(self):
        rows = [("run", "verb", "one", "two", True), ("run", "noun", "x", "y", False),
                ("bank", "noun", "three", "four", True)]
        kept = list(select(rows, {"bank"}))
        self.assertEqual(len(kept), 1)
        self.assertEqual(kept[0][0], "run")
        self.assertEqual(kept, list(select(reversed(rows), {"bank"})))
        flipped = [(*r[:4], not r[4]) for r in rows]
        self.assertEqual(kept[0][:4], next(select(flipped, {"bank"}))[:4])
