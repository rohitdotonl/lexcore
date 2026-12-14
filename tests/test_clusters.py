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
