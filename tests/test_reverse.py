"""Reverse search ranking and exact sign-index selection."""
import random
import unittest
from unittest.mock import patch

from lexcore import LexCore
from lexcore.semantic import _shortlist, _sign_index


class ReverseTest(unittest.TestCase):
    def test_shortlist_preserves_row_order_at_cutoff(self):
        rng = random.Random(6)
        codes = [0, (1 << 256) - 1] + [rng.getrandbits(256) for _ in range(300)]
        codes += codes
        raw = b"".join(code.to_bytes(32, "little") for code in codes)
        with patch.dict("sys.modules", numpy=None):
            fallback = _sign_index(raw)
        for index in (fallback, _sign_index(raw)):
            for query in codes[:3]:
                expected = sorted(range(len(codes)), key=lambda i: (query ^ codes[i]).bit_count())
                for count in (1, 159, 160, len(codes) + 1):
                    self.assertEqual(_shortlist(index, query, count), expected[:count])

    def test_cached_neighbours_are_isolated(self):
        with LexCore() as engine:
            model = engine._vectors()
            if model is None:
                self.skipTest("Requires local vectors")
            db = engine._discovery()
            hits = model.nearest(db, "a musician performing on stage", 5)
            original = hits[0]["word"]
            hits[0]["word"] = ""
            again = model.nearest(db, "a musician performing on stage", 5)
            self.assertEqual(again[0]["word"], original)
            self.assertEqual(model._nearest.cache_info().hits, 1)
        self.assertEqual(model._nearest.cache_info().currsize, 0)

    def test_role_action_distinguishes_shared_object(self):
        with LexCore() as engine:
            if engine.data_profile != "enriched" or engine._vectors() is None:
                self.skipTest("Requires enriched vectors")
            for action, answers in (("translates", {"translator"}), ("writes", {"author", "writer"})):
                hits = engine.reverse(f"someone who {action} books", limit=5)["results"]
                self.assertIn(hits[0]["word"], answers)

    def test_short_page_still_gets_neighbours(self):
        with LexCore() as engine:
            if engine.data_profile != "enriched" or engine._vectors() is None:
                self.skipTest("Requires enriched vectors")
            hits = engine.reverse("a bird that cannot fly", limit=5)["results"]
            self.assertEqual(len(hits), 5)
            self.assertIn(hits[0]["word"], {"ostrich", "penguin"})
