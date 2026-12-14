"""Regression checks for the complete phrase span and linked meaning."""
import unittest
from unittest.mock import Mock, patch

from lexcore import LexCore, core


class PhraseSenses(unittest.TestCase):
    def setUp(self):
        self.engine = LexCore()
        self.addCleanup(self.engine.close)

    def test_reject_ambiguous_or_discontinuous_spans(self):
        for line in ("They turn down one and turn down two.",
                     "Do we turn? Down the hill.",
                     "I *turn* down the sound now.",
                     "Turn [MASK] down the sound now.",
                     "Did she turn anything else down?", "I will turn\ndown the light.",
                     "Turn down.", "They turn down " + "a " * 100):
            self.assertEqual(core.phrase_target(self.engine.db, "turn down", line), ("", False))

    def test_only_compatible_readings_compete(self):
        pairs = [({"definition": str(i), "contextScore": 0, "tags": [tag], "id": i}, None)
                 for i, tag in enumerate(("intransitive", "transitive", "transitive", "obsolete"))]
        model = Mock(return_value=[0, 4, -1])
        with patch.object(core, "phrase_target", return_value=("It *tripped him up* again.", True)):
            core.rank_phrase(self.engine.db, model, "trip up", "text", [("verb", pairs)])
        model.assert_called_once_with("It *tripped him up* again.", ["1", "2"])
        self.assertEqual([s["id"] for s, _ in pairs], [2, 1, 0, 3])

    def test_inflected_and_split_target_keep_input_text(self):
        if self.engine.data_profile != "enriched":
            self.skipTest("Needs enriched phrase labels")
        for line, expected, gap in [
            ("I turned down a job.", "I *turned down* a job.", False),
            ("The sound hurt so I turned it down.", "The sound hurt so I *turned it down*.", True),
        ]:
            self.assertEqual(core.phrase_target(self.engine.db, "turn down", line), (expected, gap))

    def test_same_phrase_two_meanings_and_exact_reopening(self):
        if self.engine.data_profile != "enriched" or not self.engine.sense_model:
            self.skipTest("Needs --senses")
        for line, clue in [
            ("She turned down a generous job offer.", "offer"),
            ("The music was too loud, so he turned it down.", "volume"),
        ]:
            link = self.engine.lookup("turned", context=line)["expression"]
            self.assertEqual(link["word"], "turn down")
            self.assertIn(clue, link["definition"].lower())
            for context in (line, link["definition"]):
                selected = self.engine.lookup("turn down", context=context, limit=1)
                self.assertEqual(selected["groups"][0]["senses"][0]["id"], link["id"])
        self.assertFalse(self.engine.sense_model.disabled)
