from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from builders import clusters
from lexcore import LexCore


class ClusterTests(TestCase):
    def test_build_and_read_clusters_sidecar(self):
        with LexCore(use_senses=False, use_syntax=False) as engine:
            if engine.data_profile != "enriched" or engine._vectors() is None:
                self.skipTest("Requires enriched profile with semantic vectors")
            with TemporaryDirectory() as tmp:
                stage = Path(tmp) / "clusters.sqlite3"
                count = clusters.build(engine.directory, stage, words=["advance", "break", "point"])
                self.assertGreater(count, 0)
                # Verify cluster lookup via _cluster_path override on a fresh reader
                with LexCore(engine.directory, use_senses=False, use_syntax=False) as reader:
                    reader._cluster_path = stage
                    res = reader.lookup("advance", pos="verb", example_limit=0)
                    clustered = [s for s in res["groups"][0]["senses"] if "clusterId" in s]
                    self.assertGreaterEqual(len(clustered), 2)
                    # Canonical cluster IDs must be valid sense IDs in the same group
                    ids = {s["id"] for s in res["groups"][0]["senses"]}
                    for s in clustered:
                        self.assertIn(s["clusterId"], ids)
                    # Field projection respects clusterId
                    proj = reader.lookup("advance", pos="verb", fields=["definition", "clusterId"], example_limit=0)
                    self.assertTrue(any("clusterId" in s for s in proj["groups"][0]["senses"]))

    def test_preview_uses_first_close_distinct_reading_on_page(self):
        from unittest.mock import Mock, patch
        from lexcore import contextual

        ids = {}

        def rank(model, pairs, *args):
            for index, (sense, _) in enumerate(pairs):
                sense["contextScore"] = 10 - index
                ids[index] = sense["id"]
            pairs[2][0]["tags"] = ["offensive"]
            return True

        def clusters_for(word):
            return {ids[i]: "shared" for i in (0, 1) if i in ids}

        with LexCore(use_senses=False) as reader, patch.object(contextual, "rank_sentence", rank):
            if not reader.grammar_weights:
                self.skipTest("Requires enriched readings")
            reader.sense_model = Mock()
            reader._cluster_ids = clusters_for
            def lookup(limit):
                return reader.lookup("bank", pos="noun", context="They visited the bank.",
                                     fields=["definition"], limit=limit)["groups"][0]

            self.assertEqual(lookup(2)["alternativeId"], ids[1])
            group = lookup(5)
            self.assertEqual(group["alternativeId"], ids[3])
            self.assertNotIn("clusterId", group["senses"][0])
