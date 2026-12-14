"""Development diagnostic for primary expression links in enriched data."""
import unittest
from unittest.mock import patch

from lexcore import LexCore, core


VERBS = [
    ("came", "come up with", "We came up with a cheaper design."),
    ("ran", "run out of", "They ran out of fuel before dawn."),
    ("looked", "look forward to", "I looked forward to seeing my cousins."),
    ("put", "put off", "The long wait put him off."),
    ("turned", "turn down", "She turned the offer down politely."),
    ("puts", "put up with", "Nobody puts up with that noise for long."),
    ("got", "get away with", "He got away with cheating again."),
    ("talked", "talk out of", "They talked me out of leaving school."),
    ("broke", "break down", "Our van broke down near the station."),
    ("called", "call off", "The referee called the match off."),
    ("gave", "give up", "He gave up smoking last spring."),
    ("turned", "turn down", "She turned down a generous offer."),
    ("wrote", "write off", "We wrote the debt off last year."),
    ("looked", "look up", "I looked the answer up online."),
    ("took", "take off", "She took her coat off at the door."),
    ("picked", "pick up", "I picked them up at noon."),
    ("brought", "bring up", "He brought the issue up during lunch."),
    ("ended", "end up", "They ended up staying overnight."),
    ("ran", "run out of", "We ran completely out of milk."),
    ("looking", "look forward to", "I am looking forward eagerly to the concert."),
]

IDIOMS = [
    ("kicked", "kick the bucket", "The old miser finally kicked the bucket."),
    ("broke", "break the ice", "She broke the ice with a funny story."),
    ("spilled", "spill the beans", "Someone spilled the beans about the surprise."),
    ("missed", "miss the boat", "We missed the boat on cheap shares."),
    ("hit", "hit the sack", "We hit the sack after a long shift."),
    ("sitting", "sit on the fence", "They were sitting on the fence about the merger."),
    ("bit", "bite off more than one can chew", "He bit off more than he could chew."),
    ("bit", "bite one's tongue", "I bit my tongue instead of arguing."),
    ("lost", "lose one's cool", "She lost her cool at the hearing."),
    ("changed", "change one's mind", "We changed our minds about moving."),
    ("put", "put one's foot down", "Dad put his foot down over the cost."),
    ("kept", "keep one's cool", "They kept their cool under pressure."),
    ("let", "let the cat out of the bag", "He let the cat out of the bag about the party."),
    ("threw", "throw in the towel", "The company finally threw in the towel."),
    ("took", "take the plunge", "She took the plunge and opened a cafe."),
    ("hit", "hit the nail on the head", "Your analysis hit the nail on the head."),
    ("cut", "cut corners", "They cut corners to save money."),
    ("burned", "burn the midnight oil", "We burned the midnight oil before exams."),
    ("saw", "see eye to eye", "They rarely saw eye to eye on taxes."),
    ("held", "hold one's tongue", "She held her tongue throughout the meeting."),
]

LITERAL = [
    ("put", "I put the book on the table."),
    ("kicked", "The child kicked the heavy bucket across the yard."),
    ("turned", "We turned down the quiet street."),
    ("walked", "We walked down the narrow path."),
    ("ran", "She ran up the steep hill."),
    ("drove", "We drove through the tunnel at noon."),
    ("looked", "He looked up the chimney for soot."),
    ("turned", "He turned into the driveway."),
    ("walked", "They walked across the bridge at dusk."),
    ("went", "She went down the stairs slowly."),
    ("kicked", "He kicked the bucket across the yard."),
    ("broke", "She broke the ice with a hammer."),
    ("spilled", "He spilled the beans onto the kitchen floor."),
    ("sat", "The sparrow sat on the fence beside the gate."),
    ("hit", "The boxer hit the sack with his fist."),
    ("placed", "I placed the vase on the shelf."),
    ("carried", "He carried the suitcase up the stairs."),
    ("pushed", "We pushed the cart down the ramp."),
    ("threw", "The boy threw a stone into the lake."),
    ("set", "She set the glass on the counter."),
]


class PhraseLinks(unittest.TestCase):
    def test_primary_links(self):
        with LexCore(use_senses=False) as engine:
            if engine.data_profile != "enriched":
                self.skipTest("Needs enriched expressions")
            for cases in (VERBS, IDIOMS, LITERAL):
                self.assertEqual(len(cases), 20)
                for word, *expected, line in cases:
                    with self.subTest(line=line):
                        link = engine.lookup(word, context=line).get("expression", {})
                        self.assertEqual(link.get("word"), next(iter(expected), None))

    def test_dictionary_templates_and_complete_targets(self):
        with LexCore(use_senses=False) as engine:
            if engine.data_profile != "enriched":
                self.skipTest("Needs enriched expressions")
            for fragment, phrase in [
                ("bit off more than he could chew", "bite off more than one can chew"),
                ("changed our minds", "change one's mind"),
                ("put his foot down", "put one's foot down"),
                ("looked forward eagerly to", "look forward to"),
                ("ran completely out of", "run out of"),
            ]:
                with self.subTest(fragment=fragment):
                    self.assertEqual(engine.lookup(fragment)["key"], phrase)
            for phrase, fragment, gap in [
                ("talk out of", "talked him out of", True),
                ("come up with", "came up with", False),
                ("look forward to", "looked forward eagerly to", False),
                ("run out of", "ran completely out of", False),
            ]:
                line = f"They {fragment} it."
                self.assertEqual(core.phrase_target(engine.db, phrase, line),
                                 (f"They *{fragment}* it.", gap))
            for line in ("They came up. With what?", "They came up with it and came up with more.",
                         "They came family up with it.", "They came him up with it."):
                self.assertEqual(core.phrase_target(engine.db, "come up with", line), ("", False))

    def test_selection_inside_expression_and_literal_contrasts(self):
        with LexCore(use_senses=False) as engine:
            if engine.data_profile != "enriched":
                self.skipTest("Needs enriched expressions")
            for word, line, phrase in [
                ("got", "They got their acts together.", "get one's act together"),
                ("lived", "He lived and learned.", "live and learn"),
                ("dark", "They left us in the dark about the sale.", "in the dark"),
                ("foot", "She put her foot down over the cost.", "put one's foot down"),
                ("of", "They talked him out of it.", "talk out of"),
                ("ice", "He broke the ice with a joke.", "break the ice"),
                ("turned", "She turned down the volume.", "turn down"),
            ]:
                with self.subTest(line=line):
                    link = engine.lookup(word, context=line)["expression"]
                    self.assertEqual(link["word"], phrase)
                    entry = engine.lookup(phrase, context=link["definition"])
                    self.assertIn(link["id"], {s["id"] for g in entry["groups"] for s in g["senses"]})
            for word, line in [("ice", "He broke the ice with an axe."),
                               ("turned", "She turned down a narrow road."),
                               ("bucket", "He kicked the bucket into the shed.")]:
                self.assertNotIn("expression", engine.lookup(word, context=line))

    def test_only_confirmed_idiom_heads_can_skip_independent_word_pass(self):
        with LexCore() as engine:
            if engine.data_profile != "enriched" or not engine.sense_model:
                self.skipTest("Needs enriched phrase labels and the sentence model")
            for word, line, options, score_word in [
                ("spilled", "She spilled the beans about the party.", {}, False),
                ("spilled", "She spilled the beans.", {"span": (4, 11)}, True),
                ("spilled", "She spilled the beans.", {"pos": "verb"}, True),
                ("attached", "I am attached to my pets.", {}, True),
                ("spilled", "She spilled the beans. We laughed.", {}, True),
            ]:
                with self.subTest(line=line, options=options), patch.object(core, "lookup", wraps=core.lookup) as lookup:
                    engine.lookup(word, context=line, **options)
                    call = next(c for c in lookup.call_args_list if c.args[1] == word)
                    self.assertIs(call.kwargs["sense_model"], engine.sense_model if score_word else None)
