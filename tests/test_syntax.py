from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from lexcore import LexCore, syntax

from builders import pos_audit
from builders import syntax as trainer


class SyntaxTests(TestCase):
    def test_repeated_target_and_unavailable_category_abstain(self):
        model = ({}, {"wbook": [0, 4, 0, 0]})

        def guess(line, groups=("noun", "verb")):
            return syntax.preferred(model, "book", line, line, groups)

        self.assertEqual(guess("Please book a room."), "verb")
        self.assertIsNone(guess("Please book a room.", ("adj", "noun")))
        self.assertIsNone(guess("I book a book."))
        self.assertIsNone(guess("One book"))
        self.assertIsNone(guess("They made a booking."))
        self.assertIsNone(guess("Please book a room.", ("noun",)))

    def test_dictionary_evidence_can_resolve_rare_words(self):
        model = ({}, {"wquiet": [1, 0, 0, 0]})
        groups = {"noun": [({}, None)], "adj": [({}, None)]}
        args = ("quiet", "A quiet room.", "A quiet room.", groups, {"noun": -5})
        self.assertEqual(syntax.preferred(model, *args), "adj")
        model[0]["quiet"] = "NOUN"
        self.assertEqual(syntax.preferred(model, *args), "noun")

    def test_original_form_drives_the_prediction(self):
        scores = ({}, {"wbooks": [0, 4, 0, 0], "wbook": [5, 0, 0, 0]})
        pos = syntax.preferred(
            scores, "book", "She books a table.", "She book a table.", ["verb", "noun"]
        )
        self.assertEqual(pos, "verb")

    def test_unverified_files_are_ignored(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "syntax.json"
            self.assertIsNone(syntax.load(path))
            path.write_text("[{},{}]")
            self.assertIsNone(syntax.load(path))
            with self.assertRaises(ValueError):
                list(pos_audit.cases(path))
            (Path(tmp) / trainer.NAME).write_text("invalid")
            with self.assertRaises(ValueError):
                trainer.build(Path(tmp), Path(tmp))

    def test_exclude_repetitions_and_noncontent_words(self):
        lines = [
            "# text = We read a book and book tickets.",
            "2\tread\tread\tVERB\t_",
            "3\ta\ta\tDET\t_",
            "4\tbook\tbook\tNOUN\t_",
            "6\tbook\tbook\tVERB\t_",
            "7\ttickets\tticket\tNOUN\t_",
            "",
        ]
        rows = list(pos_audit.tokens(lines))
        self.assertEqual([(w, pos) for w, _, pos in rows], [("read", "verb"), ("tickets", "noun")])

    def test_optional_classifier(self):
        with LexCore(use_senses=False) as reader:
            self.assertIsNone(reader.syntax_model)
        with LexCore(use_senses=False, use_syntax=True) as reader:
            if not reader.syntax_model:
                self.skipTest("Optional syntax weights required")
            for word, sentence, pos in [
                ("lives", "He lives in Leeds.", "verb"),
                ("lives", "We saved three lives.", "noun"),
                ("leaves", "She leaves tomorrow.", "verb"),
                ("leaves", "The leaves turned red.", "noun"),
                ("rose", "The sun rose at six.", "verb"),
                ("rose", "The red rose was beautiful.", "noun"),
                ("fast", "He runs very fast.", "adv"),
                ("fast", "That is a fast car.", "adj"),
                ("abandoned", "They explored an abandoned factory.", "adj"),
                ("abandoned", "He abandoned the car.", "verb"),
            ]:
                with self.subTest(word=word, sentence=sentence):
                    self.assertEqual(reader.lookup(word, context=sentence)["groups"][0]["pos"], pos)
