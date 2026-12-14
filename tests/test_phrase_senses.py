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

    def test_example_identity_requires_a_unique_full_match(self):
        line = "The bus will turn up soon."
        a = ({"examples": [line]}, None)
        b = ({"examples": ["Other words"]}, None)
        self.assertIs(core.phrase_example([b, a], line[:-1]), a)
        self.assertIsNone(core.phrase_example([b, a], "turn up soon"))
        b[0]["examples"].append(line)
        self.assertIsNone(core.phrase_example([b, a], line))

    def test_older_phrase_requires_a_decisive_comparison(self):
        for margin, winner in [(2, "old"), (3, "new")]:
            old = {"id": "old", "definition": "Old.", "tags": ["obsolete"], "contextScore": 1}
            new = {"id": "new", "definition": "Current.", "tags": [], "contextScore": 0}
            pairs = [(old, None), (new, None)]
            core.reconsider_older_phrase(Mock(return_value=[0, margin, -1]), "We *turn up* on time.", pairs, pairs[1:])
            self.assertEqual(pairs[0][0]["id"], winner)
            if winner == "old":
                self.assertEqual(new["contextScore"], 0)
        model = Mock()
        core.reconsider_older_phrase(model, "Thou shalt *turn up* soon.", [(old, None)], [(new, None)])
        model.assert_not_called()

    def test_inflected_and_split_target_keep_input_text(self):
        if self.engine.data_profile != "enriched":
            self.skipTest("Needs enriched phrase labels")
        for line, expected, gap in [
            ("I turned down a job.", "I *turned down* a job.", False),
            ("The sound hurt so I turned it down.", "The sound hurt so I *turned it down*.", True),
        ]:
            self.assertEqual(core.phrase_target(self.engine.db, "turn down", line), (expected, gap))

    def test_objects_and_continuations(self):
        if self.engine.data_profile != "enriched":
            self.skipTest("Needs transitivity and inflection data")
        for phrase, fragment, line in [
            ("send off", "sent it off", "She sent it off to the workshop."),
            ("egg on", "egged him on", "They egged him on until he finished."),
            ("turn in", "turned himself in", "He turned himself in after the trial."),
            ("mix up", "mixed it all up", "We mixed it all up before dinner."),
            ("write off", "wrote the debt off", "She wrote the debt off after a year."),
            ("put out", "put a bowl of food out", "I put a bowl of food out."),
        ]:
            with self.subTest(fragment=fragment):
                self.assertEqual(self.engine.lookup(fragment)["key"], phrase)
                form = fragment.split()[0]
                link = self.engine.lookup(form, context=line)["expression"]
                self.assertEqual(link["word"], phrase)
                marked = line.replace(fragment, "*" + fragment + "*")
                self.assertEqual(core.phrase_target(self.engine.db, phrase, line), (marked, True))

    def test_prepositions_and_boundaries(self):
        if self.engine.data_profile != "enriched":
            self.skipTest("Needs enriched labels")
        for word, phrase, line in [
            ("took", "take down", "She took a flight down to the island."),
            ("put", "put on", "They put the book on the table."),
            ("wrote", "write off", "She wrote it. Off they went."),
            ("tripped", "trip up", "They tripped him up north last winter."),
            ("kicked", "kick up", "She kicked the ball up the hill."),
        ]:
            with self.subTest(line=line):
                self.assertNotIn(phrase, self.engine.lookup(word, context=line)["expressions"])
                self.assertEqual(core.phrase_target(self.engine.db, phrase, line), ("", False))

    def test_unlabelled_separation_can_win_on_context(self):
        if self.engine.data_profile != "enriched" or not self.engine.sense_model:
            self.skipTest("Requires the offline model")
        result = self.engine.lookup("mixed", context="I mixed them up in the bowl.")
        self.assertEqual(result["expression"]["word"], "mix up")
        self.assertIn("blend", result["expression"]["definition"])

    def test_same_phrase_two_meanings_and_exact_reopening(self):
        if self.engine.data_profile != "enriched" or not self.engine.sense_model:
            self.skipTest("Needs --senses")
        for line, clue in [
            ("He turned the offer down because of the low salary.", "offer"),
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
