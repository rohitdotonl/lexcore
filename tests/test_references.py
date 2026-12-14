import unittest

from lexcore import LexCore, vocabulary


class ReferenceTests(unittest.TestCase):
    def test_parent_definition_keeps_original_reading(self):
        with LexCore() as reader:
            if not reader._parent_path:
                self.skipTest("Requires the optional parent index")
            def first(**options):
                return reader.lookup("legislator", **options)["groups"][0]["senses"][0]
            original = first(fields=["definition"])
            display = first(fields=["displayDefinition"])
            full = first()
            self.assertEqual(original["id"], display["id"])
            self.assertEqual(original["definition"], full["definition"])
            self.assertNotIn("parentDefinition", display)
            self.assertIn(full["parentDefinition"].rstrip("."), display["displayDefinition"])
            self.assertTrue(display["displayDefinition"].endswith(original["definition"]))
            self.assertNotIn("displayDefinition", original)

    def test_display_is_limited_to_source_fragments(self):
        def render(text):
            return vocabulary.display_definition(dict(definition=text, source="wiktionary"),
                                                 "A general description.")
        self.assertEqual(render("A period of ten years , particularly"), "A period of ten years.")
        self.assertEqual(render("Such a person."), "A general description. Such a person.")
        self.assertIsNone(render("A complete, separate reading."))
        self.assertIsNone(render("Such that both sides are equal."))

    def test_supporting_term_is_exact_and_optional(self):
        with LexCore() as reader:
            if reader.data_profile != "enriched":
                self.skipTest("Requires Wiktionary")
            for word, target in (("visibility", "visible"), ("unusually", "unusual")):
                entry = reader.lookup(word, fields=["glossReading"])
                sense = entry["groups"][0]["senses"][0]
                self.assertEqual(set(sense), {"id", "glossReading"})
                link = sense["glossReading"]
                self.assertEqual(link["word"], target)
                other = reader.lookup(target, exact=True, pos="adj")["groups"][0]["senses"][0]
                for key in ("id", "definition", "source"):
                    self.assertEqual(link[key], other[key])
                plain = reader.lookup(word, fields=["definition"])
                self.assertNotIn("glossReading", plain["groups"][0]["senses"][0])
            for line in ("In a light way.", "In an unusual manner, especially at work."):
                self.assertIsNone(vocabulary.gloss_reading(reader.db, "test", "adv", {"definition": line}))

    def test_supporting_terms_keep_negation_and_follow_resolved_spellings(self):
        with LexCore() as engine:
            if engine.data_profile != "enriched":
                self.skipTest("Requires Wiktionary")
            for word, target, category in (
                ("palaeontologist", "paleontology", "noun"),
                ("paleontologist", "paleontology", "noun"),
                ("ungrandiloquent", "grandiloquent", "adj"),
                ("lagoonless", "lagoon", "noun"),
                ("olfactometrically", "olfactometry", "noun"),
            ):
                with self.subTest(word=word):
                    sense = engine.lookup(word)["groups"][0]["senses"][0]
                    link = sense["glossReading"]
                    self.assertEqual((link["word"], link["pos"]), (target, category))
                    target_sense = engine.lookup(target, pos=category)["groups"][0]["senses"][0]
                    self.assertEqual(link["id"], target_sense["id"])
                    self.assertNotEqual(sense["definition"], link["definition"])
            for line in ("Not light.", "Not ratable.", "Not bright, unless heated.", "Without a bank."):
                self.assertIsNone(vocabulary.gloss_reading(engine.db, "example", "adj", {"definition": line}))

    def test_optional_participle_requires_a_visible_verb_target(self):
        with LexCore() as reader:
            if not reader.syntax_model or reader.data_profile != "enriched":
                self.skipTest("Requires syntax and Wiktionary")
            sentence = "People began stockpiling food and water."
            first, verb = reader.lookup("stockpiling", context=sentence)["groups"]
            self.assertEqual(first["pos"], "noun")
            form = verb["senses"][0]
            self.assertEqual(first["formAlternativeId"], form["id"])
            self.assertEqual(form["baseWord"], "stockpile")
            self.assertEqual(form["baseReading"]["word"], "stockpile")
            for options in (dict(offset=1), dict(pos="noun"), dict(fields=["definition"]),
                            dict(context=""), dict(context="People began buying food.")):
                groups = reader.lookup("stockpiling", **{"context": sentence, **options})["groups"]
                self.assertNotIn("formAlternativeId", groups[0])

    def test_ambiguous_target_needs_unique_reverse_evidence(self):
        first = {"synonyms": []}
        other = {"synonyms": ["Bike"]}
        self.assertIs(vocabulary.referenced_reading("bike", [first, other]), other)
        self.assertIsNone(vocabulary.referenced_reading("bike", [first, first]))
        self.assertIsNone(vocabulary.referenced_reading("bike", [other, other]))
        self.assertIs(vocabulary.referenced_reading("bike", [first]), first)

    def test_qualified_text_is_not_an_unqualified_link(self):
        for line in (
            "Ellipsis of web browser, especially on mobile.",
            "Not a clipping of a word.",
            "Clipping of examination; a school test.",
            "Abbreviation of A. Another sense.",
        ):
            self.assertIsNone(vocabulary.SHORT_FORM.fullmatch(line))

    def test_base_reading_keeps_the_verb_and_sentence(self):
        with LexCore() as reader:
            if not reader.grammar_weights or not reader._vectors():
                self.skipTest("Requires the enriched vector profile")
            sentence = "He broke the glass."
            result = reader.lookup("broke", context=sentence)
            sense = result["groups"][0]["senses"][0]
            self.assertEqual(sense["baseWord"], "break")
            self.assertEqual(sense["baseReading"]["pos"], "verb")
            self.assertIn("fracture", sense["baseReading"]["definition"])
            self.assertEqual(sense["definition"], "simple past of break")
            projected = reader.lookup("broke", context=sentence, fields=["definition"])
            self.assertNotIn("baseReading", projected["groups"][0]["senses"][0])
            for text in ("", "He broke it and broke it again.", "The glass was fragile."):
                entry = reader.lookup("broke", context=text)
                self.assertFalse(any("baseReading" in s for g in entry["groups"] for s in g["senses"]))

    def test_preserve_short_form_and_exact_reading(self):
        with LexCore() as reader:
            if reader.data_profile != "enriched":
                self.skipTest("Requires Wiktionary forms")
            for word, target in (
                ("browser", "web browser"),
                ("bike", "bicycle"),
                ("ad", "advertisement"),
            ):
                result = reader.lookup(word)
                sense = next(
                    s
                    for s in result["groups"][0]["senses"]
                    if s.get("reference", {}).get("word") == target
                )
                self.assertIn(target, sense["definition"])
                reference = sense["reference"]
                linked = reader.study(target, sense_id=reference["id"])["card"]["sense"]
                self.assertEqual(linked["definition"], reference["definition"])
                self.assertEqual(linked["source"], reference["source"])
                self.assertNotEqual(sense["id"], reference["id"])
            self.assertNotIn("reference", reader.lookup("math")["groups"][0]["senses"][0])
