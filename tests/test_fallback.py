"""Verify the optional second model without downloading checkpoints."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from builders import senses
from lexcore import contextual


class FallbackTests(TestCase):
    def test_lazy_discovery_rejects_legacy_and_verifies_new_bundle(self):
        with TemporaryDirectory() as tmp:
            bundle = Path(tmp)
            graph = bundle / "teacher" / "sense.onnx"
            graph.parent.mkdir()
            self.assertIsNone(contextual.LocalModel(bundle).teacher)
            graph.write_bytes(b"obsolete")
            self.assertIsNone(contextual.LocalModel(bundle).teacher)
            with patch.object(contextual, "TEACHER_GRAPH_BYTES", graph.stat().st_size):
                model = contextual.LocalModel(bundle, bundle)
            self.assertIs(model.teacher.files, contextual.TEACHER_FILES)
            self.assertNotEqual(model.files["tokenizer.json"], model.teacher.files["tokenizer.json"])
            self.assertIsNone(model.teacher.worker)
            with patch.object(contextual.subprocess, "Popen") as launch:
                self.assertIsNone(model.teacher._query("A *word*.", ["one", "two"]))
                launch.assert_not_called()
            self.assertTrue(model.teacher.disabled)
            self.assertFalse(model.disabled)

    def test_reject_bad_checkpoint_before_replacing_anything(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "modernbert"
            source.mkdir()
            (source / "model.safetensors").write_bytes(b"corrupt")
            target = root / "senses" / "teacher"
            target.mkdir(parents=True)
            graph = target / "sense.onnx"
            graph.write_bytes(b"old")
            with patch.object(contextual, "runtime_path", return_value=root), patch.object(
                contextual, "verified", side_effect=[True, False]
            ), patch.object(senses.subprocess, "run") as convert:
                with self.assertRaisesRegex(ValueError, "Unexpected model file"):
                    senses.build_fallback(root, root)
                convert.assert_not_called()
            self.assertEqual(graph.read_bytes(), b"old")

    def test_reuse_checks_fallback_independently(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            with patch.object(contextual, "runtime_path", return_value=root), patch.object(
                contextual, "verified", return_value=True
            ), patch.object(senses, "check") as check, patch.object(senses, "prepare") as prepare:
                senses.build_fallback(root)
                prepare.assert_not_called()
                check.assert_called_once_with(root / "senses" / "teacher", root, contextual.TEACHER_FILES)
