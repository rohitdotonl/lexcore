import unittest

from builders.linked_sense_audit import cases


def reading(sid, line, linked=False, source="wiktionary"):
    return dict(id=sid, definition="Clipping of long form." if linked else "Another reading.",
                examples=[line], exampleSources={line: source}, reference={"word": "long form"} if linked else None)


class LinkedSenseAudit(unittest.TestCase):
    def test_multiple_targets_do_not_multiply_competing_sentences(self):
        senses = [reading("a", "We use this term here.", True),
                  reading("b", "They use this term elsewhere.", True),
                  reading("c", "A term lasts ten weeks.")]
        self.assertEqual([linked for _, _, linked in cases("term", senses)], [True, True, False])

    def test_shared_or_ai_material_cannot_supply_the_answer(self):
        senses = [reading("a", "We use this term here.", True),
                  reading("b", "WE USE THIS TERM HERE."),
                  reading("c", "A term lasts ten weeks.", source="lexcore-ai")]
        self.assertEqual(list(cases("term", senses)), [])

    def test_expansion_only_changes_the_prompt_and_restores_on_error(self):
        from unittest.mock import patch
        from lexcore import contextual, vocabulary
        from builders.linked_sense_audit import experiment

        sense = reading("a", "We use this term here.", True)
        original = sense["definition"]
        pairs = [(sense, {"pos": "noun"})]
        target = dict(label="long form", definition="A form for recording transactions.")

        class Reader:
            db = None

        with patch.object(vocabulary, "reference", return_value=target), \
                patch.object(contextual, "rank_sentence", side_effect=lambda *_: sense["definition"]), \
                experiment(Reader(), "overlap"):
            def prompt(line):
                return contextual.rank_sentence(None, pairs, "term", line, line)

            self.assertEqual(prompt("A term for recording payments."), "long form: " + target["definition"])
            self.assertEqual(sense["definition"], original)
            self.assertEqual(prompt("The school term starts tomorrow."), original)
        with patch.object(vocabulary, "reference", return_value=target), \
                patch.object(contextual, "rank_sentence", side_effect=RuntimeError), \
                experiment(Reader(), "expand"):
            with self.assertRaises(RuntimeError):
                contextual.rank_sentence(None, pairs, "term", "", "")
        self.assertEqual(sense["definition"], original)
