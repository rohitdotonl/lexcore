import json
import unittest
from unittest.mock import patch
from lexcore import LexCore, core, discovery
from lexcore.alignment import align


class StudyTest(unittest.TestCase):
    def setUp(self):
        self.engine = LexCore()
        self.addCleanup(self.engine.close)

    def test_card_keeps_selected_sense(self):
        result = self.engine.lookup("bank", context="river")
        sense = result["groups"][0]["senses"][0]
        card = self.engine.study("bank", sense_id=sense["id"])["card"]
        self.assertEqual(sense["id"], card["sense"]["id"])
        self.assertIsNone(self.engine.study("bank", sense_id="unknown")["card"])
        self.assertIsNone(self.engine.study("bank", pos="invalid")["card"])
        self.assertNotIn("private phrase", json.dumps(self.engine.study("bank", context="private phrase")))

    def test_study_material(self):
        if self.engine.data_profile != "enriched":
            self.skipTest("Needs enriched examples")
        for word, clue in (("fast", "speed"), ("objective", "goal"), ("leaflet", "paper")):
            with self.subTest(word=word):
                first = self.engine.lookup(word)["groups"][0]["senses"][0]
                self.assertIn(clue, first["definition"].lower())
        card = self.engine.study("depend")["card"]
        self.assertIn("depend on", [p["pattern"] for p in card["patterns"]])
        prompt = card["prompt"]
        self.assertIn("____", prompt["text"])
        text = prompt["text"]
        for answer in prompt["answers"]:
            text = text.replace("____", answer, 1)
        self.assertEqual(text, prompt["sentence"])
        self.assertIn("make a decision", self.engine.study("decision")["card"]["combinations"])
        self.assertIn("decide", [f["word"] for f in self.engine.study("decision")["card"]["family"]])
        self.assertIn("transitive", [g["label"] for g in self.engine.study("affect")["card"]["grammar"]])
        self.assertTrue(self.engine.study("quick")["card"]["alternatives"])

    def test_missing_synonym_does_not_run_spelling_search(self):
        from lexcore.study import alternatives
        sense = {"definition": "A printed work.", "synonyms": ["zzzxzzzx"],
                 "relationTargets": {}}
        with patch.object(core, "correct", side_effect=AssertionError):
            self.assertEqual(alternatives(self.engine, "book", "noun", sense), [])

    def test_alignment_rejects_ties(self):
        pairs = [({"definition": t, "synonyms": []}, {}) for t in
                 ("A covered railway station.", "A central railway station.")]
        candidate = ("simple", "A railway station.", [], [], [], {"railway", "station"})
        self.assertEqual(align(pairs, [candidate], core.keywords, "stop"), {})

    def test_search(self):
        if not self.engine.reverse("")["available"]:
            self.skipTest("No optional discovery index")
        for clue, target in (("fear of heights", "acrophobia"), ("study of birds", "ornithology"),
                             ("someone who repairs shoes", "cobbler"),
                             ("instrument for measuring temperature", "thermometer")):
            with self.subTest(clue=clue):
                rows = self.engine.reverse(clue, limit=5)["results"]
                self.assertIn(target, [r["word"] for r in rows])
                self.assertEqual(len(rows), len({r["word"] for r in rows}))
        self.assertEqual(self.engine.reverse('". ( *) -')["results"], [])
        for kwargs in ({"limit": 0}, {"limit": 51}, {"semantic": 1}):
            with self.assertRaises(ValueError):
                self.engine.reverse("bird", **kwargs)
        with self.assertRaises(ValueError):
            self.engine.reverse("b" * 513)

    def test_selected_definition_precedes_context_inference(self):
        for word in ("wanderlust", "bank"):
            with self.subTest(word=word):
                groups = self.engine.lookup(word)["groups"]
                for group in groups:
                    for sense in group["senses"][:2]:
                        definition = sense["definition"]
                        result = self.engine.lookup(word, context=definition)
                        self.assertEqual(result["groups"][0]["senses"][0]["definition"], definition)

    def test_reverse_context_matching(self):
        if self.engine.data_profile != "enriched":
            self.skipTest("Requires supplemental definitions")
        for word, gloss, clue in (("watch", "a small portable timepiece", "timepiece"),
                                  ("itch", "a strong restless desire", "desire"),
                                  ("yore", "time long past", "past")):
            with self.subTest(word=word):
                group = self.engine.lookup(word, context=gloss)["groups"][0]
                self.assertEqual(group["pos"], "noun")
                self.assertIn(clue, group["senses"][0]["definition"].lower())

    def test_unknown_description_without_index_evidence(self):
        self.assertEqual(self.engine.reverse("xyzqwrb zrfzzzz")["results"], [])

    def test_supplemental_match_requires_a_unique_part_of_speech(self):
        rows = [(src, pos, "ambiguous", [], [], []) for src, pos in
                (("simple", "noun"), ("wn", "verb"))]
        groups = {"noun": [], "verb": []}
        self.assertIsNone(core.select_supplement(groups, rows, "ambiguous", "test"))
        self.assertIsNone(core.select_supplement(groups, rows, "unrelated", "test"))

    def test_reverse_intent(self):
        if not self.engine.reverse("")["available"]:
            self.skipTest("No discovery index")
        for description, expected in (
            ("a person who cannot see", "blind"),
            ("study of birds", "ornithology"),
            ("government by the people", "democracy"),
            ("a person who makes bread", "baker"),
        ):
            with self.subTest(description=description):
                self.assertEqual(self.engine.reverse(description)["results"][0]["word"], expected)

    def test_semantic_fallback(self):
        if not self.engine.reverse("")["vectors"]:
            self.skipTest("Optional model is not installed")
        self.assertFalse(self.engine.reverse("weather", semantic=False)["vectors"])
        results = self.engine.reverse("strong desire to travel")["results"]
        self.assertIn("wanderlust", [row["word"] for row in results[:3]])
        if self.engine.data_profile == "enriched":
            query = "a large grey animal with a trunk"
            self.assertEqual(self.engine.reverse(query)["results"][0]["word"], "elephant")

    def test_linked_forms(self):
        if not self.engine.reverse("")["available"]:
            self.skipTest("No discovery index")
        if self.engine.data_profile == "enriched":
            forms = self.engine.lookup("write", pos="verb")["inflections"]
            self.assertTrue({"wrote", "written", "writing"} <= set(forms))
            self.assertFalse({"wroten", "writed"} & set(forms))
            self.assertIn("depend on", [r["word"] for r in self.engine.lookup("depend")["phrases"]])
            self.assertEqual(self.engine.reverse("fear of enclosed spaces")["results"][0]["word"],
                             "claustrophobia")
        self.assertEqual(self.engine.reverse("person who collects stamps")["results"][0]["word"],
                         "philatelist")

    def test_variant_safeguards(self):
        self.assertFalse(core.regional_variants("/riˈsaɪn/, /riˈzaɪn/"))
        self.assertFalse(core.regional_variants("/ˈkɔɹ/, /ˈkɔɹz/"))
        self.assertEqual(len(core.regional_variants("/ˈkɑtədʒ/, /ˈkɑtɪdʒ/")), 2)

    def test_inflected_phrases(self):
        for word in ("give", "gave"):
            reply = self.engine.lookup(word, context="I gave up coffee.")
            self.assertEqual(reply["expression"]["word"], "give up")
        if self.engine.data_profile == "enriched":
            for word in ("bank", "banked"):
                reply = self.engine.lookup(word, context="He banked on a quick recovery.")
                self.assertEqual(reply["expression"]["word"], "bank on")
                self.assertIn("rely", reply["expression"]["definition"])

    def test_selected_part_of_inflected_phrase(self):
        if self.engine.data_profile != "enriched":
            self.skipTest("Requires the enriched expressions")
        for word, line, expected in [
            ("bucket", "He kicked the bucket.", "kick the bucket"),
            ("hollow", "The words rang hollow.", "ring hollow"),
            ("off", "She turned the light off.", "turn off"),
            ("turned", "She turned the light off.", "turn off"),
            ("take", "I took my shoes off.", "take off"),
            ("looked", "We looked it up.", "look up"),
            ("put", "I put it out.", "put out"),
            ("talked", "They talked me out of it.", "talk out of"),
            ("back", "They back it up.", "back up"),
            ("woke", "They woke him up.", "wake up"),
        ]:
            with self.subTest(word=word):
                link = self.engine.lookup(word, context=line)["expression"]
                self.assertEqual(link["word"], expected)
                selected = self.engine.lookup(expected, context=link["definition"])
                self.assertEqual(selected["groups"][0]["senses"][0]["id"], link["id"])

    def test_inflected_idiom_does_not_vote_for_itself(self):
        if self.engine.data_profile != "enriched":
            self.skipTest("Needs the enriched idiom readings")
        for key in ("kicked", "bucket"):
            link = self.engine.lookup(key, context="He kicked the bucket.")["expression"]
            self.assertEqual(link["word"], "kick the bucket")
            self.assertIn("die", link["definition"].lower())

    def test_expression_uses_context(self):
        if self.engine.data_profile != "enriched":
            self.skipTest("Requires enriched readings")
        for sentence, clue in (("The plane took off.", "plane"),
                               ("I took my hat off.", "remove")):
            link = self.engine.lookup("took", context=sentence)["expression"]
            self.assertEqual(link["word"], "take off")
            self.assertIn(clue, link["definition"].lower())

    def test_object_gaps_and_boundaries(self):
        if self.engine.data_profile != "enriched":
            self.skipTest("Requires usage labels")
        for query, expected in [("turned the light off", "turn off"),
                                ("talked me out of", "talk out of"), ("wake him up", "wake up")]:
            entry = self.engine.lookup(query)
            self.assertEqual(entry["key"], expected)
            self.assertIn("separable", entry["groups"][0]["senses"][0]["tags"])
        for key, line, wrong in [("give", "We give. Up on the hill.", "give up"),
                                 ("look", "I look him after.", "look after"),
                                 ("put", "I put the book on the table.", "put on"),
                                 ("turn", "Turn it. Off we go.", "turn off")]:
            self.assertNotIn(wrong, self.engine.lookup(key, context=line)["expressions"])

    def test_explicit_separation_beats_a_competing_lemma(self):
        if self.engine.data_profile != "enriched":
            self.skipTest("Needs competing enriched phrases")
        result = self.engine.lookup("down", context="Do not let the delays grind you down.")
        self.assertEqual(result["expression"]["word"], "grind down")
        self.assertEqual(self.engine.lookup("laid him off")["key"], "lay off")
        for word in ("lay", "off"):
            result = self.engine.lookup(word, context="They lay it off.")
            self.assertEqual(result["expression"]["word"], "lay off")

    def test_pronouns_in_transitive_phrases_without_separation_labels(self):
        if self.engine.data_profile != "enriched":
            self.skipTest("Requires enriched usage labels")
        for query, expected in [("tripped him up", "trip up"), ("built it up", "build up"),
                                ("broke it apart", "break apart"), ("wrote it off", "write off")]:
            with self.subTest(query=query):
                result = self.engine.lookup(query)
                self.assertEqual(result["key"], expected)
                group = result["groups"][0]
                self.assertEqual(group["pos"], "verb")
                self.assertIn("transitive", group["senses"][0]["tags"])
                for word in (query.split()[0], query.split()[-1]):
                    link = self.engine.lookup(word, context=f"They {query}.")["expression"]
                    self.assertEqual(link["word"], expected)
                    self.assertEqual(link["pos"], "verb")
        for line in ("They tripped him up the hill.", "They tripped him up north.",
                     "They tripped him. Up ahead.", "They tripped him and ran up."):
            self.assertNotIn("trip up", self.engine.lookup("tripped", context=line)["expressions"])
        self.assertFalse(self.engine.lookup("tripped him up", exact=True).get("word"))

    def test_reference_keeps_headword_and_credit(self):
        if self.engine.data_profile != "enriched":
            self.skipTest("Needs Wiktionary spelling references")
        card = self.engine.study("shortlist")["card"]
        self.assertEqual(card["word"], "shortlist")
        self.assertEqual(card["sense"]["reference"]["word"], "short list")
        self.assertIn("candidates", card["recall"]["text"])
        self.assertIn("Alternative", card["sense"]["definition"])
        self.assertEqual(card["recall"]["source"], card["sense"]["reference"]["source"])

    def test_search_result_order_is_stable(self):
        if not self.engine.reverse("")["available"]:
            self.skipTest("No discovery index")
        for query in ("government by the people", "fear of heights", "someone who repairs shoes"):
            first = self.engine.reverse(query, limit=1)["results"]
            self.assertEqual(first, self.engine.reverse(query)["results"][:1])

    def test_stale_index(self):
        self.assertIsNone(discovery.open_index(self.engine.directory / "discovery.sqlite3", "obsolete"))

    def test_person_role_needs_more_than_a_word_ending(self):
        if self.engine.data_profile != "enriched" or not self.engine.reverse("")["available"]:
            self.skipTest("Requires enriched discovery index")
        for clue, answer in (("someone who cuts hair", "barber"),
                             ("a person who designs buildings", "architect")):
            self.assertEqual(self.engine.reverse(clue, limit=1)["results"][0]["word"], answer)

    def test_uncommon_words_search_without_vectors(self):
        if self.engine.data_profile != "enriched" or not self.engine.reverse("")["available"]:
            self.skipTest("Requires enriched discovery index")
        for clue, answer in (("fear of flying", "aviophobia"), ("fear of snakes", "ophidiophobia")):
            results = self.engine.reverse(clue, semantic=False)["results"]
            hit = next(item for item in results if item["word"] == answer)
            self.assertEqual(hit["source"], "wiktionary")
            opened = self.engine.lookup(answer, context=hit["definition"])
            self.assertEqual(opened["groups"][0]["senses"][0]["definition"], hit["definition"])
