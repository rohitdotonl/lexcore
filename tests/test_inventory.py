"""Paired inventory checks using synthetic sentences and labels."""
import unittest
from unittest.mock import patch

from builders.inventory_audit import CompactReader, compare, interval


class InventoryTest(unittest.TestCase):
    def test_missing_result_is_an_error_for_either_label(self):
        baseline, trial = object(), object()
        rows = [("test", "noun", "a", "b", True), ("test", "noun", "a", "c", False)]

        def predict(reader, word, pos, a, b):
            return (b == "b", False) if reader is baseline else (None, True)

        with patch("builders.inventory_audit.wic_audit.predict", predict):
            counts, words, bounds = compare(baseline, trial, rows)
        self.assertEqual(words, 1)
        self.assertEqual(counts["compact_missing"], 2)
        self.assertEqual(counts["compact_masked"], 2)
        self.assertEqual(counts["losses"], 2)
        self.assertEqual(bounds, (-100, -100))

    def test_cluster_sampling_preserves_weights(self):
        self.assertEqual(interval({"a": (1, 2), "b": (3, 6)}), (50, 50))
        with self.assertRaises(ValueError):
            interval({})

    def test_rerank_precedes_limit(self):
        class Reader:
            db = None
            sense_model = object()

            def lookup(self, word, **options):
                return {"groups": [{"senses": [{"id": "a"}, {"id": "b"}]}]}

        def reverse(model, pairs, word, evidence, context):
            self.assertIs(model, Reader.sense_model)
            self.assertEqual(evidence, "base form")
            pairs.reverse()

        with patch("builders.inventory_audit.core.sentence_form", return_value="base form"), \
                patch("builders.inventory_audit.contextual.rank_sentence", reverse):
            result = CompactReader(Reader(), Reader()).lookup(
                "test", pos="verb", context="We tested it.", exact=True, limit=1)
        self.assertEqual(result["groups"][0]["senses"], [{"id": "b"}])
