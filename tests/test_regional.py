"""Regional spelling pointers must not replace local readings."""
import unittest
from lexcore import LexCore, core
from builders.regional_audit import audit


class RegionalTest(unittest.TestCase):
    def setUp(self):
        self.engine = LexCore()
        self.addCleanup(self.engine.close)
        if self.engine.data_profile != "enriched":
            self.skipTest("Requires regional spelling pointers")

    def test_first_readings(self):
        counts = audit(self.engine)
        self.assertEqual(counts["pairs"], len(core.REGIONAL))
        self.assertEqual(counts["opposite label"], 0)
        self.assertEqual(counts["redirects"], 0)
        self.assertGreaterEqual(counts["both IPA"], 128)

    def test_borrowed_labels_and_distinct_words(self):
        for key, expected in (("colour", "noun"), ("color", "noun"),
                              ("cheque", "noun"), ("check", "verb")):
            self.assertEqual(self.engine.lookup(key)["groups"][0]["pos"], expected)
        sense = self.engine.lookup("realise")["groups"][0]["senses"][0]
        self.assertIn("US", sense["sourceTags"])
        self.assertNotIn("US", sense["tags"])

    def test_preserve_local_senses(self):
        senses = self.engine.lookup("theatre", pos="noun")["groups"][0]["senses"]
        self.assertIn("stage", senses[0]["definition"])
        self.assertTrue(any("cinema" in s["definition"] for s in senses))
        units = self.engine.lookup("liter", pos="noun")["groups"][0]["senses"]
        self.assertIn("cubic", units[0]["definition"])
        self.assertFalse(any("Chilean tree" in s["definition"] for s in units))

    def test_examples_preserve_recorded_spelling(self):
        result = self.engine.lookup("honour", pos="verb")
        forms = self.engine.example_forms(result)[0]
        self.assertIn("honored", forms)
        self.assertEqual(len(forms), len(set(forms)))
        card = self.engine.study("honour", pos="verb")["card"]
        self.assertEqual(card["sense"]["sourceSpelling"], "honor")
        self.assertIn("honored", card["prompt"]["answers"])
        self.assertNotIn("honored", card["prompt"]["text"])

    def test_qualified_pointer_ignores_order_and_abstains_on_ties(self):
        incoming = [({"definition": "Alternative form of example, tropical fruit."}, {})]
        fruit = ({"definition": "A tropical fruit."}, {})
        tree = ({"definition": "A hardwood tree."}, {})
        for variants in ([tree, fruit], [fruit, tree]):
            self.assertEqual(core.qualified_readings(incoming, variants, "example"), [fruit])
        self.assertFalse(core.qualified_readings(incoming, [fruit, fruit], "example"))

    def test_suffix_is_only_a_candidate(self):
        for word in ("advertise", "capsise", "prise", "unionize"):
            with self.subTest(word=word):
                self.assertFalse(self.engine.lookup(word, exact=True)["variant"])

    def test_explicit_links_in_both_directions(self):
        for uk, us in (("optimisation", "optimization"), ("strategise", "strategize"),
                       ("familiarise", "familiarize")):
            left = self.engine.lookup(uk, exact=True)
            right = self.engine.lookup(us, exact=True)
            self.assertEqual((left["variant"], right["variant"]), (us, uk))
            a, b = [r["groups"][0]["senses"][0] for r in (left, right)]
            self.assertEqual(a["definition"], b["definition"])
            self.assertEqual(a["sourceSpelling"], us)
            self.assertNotEqual(a["id"], b["id"])

    def test_preserve_local_examples_and_pronunciation(self):
        sense = self.engine.lookup("academisation", exact=True)["groups"][0]["senses"][0]
        self.assertTrue(sense["examples"])
        for line in sense["examples"]:
            self.assertIn(line, sense["exampleSources"])
        for key in ("conceptualise", "vectorize"):
            regions = self.engine.lookup(key, exact=True)["regions"]
            self.assertEqual({r["region"] for r in regions if r["ipa"]}, {"UK", "US"})

    def test_supplement_needs_exact_sound_and_stress(self):
        raw = "/ɹiˈsaɪn/, /ɹiˈzaɪn/, /ɹɪˈzaɪn/"
        self.assertEqual(core.attested_ipa(raw, {"UK": "/ɹɪ.ˈzaɪn/"}), "/ɹɪˈzaɪn/")
        self.assertFalse(core.attested_ipa(raw, {"UK": "/ˈɹɪzaɪn/"}))
        self.assertFalse(core.attested_ipa(raw, {"UK": "/ɹiˈsaɪn/", "": "/ɹiˈzaɪn/"}))
        self.assertFalse(core.attested_ipa(raw, {"UK": "/ɹɪˈsaɪn/"}))
        self.assertEqual(self.engine.pronounce("resign", "US")["regions"][0]["ipa"], "/ɹɪˈzaɪn/")

    def test_matching_contexts_share_evidence_but_keep_local_data(self):
        sentence = "She was the {} to win the race."
        rankings = []
        for word in ("favourite", "favorite"):
            lookup = self.engine.lookup(word, exact=True, context=sentence.format(word))
            group = lookup["groups"][0]
            senses = group["senses"]
            rankings.append([(s["definition"], s["contextScore"]) for s in senses])
            original = self.engine.lookup(word, exact=True, pos=group["pos"])["groups"][0]
            self.assertEqual({s["id"] for s in senses}, {s["id"] for s in original["senses"]})
            self.assertEqual(lookup["key"], word)
            for s in senses:
                local = next(x for x in original["senses"] if x["id"] == s["id"])
                self.assertEqual(local["regions"], s["regions"])
                self.assertEqual(local["examples"], s["examples"])
        self.assertEqual(rankings[0], rankings[1])

    def test_skip_repeated_or_contrasting_spellings(self):
        def rewrite(text):
            return core.paired_sentence("colour", "color", text)
        self.assertEqual(rewrite("Colour the drawing."), "color the drawing.")
        for sentence in ("Colour and color.", "What colour is that colour?",
                         "Her colourful book.", "The color of the paper."):
            self.assertFalse(rewrite(sentence))

    def test_contrastive_homographs_cannot_share_scores(self):
        def entry(gloss, score):
            return {"definition": gloss, "contextScore": score}
        pairs = [(entry("first", 6), None), (entry("second", 1), None)]
        for other in (dict(pos="verb", senses=[entry("second", 14), entry("first", 1)]),
                      dict(pos="noun", senses=[entry("third", 14), entry("first", 1)]),
                      dict(pos="noun", senses=[entry("second", 14)])):
            core.share_scores("noun", pairs, other)
            self.assertEqual([s["contextScore"] for s, _ in pairs], [6, 1])
        core.share_scores("noun", pairs, dict(pos="noun", senses=[
            entry("second", 14), entry("first", 1)]))
        self.assertEqual([s["definition"] for s, _ in pairs], ["second", "first"])
        self.assertEqual([s["contextScore"] for s, _ in pairs], [7.5, 3.5])

    def test_offence_stress_tracks_reading(self):
        for word in ("offence", "offense"):
            senses = self.engine.lookup(word, pos="noun")["groups"][0]["senses"]
            sport = next(s for s in senses if "team dedicated to scoring" in s["definition"])
            rows = self.engine.pronounce(word, context=sport["definition"])["regions"]
            self.assertEqual([r["ipa"] for r in rows], ["/ˈɒfɛns/", "/ˈɑːfɛns/"])
            self.assertFalse(any(r["recording"] for r in rows))
            default = self.engine.pronounce(word)["regions"]
            self.assertEqual([r["ipa"] for r in default], ["/əˈfɛns/", "/əˈfɛns/"])
