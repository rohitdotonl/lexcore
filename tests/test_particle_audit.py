"""Verify the external diagnostic on synthetic CoNLL-U snippets."""
import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from builders import particle_audit as audit


class ParticleAuditTest(unittest.TestCase):
    def test_dependency_target_and_controls(self):
        sample = """# text = She sent it off.
1 She she PRON _ _ 2 nsubj _ _
2 sent send VERB _ _ 0 root _ _
3 it it PRON _ _ 2 obj _ _
4 off off ADP _ _ 2 compound:prt _ _

# text = She walked the dog in town.
1 She she PRON _ _ 2 nsubj _ _
2 walked walk VERB _ _ 0 root _ _
3 the the DET _ _ 4 det _ _
4 dog dog NOUN _ _ 2 obj _ _
5 in in ADP _ _ 6 case _ _
6 town town NOUN _ _ 2 obl _ _

# text = Turn off or turn on.
1 Turn turn VERB _ _ 0 root _ _
2 off off ADP _ _ 1 compound:prt _ _
"""
        with TemporaryDirectory() as directory:
            path = Path(directory) / "sample.conllu"
            path.write_text("\n".join(line if line.startswith("#") else line.replace(" ", "\t")
                                       for line in sample.splitlines()))
            with self.assertRaisesRegex(ValueError, "pinned"):
                list(audit.cases(path))
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            with patch.dict(audit.pos_audit.SPLITS, {"sample": digest}):
                self.assertEqual(list(audit.cases(path)), [
                    ("sent", "She sent it off.", "send off", True),
                    ("walked", "She walked the dog in town.", None, False),
                ])
