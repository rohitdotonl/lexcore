import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from builders import register as trainer
from lexcore import contextual, core, register


class RegisterTests(unittest.TestCase):
    def test_current_language_and_explicit_historical_markers(self):
        def choose(text, gap=8, second=(), score=-3, tag="obsolete"):
            model = SimpleNamespace(register_weights={"bias": score})
            a = {"tags": [tag], "contextScore": 17}
            b = {"tags": second, "contextScore": 17 - gap}
            pairs = [(a, None), (b, None)]
            register.refine(model, pairs, "test", text, core.LOW_PRIORITY)
            return pairs[0][0] is b

        line = "The student finished this test."
        self.assertTrue(choose(line))
        self.assertTrue(choose(line, tag="archaic"))
        self.assertFalse(choose(line, tag="dated"))
        self.assertFalse(choose(line, score=-2))
        self.assertFalse(choose(line, gap=15))
        self.assertFalse(choose(line, second=["rare"]))
        self.assertFalse(choose("I know thy test."))
        self.assertFalse(choose("The ſtudent finished this test."))

    def test_masked_words_and_repeatable_fit(self):
        self.assertEqual(register.features("music", "They played music."),
                         register.features("tennis", "They played tennis."))
        rows = [("hand", "They gave him a hand.", False), ("hand", "He hath a hand.", True)] * 25
        with patch.object(trainer, "samples", return_value=rows):
            first = trainer.fit(None)
            self.assertGreater(first["shath"], 0)
            self.assertEqual(first, trainer.fit(None))

    def test_weights_require_matching_file_and_finite_values(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            path = folder / "register.json"
            self.assertFalse(contextual.LocalModel(folder, signature="abc").register_weights)
            for value in ([], True, 1000, float("nan"), float("inf")):
                path.write_text(json.dumps([register.VERSION, "abc", {"bias": value}]))
                self.assertFalse(register.load(path, "abc"))
            path.write_text(json.dumps([register.VERSION, "abc", {"bias": 1}]))
            self.assertFalse(register.load(path, "def"))
            self.assertEqual(contextual.LocalModel(folder, signature="abc").register_weights, {"bias": 1})
