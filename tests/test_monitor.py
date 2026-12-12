import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from builders import monitor, public


class MonitorTests(unittest.TestCase):
    def test_compact_pin_matches_full_build(self):
        sources = monitor.sources_with_checksums()
        self.assertEqual(len(sources), 14)
        self.assertIn(("wn.gz", public.URL, public.SHA), sources)

    def test_checks_continue_after_changed_and_missing_sources(self):
        def download(directory, name, url):
            if name == "missing":
                raise OSError("unavailable")
            (directory / name).write_text(name)
            return hashlib.sha256(name.encode()).hexdigest()

        digest = hashlib.sha256(b"verified").hexdigest()
        sources = [(name, "", digest) for name in ("changed", "missing", "verified")]
        with tempfile.TemporaryDirectory() as folder, patch.object(
            monitor, "sources_with_checksums", return_value=sources
        ), patch.dict("os.environ", GITHUB_STEP_SUMMARY=""):
            self.assertEqual(monitor.check(Path(folder), download), 2)
            self.assertEqual([p.name for p in Path(folder).iterdir()], ["verified"])
