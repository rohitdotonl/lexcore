"""Behavioural checks with invented words and sentences outside the scorecard."""

import re
import sqlite3
from pathlib import Path
from unittest import TestCase
from unittest.mock import Mock

from lexcore import context_evidence, contextual, defaults, discovery, reading_cues, spelling


def sense(line, score=0):
    return {"definition": "A waterproof covering for a floor.", "examples": [line],
            "exampleSources": {line: "source"}, "contextScore": score, "tags": ["countable"]}


class ReaderCues(TestCase):
    def test_multiple_readings_block_a_frame(self):
        pairs = [(sense("We have a tile."), i) for i in range(8)]
        pairs.extend((sense("Fit a tile over concrete."), i) for i in (8, 9))
        moved = context_evidence.shortlist_example(pairs, "tile", "Put the tile over concrete.", None)
        self.assertIsNone(moved)
        self.assertEqual(pairs[7][1], 7)

    def test_no_copied_sentence_or_generic_frame(self):
        line = "He placed the tile over concrete."
        pairs = [(sense("We have a tile."), i) for i in range(8)] + [(sense(line), 8)]
        for query in (line, "We found the tile on the road.", "tile over, concrete"):
            context_evidence.shortlist_example(pairs, "tile", query, None)
            self.assertEqual(pairs[7][1], 7)

    def test_overflow_candidate_keeps_prior(self):
        pairs = [(sense("We have a tile.", 10-i), i) for i in range(9)]
        pairs.append((sense("Fit a tile over concrete.", 0), 9))
        moved = context_evidence.shortlist_example(
            pairs, "tile", "We put the tile over concrete.", None)
        self.assertEqual(moved, 9)
        self.assertEqual(pairs[7][1], 9)
        self.assertEqual(pairs[7][0]["contextScore"], 0)

    def test_only_secondary_decisions_can_avoid_tie(self):
        model = contextual.LocalModel(Path("."))
        self.addCleanup(model.close)
        model.teacher = contextual.LocalModel(Path("."))
        model.teacher._query = Mock(return_value=[2, 4, 1, 0])
        model._query = Mock(return_value=[4, 4, 1, 0])
        args = ("line", ["a", "b", "c"])
        self.assertEqual(contextual.challenge(model, *args, 2), [4, 4, 1, 0])
        model.teacher._query.assert_not_called()
        model(*args)
        model.teacher._query.assert_called_once()
        preview = contextual.Preview(model)
        contextual.challenge(preview, "another", args[1], 1)
        self.assertTrue(preview.pending)

    def test_no_prior_for_uncorroborated_category(self):
        groups = [("noun", [(sense("A tile."), 0)]), ("verb", [(sense("We tile it."), 1)])]
        for levels in ({}, {"verb": "C2"}, {"verb": "B1", "noun": "A1"}):
            defaults.prefer_common_category("tilen", groups, {"tilen": "VERB"}, levels, set())
            self.assertEqual(groups[0][0], "noun")
        defaults.prefer_common_category("tilen", groups, {"tilen": "VERB"}, {"verb": "A2"}, set())
        self.assertEqual(groups[0][0], "verb")

    def test_usage_quotes_attested_text(self):
        line = "She placed a tile on the floor."
        item = sense(line)
        pattern = re.compile(r"\btile\b")
        notes = reading_cues.usage_examples(item, pattern, ["place tile", "tile on"])
        self.assertEqual({n["phrase"] for n in notes}, {"a tile", "tile on"})
        self.assertTrue(all(n["source"] == "source" and n["phrase"] in line for n in notes))
        item["exampleSources"][line] = "lexcore-ai"
        self.assertFalse(reading_cues.usage_examples(item, pattern, []))

    def test_clue_outside_answer(self):
        item = sense("A tile.")
        vague = reading_cues.cue_strength("tile", item, "I think this is a ____.")
        supported = reading_cues.cue_strength("tile", item, "A waterproof ____ protects the floor.")
        self.assertGreater(supported, vague)

    def test_edit_distance_one(self):
        for candidate in ("tile", "tiled", "tilles"):
            self.assertTrue(spelling.single_edit("tiles", candidate))
        self.assertFalse(spelling.single_edit("tiles", "tiels"))
        self.assertTrue(spelling.transposed("tiles", "tiels"))
        self.assertFalse(spelling.single_edit("tales", "titles"))
        self.assertFalse(spelling.single_edit("tales", "tales"))

    def test_contrast_requires_positive_evidence_for_both_readings(self):
        selected = dict(sense("A tile."), id="a")
        other = dict(sense("Some tile."), id="b", tags=["uncountable"], source="dictionary")
        contrast, = reading_cues.contrasts(selected, [selected, other])
        self.assertEqual(contrast["otherSenseId"], "b")
        self.assertEqual(contrast["otherLabel"], "uncountable")
        for tags in ([], ["countable", "uncountable"], ["usually", "uncountable"]):
            other["tags"] = tags
            self.assertFalse(reading_cues.contrasts(selected, [other]))

    def test_reverse_falls_back_to_attested_irregular_forms(self):
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.executescript("""
            create table inflections (form, lemma);
            insert into inflections values ('teeth', 'tooth'), ('mice', 'mouse');
            create table neighbours (word, related);
            create virtual table meanings using fts5(word, pos, gloss, source);
            create virtual table extended using fts5(word, pos, gloss);
            insert into meanings values ('sample', 'noun', 'a mouse tooth', 'dictionary');
        """)
        self.assertEqual(discovery.retrieve(db, "mice teeth", 1, True)[0]["word"], "sample")
        self.assertEqual(discovery.retrieve(db, "mice teeth", 1, False), [])

    def test_abstention_and_truncation_do_not_bypass_fallback(self):
        model = contextual.LocalModel(Path("."))
        self.addCleanup(model.close)
        model.teacher = contextual.LocalModel(Path("."))
        model.teacher._query = Mock(return_value=None)
        model._query = Mock(side_effect=([4, 4, 1, 6], [4, 4, 0]))
        for line in ("uncertain", "truncated"):
            contextual.challenge(model, line, ["a", "b", "c"], 2)
        self.assertEqual(model.teacher._query.call_count, 2)
