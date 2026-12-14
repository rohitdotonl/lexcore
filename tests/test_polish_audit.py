from contextlib import redirect_stdout
from io import StringIO
import unittest
from unittest.mock import patch

from builders import polish_audit
from lexcore import LexCore


class PolishAuditTest(unittest.TestCase):
    def test_small_report(self):
        output = StringIO()
        with LexCore() as engine, redirect_stdout(output):
            words = engine.study_words()[:2]
            with patch.object(engine, "study_words", return_value=words), patch.object(
                polish_audit, "frequent_words", return_value=["book"]
            ):
                polish_audit.report(engine)
        lines = output.getvalue().splitlines()
        self.assertRegex(lines[0], r"^Study explanations: [012] / 2$")
        self.assertEqual(sum(int(line.split()[-1]) for line in lines[1:4]),
                         int(lines[0].split()[2]))
        self.assertRegex(lines[4], r"^Clean modern examples: [012] / 2$")
        self.assertTrue(lines[6].endswith(" / 1"))
        self.assertTrue(lines[-1].startswith("Clusters: "))
