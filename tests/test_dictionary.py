import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from lexcore import LexCore, audio, data_path


class EngineTest(unittest.TestCase):
    def test_long_s_does_not_demote_everyday_sentences(self):
        from lexcore import core

        plain = "She walks to work on sunny days."
        old = "She walkſ to work on a fair day."
        self.assertFalse(core.LESS_READABLE.search(plain))
        self.assertTrue(core.LESS_READABLE.search(old))
        self.assertTrue(core.LESS_READABLE.search("THOU art welcome here."))
        sense = dict(source="wiktionary", exampleSources={old: "editorial"},
                     examples=["a walk home", old, plain])
        core.normalize_examples(sense, "walk")
        self.assertEqual(core.reading_examples(sense), [plain, "a walk home", old])
        self.assertEqual(sense["exampleSources"][old], "editorial")

    def test_editorial_pointers_are_not_example_sentences(self):
        from lexcore import core

        valid = ["For example, June is usually warm.", "See the sun rise in June.",
                 "https://example.org is a URL.", "She said: June is here."]
        sense = dict(source="wiktionary", synonyms=[], antonyms=[],
                     exampleSources={"  " + valid[0]: "editorial"},
                     examples=["For quotations using this term, see Citations:June.",
                               "See Citations:June", "See also: July", "Former name: June",
                               "Alternative forms: June", "Pitch contour: low", "https://example.org",
                               "See also quotations under June.", "  " + valid[0], *valid[1:]])
        core.normalize_examples(sense, "june")
        self.assertCountEqual(sense["examples"], valid)
        self.assertCountEqual(sense["exampleSources"], valid)
        self.assertEqual(sense["exampleSources"][valid[0]], "editorial")

    def setUp(self):
        self.d = LexCore()
        self.addCleanup(self.d.close)

    def test_study_examples(self):
        for word in ("obdurate", "reticence", "equanimity", "ubiquitous"):
            with self.subTest(word=word):
                sense = self.d.lookup(word, example_limit=3)["groups"][0]["senses"][0]
                self.assertEqual(len(set(sense["examples"])), 3)
                for example in sense["examples"]:
                    self.assertRegex(example.casefold(), rf"\b{word}\b")
                    self.assertEqual(sense["exampleSources"][example], "editorial")

    def test_empty_gloss_is_not_a_reading(self):
        from lexcore import core

        empty = {"definition": "."}
        real = {"definition": "A valid reading."}
        rows = [("test", json.dumps({"pos": "noun", "senses": [empty]})),
                ("test", json.dumps({"pos": "verb", "senses": [empty, real]}))]
        self.assertEqual(core.decoded_entries(rows), [
            {"spelling": "test", "pos": "verb", "senses": [real]}])
        with patch.object(core, "entry_rows", return_value=rows[:1]):
            self.assertEqual(self.d.lookup("test", exact=True)["match"], "missing")
            self.assertEqual(core.suggestions(self.d.db, ["test", "test phrase"]),
                             {"suggestions": [], "parts": {}})

    def test_public_api(self):
        result = self.d.lookup("dictionary", limit=1)
        self.assertEqual(result["key"], "dictionary")
        self.assertTrue(result["groups"][0]["senses"][0]["definition"])
        self.assertIn("affect", self.d.suggest("affe")["suggestions"])
        self.assertEqual(self.d.lookup("mice")["key"], "mouse")
        self.assertTrue(self.d.study_words())
        self.assertIn("give", self.d.example_forms(self.d.lookup("give up"))[0])
        with self.assertRaises(ValueError):
            self.d.suggest("test", 2**80)
        if self.d.data_profile == "oewn":
            self.assertEqual(result["groups"][0]["senses"][0]["source"], "oewn")
            self.assertEqual(result["regions"][0]["ipaSource"], "oewn")
            self.assertIsNone(result["zipf"])
            # The sample in tests/sample.py is far smaller than a release.
            if self.d.db.execute("select count(*) from usage_hints").fetchone()[0] > 1000:
                self.assertGreater(len(self.d.study_words()), 1000)

    def test_first_letter_suggestions(self):
        for initial in ("A", "s", "f", "z"):
            result = self.d.suggest(initial, limit=5)
            words = result["suggestions"]
            self.assertEqual(len(set(words)), 5)
            for word in words:
                self.assertTrue(word.startswith(initial.lower()))
                self.assertTrue(result["parts"][word])
        self.assertFalse(self.d.suggest("")["suggestions"])

    def test_transposition_correction(self):
        from lexcore.spelling import correct, transposed

        self.assertTrue(transposed("teh", "the"))
        self.assertTrue(transposed("recieve", "receive"))
        self.assertFalse(transposed("the", "the"))
        self.assertFalse(transposed("tea", "the"))
        self.assertEqual(correct(self.d.db, "fxo", 3)[0], "fox")
        # The compact Wordnet vocabulary omits the article "the".
        if self.d.data_profile == "enriched":
            self.assertEqual(correct(self.d.db, "teh", 3)[0], "the")
        self.assertEqual(correct(self.d.db, "recieve", 3)[0], "receive")

    def test_cli_span(self):
        from lexcore.__main__ import parse_span

        self.assertEqual(parse_span("0:3"), [0, 3])
        with self.assertRaises(ValueError):
            parse_span("0-3")

    def test_legacy_import(self):
        from dictionary import Dictionary
        from dictionary.audio import synthesize

        self.assertIs(Dictionary, LexCore)
        self.assertIs(synthesize, audio.synthesize)

    def test_readonly(self):
        with self.assertRaises(sqlite3.OperationalError):
            self.d.db.execute("create table scratch(x)")
        for table in ("main", "meta"):
            self.assertEqual(
                self.d.db.execute(f"pragma {table}.quick_check").fetchone(), ("ok",)
            )

    def test_morphology(self):
        if self.d.data_profile == "oewn":
            for form, head in (("mice", "mouse"), ("went", "go"), ("took", "take")):
                self.assertEqual(self.d.lookup(form)["key"], head)
            return
        for word, root in [
            ("went", "go"),
            ("mice", "mouse"),
            ("teeth", "tooth"),
            ("bigger", "big"),
            ("took", "take"),
            ("swam", "swim"),
            ("better", "better"),
        ]:
            self.assertEqual(self.d.lookup(word)["key"], root)
        self.assertEqual(self.d.lookup("mice", exact=True)["key"], "mice")
        self.assertIn("plural", self.d.analyze("mice")["forms"][0]["tags"])
        self.assertEqual(self.d.analyze("running")["lemmas"][0]["lemma"], "run")

    def test_phrases(self):
        if self.d.data_profile == "oewn":
            self.assertEqual(self.d.lookup("give up")["key"], "give up")
            self.assertEqual(self.d.lookup("giveup")["key"], "give up")
            return
        for query, key in [
            ("“Broke the ice!”", "break the ice"),
            ("running out of time", "run out of time"),
            ("took it for granted", "take for granted"),
            ("breaktheice", "break the ice"),
            ("gave up", "give up"),
        ]:
            self.assertEqual(self.d.lookup(query)["key"], key)
        self.assertIn(
            "break the ice",
            self.d.lookup("break", context="We break the ice.")["expressions"],
        )

    def test_spelling(self):
        if self.d.data_profile == "oewn":
            self.assertEqual(self.d.lookup("affec")["suggestions"][0], "affect")
            return
        self.assertEqual(self.d.lookup("recieve")["word"], "receive")
        self.assertEqual(self.d.lookup("colour")["variant"], "color")
        for word, target in [
            ("affec", "affect"),
            ("runnning", "running"),
            ("accomodashion", "accommodation"),
        ]:
            self.assertEqual(self.d.lookup(word)["suggestions"][0], target)
        self.assertIn("affect", self.d.suggest("affe")["suggestions"])

    def test_context(self):
        if self.d.data_profile == "oewn":
            for clue, text in (("river", "water"), ("deposited cash", "financial")):
                result = self.d.lookup("bank", context=clue)
                self.assertIn(text, result["groups"][0]["senses"][0]["definition"])
            return
        for word, context, fragment in [
            ("bank", "We sat on the river bank.", "watercourse"),
            ("bank", "I deposited cash at the bank.", "borrow money"),
            ("charge", "Please charge my phone.", "battery"),
            ("lead", "She will lead the team.", "authority"),
            ("lead", "The lead pipes are old.", "metal element"),
            ("bass", "They caught a bass.", "freshwater fish"),
        ]:
            s = self.d.lookup(word, context=context)["groups"][0]["senses"][0]
            self.assertIn(fragment, s["definition"])
        river = self.d.lookup("bank", context="the river bank")["groups"][0]["senses"][
            0
        ]
        finance = self.d.lookup("bank", context="cash deposit")["groups"][0]["senses"][
            0
        ]
        self.assertEqual(len(river["examples"]), 3)
        self.assertFalse(set(river["examples"]) & set(finance["examples"]))
        self.assertEqual(set(river["exampleSources"].values()), {"editorial"})
        self.assertEqual(self.d.lookup("saw", context="I saw the bus.")["key"], "see")
        self.assertEqual(self.d.lookup("saw")["key"], "saw")

    def test_pronunciation(self):
        if self.d.data_profile == "oewn":
            for region in ("UK", "US"):
                row, = self.d.pronounce("dictionary", region)["regions"]
                self.assertEqual(row["region"], region)
                self.assertTrue(row["ipa"])
            return
        self.assertIn(
            "ɛ",
            self.d.pronounce("read", context="I read yesterday.")["regions"][0]["ipa"],
        )
        self.assertIn(
            "i", self.d.pronounce("read", context="I read daily.")["regions"][0]["ipa"]
        )
        self.assertIn("ʊ", self.d.pronounce("took")["regions"][1]["ipa"])
        self.assertEqual(
            self.d.pronounce("eloquent", "US")["regions"][0]["ipaSource"], "ipa-dict"
        )

    def test_pronounce_the_requested_form(self):
        result = self.d.lookup("went")
        self.assertEqual(result["key"], "go")
        rows = self.d.pronounce("went")["regions"]
        self.assertEqual([r["spelling"] for r in rows], ["went", "went"])
        if self.d.data_profile == "oewn":
            self.assertTrue(all(not r["ipa"] and not r["recording"] for r in rows))
            return
        self.assertEqual(rows, result["groups"][0]["formRegions"])
        self.assertTrue(all(r["ipaSource"] == "wiktionary" for r in rows))
        self.assertNotEqual(rows, result["regions"])
        axes = self.d.lookup("axes")
        self.assertEqual(axes["key"], "axis")
        self.assertIn("i", self.d.pronounce("axes", "US")["regions"][0]["ipa"])
        row, = self.d.pronounce("organises", "UK")["regions"]
        self.assertEqual(row["ipaSource"], "ipa-dict")
        self.assertTrue(row["ipa"])
        self.assertEqual(row["spelling"], "organises")

    def test_quality(self):
        if self.d.data_profile == "oewn":
            result = self.d.lookup("bank", limit=3, example_limit=1)
            self.assertIn("banking company", self.d.synonyms("bank")["synonyms"])
            for group in result["groups"]:
                for sense in group["senses"]:
                    self.assertEqual(sense["source"], "oewn")
                    self.assertLessEqual(len(sense["examples"]), 1)
                    self.assertEqual(set(sense["exampleSources"]), set(sense["examples"]))
            return
        word = self.d.lookup("affect")
        g = word["groups"][0]
        self.assertEqual(g["level"], "B1")
        self.assertEqual(word["zipf"], 4.59)
        s = g["senses"][0]
        self.assertEqual(len(s["examples"]), 3)
        self.assertEqual(set(s["examples"]), set(s["exampleSources"]))
        self.assertTrue(
            all(
                "Meronyms:" not in x
                for x in self.d.lookup("saw")["groups"][0]["senses"][0]["examples"]
            )
        )
        self.assertIn("alter", self.d.synonyms("affect")["synonyms"])

    def test_paging(self):
        all_senses = self.d.lookup("run", pos="verb")["groups"][0]["senses"]
        self.assertGreater(len(all_senses), 24)
        self.assertEqual(len({s["id"] for s in all_senses}), len(all_senses))
        page = self.d.lookup(
            "run", pos="verb", offset=25, limit=1, fields=["definition"]
        )["groups"][0]
        self.assertEqual(page["total"], len(all_senses))
        self.assertEqual(
            page["senses"], [{k: all_senses[25][k] for k in ("id", "definition")}]
        )
        with self.assertRaises(ValueError):
            self.d.lookup("run", limit=-1)

    def test_worker_isolation(self):
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(os.environ, XDG_DATA_HOME=tmp, DICTIONARY_DATA=str(data_path()))

            def request(cmd, lines):
                result = subprocess.run(
                    [sys.executable, *cmd],
                    input=lines,
                    text=True,
                    capture_output=True,
                    check=True,
                    env=env,
                    timeout=10,
                )
                return list(map(json.loads, result.stdout.splitlines()))

            bad, good = request(
                ["-m", "lexcore", "serve"], '{}\n{"query":"affect"}\n'
            )
            self.assertIn("error", bad)
            self.assertEqual(good["key"], "affect")
            self.assertFalse(list(Path(tmp).iterdir()))
    def test_attested_words_do_not_get_invented_roots(self):
        for word in ("thing", "butter", "bus", "string"):
            self.assertFalse(self.d.analyze(word)["lemmas"], word)

    def test_expression_after_repeated_word(self):
        if self.d.data_profile == "oewn":
            result = self.d.lookup("give", context="I give but will never give up.")
            self.assertIn("give up", result["expressions"])
            return
        result = self.d.lookup("break", context="A break would help us break the ice.")
        self.assertIn("break the ice", result["expressions"])

    def test_filtered_readings(self):
        self.assertEqual(self.d.pronounce("mice", pos="adj")["regions"], [])
        self.assertEqual(self.d.pronounce("went", offset=500)["regions"], [])

    def test_worker_limits_and_validation(self):
        with self.assertRaises(ValueError):
            self.d.suggest("test", 2**80)
        for bad in ({"fields": "foo"}, {"pos": 3}, {"exact": "no"}):
            with self.assertRaises(ValueError):
                self.d.lookup("zzzzxx", **bad)
        self.assertEqual(self.d.synonyms("affect", fields=["id"]), self.d.synonyms("affect"))
        self.assertTrue(self.d.synonyms("affect")["synonyms"])

    def test_vocabulary(self):
        self.assertTrue(self.d.study_words())
        forms = self.d.example_forms(self.d.lookup("affect"))[0]
        self.assertIn("affected" if self.d.data_profile == "enriched" else "affect", forms)

    def test_audio(self):
        self.assertFalse(audio.recording_url("https://example.org/w.ogg"))
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch.dict(os.environ, XDG_CACHE_HOME=tmp),
            patch.object(audio, "build_opener") as opener,
            patch.object(audio, "CACHE_LIMIT", 6),
        ):
            response = opener.return_value.open.return_value.__enter__.return_value
            response.headers.get_content_type.return_value = "audio/ogg"
            response.read.return_value = b"OggS12"
            url = "https://upload.wikimedia.org/wikipedia/commons/a/ab/test.ogg"
            self.assertEqual(audio.fetch(url), audio.fetch(url))
            self.assertEqual(opener.call_count, 1)
            audio.fetch(url.replace("test", "next"))
            self.assertEqual(len(list(Path(tmp).rglob("*.audio"))), 1)
    def test_local_voices(self):
        import shutil
        if not (data_path() / "tts/usr/bin/espeak-ng").exists() and not shutil.which("espeak-ng"):
            self.skipTest("Optional eSpeak NG is unavailable")
        self.assertNotEqual(
            audio.synthesize("read", "UK", "/ɹɛd/"),
            audio.synthesize("read", "UK", "/ɹiːd/"),
        )
        for region in ["UK", "US"]:
            self.assertTrue(audio.synthesize("hello", region).startswith(b"RIFF"))
            sport = "/ˈɒfɛns/" if region == "UK" else "/ˈɑːfɛns/"
            self.assertNotEqual(audio.synthesize("offence", region, sport),
                                audio.synthesize("offence", region, "/əˈfɛns/"))


class ConfusableNotesTest(unittest.TestCase):
    def test_unique_terms_and_matching_examples(self):
        import re
        from lexcore import core

        def marked(text):
            return [core.normalized(w) for w in re.findall(r"\[([^]]+)\]", text)]

        seen = set()
        with LexCore() as engine:
            for note, first, second in core.CONFUSED:
                terms = marked(note)
                self.assertEqual(len(terms), 2, note)
                for index, (word, example) in enumerate(zip(terms, (first, second))):
                    with self.subTest(word=word):
                        self.assertTrue(word)
                        self.assertNotIn(word, seen)
                        seen.add(word)
                        self.assertEqual(core.usage_note(word)["word"], terms[1 - index])
                        forms = marked(example)
                        self.assertEqual(len(forms), 1)
                        self.assertTrue(forms[0])
                        if engine.data_profile == "enriched":
                            self.assertEqual(engine.lookup(word)["match"], "exact")
                            if forms[0] != word:
                                lemmas = engine.lookup(forms[0])["lemmas"]
                                self.assertIn(word, {item["lemma"] for item in lemmas})
