"""LexCore read-only Python interface. One instance per thread."""

import os
from functools import cached_property
import sqlite3
from pathlib import Path

from . import codec, contextual, core, discovery, grammar, study, syntax, usage, vocabulary
from .core import normalized as normalized
from .ranking import identifier
from .examples import add_reading_examples
from .explanations import explanation
from .study_examples import PRACTICE
from .reader_examples import ADDITIONS
from .spelling import expressions, frequency, lemmas, nearby, phrase_context

VERSION = 1


def display_examples(word, sense, limit):
    """Apply study material after ranking, keeping the provenance of each example."""
    if limit == 0:
        sense.update(examples=[], exampleSources={})
        return
    add_reading_examples(word, sense)
    lines = core.reading_examples(sense) if len(sense["examples"]) > 1 else sense["examples"]
    sources = sense["exampleSources"]
    practice = PRACTICE.get(sense["id"])
    if not lines and practice and practice[0] == word:
        lines = list(practice[1])
        sources.update(dict.fromkeys(lines, "lexcore-ai"))
    extra = ADDITIONS.get(sense["id"])
    if extra and extra[0] == word:
        additions = [line for line in extra[1] if line not in lines]
        sources.update(dict.fromkeys(additions, "lexcore-ai"))
        # Preserve existing editorial leads and evidence of inherited spellings.
        if lines and (sense.get("sourceSpelling") or sources[lines[0]] == "editorial"):
            lines = lines + additions
        else:
            lines = additions[:1] + lines + additions[1:]
    sense["examples"] = lines[:limit]
    sense["exampleSources"] = {line: sources[line] for line in sense["examples"]}


def data_path():
    return Path(
        os.environ.get("DICTIONARY_DATA")
        or Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share")
        / "dictionary"
    )


def check(value, minimum=0):
    if type(value) != int or value < minimum:
        raise ValueError("Invalid result limit or offset")


class LexCore:
    def __init__(self, path=None, *, use_senses=True, use_syntax=None):
        directory = Path(path or data_path()).resolve()
        self.directory = directory
        self._index = None
        self._parents = None
        self._clusters = None
        self._model = None
        self.use_syntax = use_senses if use_syntax is None else use_syntax
        bundle = directory / "senses"
        self._signatures = discovery.signatures(directory / "lexicon.sqlite3")
        self._signature = self._signatures[0]
        self.sense_model = (contextual.LocalModel(bundle, signature=self._signatures)
                            if use_senses and (bundle / "sense.onnx").is_file() else None)
        self.db = sqlite3.connect(
            (directory / "lexicon.sqlite3").as_uri() + "?mode=ro", uri=True
        )
        try:
            self.db.execute(
                "attach database ? as meta",
                ((directory / "metadata.sqlite3").as_uri() + "?mode=ro",),
            )
            codec.configure(self.db)
            self.db.execute("pragma query_only=on")
            if self.db.execute("pragma meta.user_version").fetchone()[0] != 1:
                raise ValueError("Unsupported index version")
        except Exception:
            self.close()
            raise

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()

    def suspend_inference(self, *, fallback_only=False):
        """Release idle workers, preserving cached scores until eviction or close.

        Call between requests on the owning thread. A cache miss restarts the
        required worker lazily. Reopen the reader after changing model files.
        """
        if not isinstance(fallback_only, bool):
            raise ValueError("Expected a boolean fallback_only flag")
        model = self.sense_model
        if model is not None and fallback_only:
            model = model.teacher
        if model is not None:
            model.suspend()

    def close(self):
        if self._parents is not None:
            self._parents.close()
            self._parents = None
        if self._clusters is not None:
            self._clusters.close()
            self._clusters = None
        if self.sense_model is not None:
            self.sense_model.close()
        if self._model is not None:
            self._model.close()
            self._model = None
        if self._index is not None:
            self._index.close()
        self.db.close()

    @cached_property
    def data_profile(self):
        row = self.db.execute(
            "SELECT 1 FROM main.sqlite_master WHERE type='table' AND name='reading_list'"
        ).fetchone()
        return "oewn" if row else "enriched"

    @cached_property
    def syntax_model(self):
        return syntax.load(self.directory / "senses/syntax.json") if self.use_syntax else None

    @cached_property
    def _parent_path(self):
        path = self.directory / "parents.sqlite3"
        return path if path.is_file() and self.data_profile == "enriched" else None

    def _parent_readings(self, word):
        if not self._parent_path:
            return {}
        try:
            if self._parents is None:
                self._parents = sqlite3.connect(self._parent_path.as_uri() + "?mode=ro", uri=True)
            return dict(self._parents.execute("select id,gloss from parents where word=?", (word,)))
        except sqlite3.Error:
            self._parent_path = None
            return {}

    @cached_property
    def _cluster_path(self):
        path = self.directory / "clusters.sqlite3"
        return path if path.is_file() and self.data_profile == "enriched" else None

    def _cluster_ids(self, word):
        if not self._cluster_path:
            return {}
        try:
            if self._clusters is None:
                self._clusters = sqlite3.connect(
                    self._cluster_path.as_uri() + "?mode=ro", uri=True
                )
            return dict(
                self._clusters.execute(
                    "select id,cluster from clusters where word=?", (word,)
                )
            )
        except sqlite3.Error:
            self._cluster_path = None
            return {}

    @cached_property
    def grammar_weights(self):
        return grammar.load(self.directory / "grammar.json", self._signatures)

    def status(self):
        """Report which optional features work, without starting inference."""
        def feature(path, active):
            return "active" if active else "stale" if (self.directory / path).is_file() else "missing"

        features = {
            "reverse": feature("discovery.sqlite3", self._discovery() is not None),
            "vectors": feature("semantic/signature", self._vectors() is not None),
            "grammar": feature("grammar.json", bool(self.grammar_weights)),
            "syntax": feature("senses/syntax.json", self.syntax_model is not None) if self.use_syntax else "off",
        }
        model = self.sense_model
        if model is None:
            installed = (self.directory / "senses/sense.onnx").is_file()
            features.update(senses="off" if installed else "missing", register="off" if installed else "missing",
                            fallback="off" if installed else "missing")
        else:
            features["senses"] = model.state
            features["register"] = feature("senses/register.json", bool(model.register_weights))
            features["fallback"] = (model.teacher.state if model.teacher is not None
                                    else feature("senses/teacher/sense.onnx", False))
        return dict(version=VERSION, profile=self.data_profile, features=features)

    def study_words(self):
        """Ordered daily reading candidates, cached for the lifetime of this reader."""
        if not hasattr(self, "_study_words"):
            self._study_words = vocabulary.study_words(self.db)
        return self._study_words

    def example_forms(self, result):
        """Return attested spellings for highlighting a lookup's examples."""
        return vocabulary.example_forms(self.db, result)

    def suggest(self, query, limit=8):
        check(limit, 1)
        if limit > 2**63 - 1:
            raise ValueError("Suggestion limit exceeds SQLite integer range")
        key = normalized(query)
        if key and query.endswith(" "):
            key += " "
        if len(key) == 1:
            # Ranking the indexed vocabulary avoids grouping every sense of a letter.
            options = [row[0] for row in self.db.execute(
                "SELECT word FROM meta.vocab WHERE word >= ? AND word < ? "
                "AND instr(word, ' ') = 0 "
                "ORDER BY (word = ?) DESC, score DESC, length(word), word LIMIT ?",
                (key, key + chr(0x10FFFF), key, limit),
            )]
        else:
            options = core.prefix(self.db, key, limit) if key else []
        result = core.suggestions(self.db, options)
        # Keep a verified capital spelling when the user chooses a suggestion.
        # Restrict full entry reads to the visible part of a capitalised prefix.
        if len(key) >= 2 and key.isalpha() and query.strip() != key:
            for index, word in enumerate(result["suggestions"][:8]):
                if not word.isalpha():
                    continue
                title = query.strip() if word == key else word.title()
                if not self.db.execute("select 1 from entries where key=? and word=?", (word, title)).fetchone():
                    continue
                entry = core.lookup(self.db, word, exact=True, spelling_hint=title)
                if entry.get("word") == title:
                    result["suggestions"][index] = title
                    result["parts"].pop(word)
                    result["parts"][title] = [g["pos"] for g in entry["groups"][:3]]
        return {"version": VERSION, "query": key, **result}

    def forms(self, query):
        key = normalized(query)
        entries = core.decoded_entries(core.entry_rows(self.db, key))
        return [
            {
                "lemma": lemma,
                "pos": e["pos"],
                "tags": [t for t in s["tags"] if t != "form-of"],
            }
            for e in entries
            for lemma in e.get("commonLemmas", [])
            for s in e["senses"]
            if "form-of" in s["tags"]
            and lemma in s["definition"].casefold().rstrip(".").split()
        ]

    def analyze(self, query):
        key = normalized(query)
        root, match = core.resolve(self.db, key) if key else ("", "invalid")
        return {
            "version": VERSION,
            "query": key,
            "match": match,
            "resolved": root,
            "forms": self.forms(key),
            "lemmas": lemmas(self.db, key) if key else [],
            "parts": list(
                dict.fromkeys(
                    e["pos"]
                    for e in core.decoded_entries(core.entry_rows(self.db, root))
                )
            ),
        }

    def lookup(
        self,
        query,
        *,
        context="",
        pos=None,
        offset=0,
        limit=None,
        example_limit=3,
        fields=None,
        exact=False,
        span=None,
        preview=False,
    ):
        if not isinstance(preview, bool):
            raise ValueError("Expected a boolean preview flag")
        model = self.sense_model
        if preview and context and model is not None and model.teacher is not None:
            model = contextual.Preview(model)
        result = self._lookup(query, context, pos, offset, limit, example_limit, fields,
                              exact, span, model)
        if preview:
            result["refinementPending"] = isinstance(model, contextual.Preview) and model.pending
        return result

    def lookup_progressively(self, query, *, context, on_preview, span=None, example_limit=3):
        """Return the full lookup, optionally calling on_preview(gloss) once before fallback.

        The callback runs synchronously. Do not re-enter the reader from it.
        """
        if not callable(on_preview):
            raise TypeError("Expected a preview callback")
        return self._lookup(query, context, None, 0, None, example_limit, None,
                            False, span, self.sense_model, on_preview)

    def _lookup(self, query, context, pos, offset, limit, example_limit, fields,
                exact, span, sense_model, on_preview=None):
        if fields is not None:
            if not isinstance(fields, (list, tuple)) or not all(
                isinstance(k, str) for k in fields
            ):
                raise ValueError("Expected a list of sense fields")
            fields = {"id", *fields}
        if pos is not None and not isinstance(pos, str):
            raise ValueError("Expected a part of speech")
        if not isinstance(exact, bool):
            raise ValueError("Expected a boolean exact flag")
        check(offset)
        if limit is not None:
            check(limit, 1)
        if example_limit is not None:
            check(example_limit)
        if not isinstance(context, str) or len(context) > 4096:
            raise ValueError("Context must be a string of at most 4096 characters")
        if span is not None:
            if (
                not isinstance(span, (list, tuple))
                or len(span) != 2
                or not all(type(v) is int for v in span)
                or not (0 <= span[0] < span[1] <= len(context))
            ):
                raise ValueError("Span must be a [start, end] pair within context")
            span = (span[0], span[1])
        key = normalized(query)
        if not key:
            return {"version": VERSION, "invalid": True, "query": ""}
        phrase_links = {}
        idiomatic = False
        if context:
            separated = set()
            phrase_links["expressions"] = expressions(self.db, key, context, separated=separated)
            for phrase in phrase_links["expressions"][:3]:
                evidence = context if sense_model else phrase_context(self.db, phrase, context)
                entry = core.lookup(self.db, phrase, exact=True, context=evidence,
                                    model=self._vectors(), sense_model=sense_model,
                                    separated=phrase in separated)
                if not entry.get("groups"):
                    continue
                first = entry["groups"][0]
                reading = first["senses"][0]
                if not reading.get("inflection") and not core.LOW_PRIORITY.intersection(reading["tags"]):
                    idiomatic = (first["pos"] in {"idiom", "phrasal"} or phrase in separated
                                 or "idiomatic" in reading["tags"])
                    phrase_links["expression"] = dict(
                        word=phrase, pos=first["pos"], id=reading["id"], definition=reading["definition"],
                        source=reading["source"], usageLabels=usage.labels(reading["tags"]))
                    break
        # For a confirmed idiom or particle verb the expression is the
        # contextual reading. Avoid another neural pass on its isolated head.
        # Explicit selections and paragraphs still receive both passes.
        link = phrase_links.get("expression")
        word_model = sense_model
        if (word_model and idiomatic
                and not pos and span is None and not contextual.BREAK.search(context.rstrip(".!? "))
                and contextual.unique_span(key, context)):
            head = link["word"].split()[0]
            if head == key or any(r["lemma"] == head for r in lemmas(self.db, key)):
                word_model = None
        result = core.lookup(self.db, key, context=context, exact=exact,
                             model=self._vectors() if context else None,
                             grammar_weights=self.grammar_weights if context else None,
                             sense_model=word_model, requested_pos=pos,
                             syntax_model=self.syntax_model, spelling_hint=query.strip(),
                             span=span, cluster_ids=self._cluster_ids, on_preview=on_preview)
        result.update(version=VERSION)
        if not result.get("word"):
            return dict(result, match="missing", confidence="none")
        word = result["key"]
        result.update(phrase_links)
        if " " not in word:
            primary_pos = result["groups"][0]["pos"] if result["groups"] else None
            links = self.language_links(word, pos or primary_pos)
            result["phrases"] = links["phrases"]
            result["inflections"] = links["inflections"]
        zipf = frequency(self.db, word) / 100
        if (not exact and not context and not pos and not offset and query == key
                and result["match"] == "exact" and zipf < 2 and key.isalpha()
                and key.isascii() and 5 <= len(key) <= 20):
            if options := nearby(self.db, key):
                result.update(core.suggestions(self.db, options))
        result.update(
            id=identifier(word),
            confidence="high"
            if result["match"] in ("exact", "correction")
            else "inferred",
            forms=self.forms(key),
            lemmas=lemmas(self.db, key),
            zipf=zipf or None,
            frequency=(
                "very common"
                if zipf >= 5
                else "common"
                if zipf >= 4
                else "less common"
                if zipf >= 3
                else "rare"
            )
            if zipf
            else None,
        )
        groups = [g for g in result["groups"] if not pos or g["pos"] == pos]
        parents = self._parent_readings(word) if fields is None or fields & {"parentDefinition", "displayDefinition"} else {}
        clusters = self._cluster_ids(word) if context or fields is None or "clusterId" in fields else {}
        show_examples = example_limit != 0 and (
            fields is None or bool(fields & {"examples", "exampleSources"}))
        if show_examples:
            vocabulary.focus_examples(self.db, {"key": word, "groups": groups})
        for group in groups:
            senses = group["senses"]
            group.update(total=len(senses), offset=offset)
            page = senses[offset : None if limit is None else offset + limit]
            if offset or len(page) < 2:
                group.pop("alternativeId", None)
            group["senses"] = page
            group["regions"] = page[0]["regions"] if page else []
            for sense in page:
                if sense["id"] in clusters:
                    sense["clusterId"] = clusters[sense["id"]]
            if group.get("alternativeId") and len(page) >= 3:
                cluster = page[0].get("clusterId")
                if cluster is not None and cluster == page[1].get("clusterId"):
                    for candidate in page[2:]:
                        if (candidate.get("clusterId") != cluster
                                and contextual.close_readings(page[0], candidate, core.LOW_PRIORITY)):
                            group["alternativeId"] = candidate["id"]
                            break
            for sense in page:
                if (sense["source"] == "wiktionary" and not sense.get("sourceSpelling")
                        and not sense.get("inflection") and sense["id"] in parents):
                    sense["parentDefinition"] = parents[sense["id"]]
                if linked := vocabulary.reference(self.db, word, group["pos"], sense):
                    sense["reference"] = linked
                    sense["summary"] = linked["definition"]
                    sense["summarySource"] = linked["source"]
                elif base := vocabulary.form_reference(self.db, word, group["pos"], sense):
                    sense["baseWord"] = base
                    alternative = sense["id"] == groups[0].get("formAlternativeId")
                    if (context and not offset and (group is groups[0] or alternative) and sense is page[0]
                            and (fields is None or "baseReading" in fields)
                            and context != sense["definition"] and not result.get("expression")):
                        reading = vocabulary.base_reading(self, word, base, group["pos"], context, sense_model)
                        if reading:
                            sense["baseReading"] = reading
                if fields is None or "displayDefinition" in fields:
                    if text := vocabulary.display_definition(sense, sense.get("parentDefinition")):
                        sense["displayDefinition"] = text
                if fields is None or "usageLabels" in fields:
                    sense["usageLabels"] = usage.labels(sense["tags"])
                if fields is None or "explanation" in fields:
                    if aid := explanation(sense, group["pos"], word):
                        sense["explanation"] = aid
                if fields is None or "glossReading" in fields:
                    if term := vocabulary.gloss_reading(self.db, word, group["pos"], sense):
                        sense["glossReading"] = term
                display_examples(word, sense, example_limit if show_examples else 0)
                if fields is not None:
                    for k in set(sense) - fields:
                        del sense[k]
            if sections := vocabulary.reading_sections(page):
                group["sections"] = sections
        if groups and (target := groups[0].get("formAlternativeId")):
            if offset or result.get("expression") or not any(
                g["senses"] and g["senses"][0]["id"] == target and g["senses"][0].get("baseWord")
                for g in groups
            ):
                groups[0].pop("formAlternativeId")
        if result["match"] == "lemma":
            core.form_regions(self.db, key, word, groups)
        result.update(
            groups=groups,
            regions=next((g["regions"] for g in groups if g["senses"]), []),
        )
        return result

    def study(self, query, *, context="", pos=None, sense_id=None, span=None):
        """Return one reading for a client-owned study card, with no history or scheduling."""
        if sense_id is not None and not isinstance(sense_id, str):
            raise ValueError("Expected a sense ID")
        result = self.lookup(query, context=context, pos=pos, example_limit=None, span=span)
        for group in result.get("groups", []):
            for sense in group["senses"]:
                if sense_id is None or sense["id"] == sense_id:
                    return dict(version=VERSION, card=study.material(self, result, group, sense))
        # A bookmark may still hold the former spelling pointer's ID.
        if sense_id and result.get("word") and result["word"] != result["key"]:
            old = core.lookup(self.db, result["key"], exact=True, follow_case=False)
            for group in old.get("groups", []):
                if pos and group["pos"] != pos:
                    continue
                for sense in group["senses"]:
                    if sense["id"] == sense_id and core.case_alias.ALIAS.fullmatch(sense["definition"]):
                        return dict(version=VERSION, card=study.material(self, old, group, sense))
        return dict(version=VERSION, card=None)

    def _vectors(self):
        directory = self.directory / "semantic"
        if self._model is None and (directory / "signature").is_file() and self._discovery():
            from .semantic import Vectors
            try:
                if ((directory / "signature").read_text() in discovery.index_signatures(self.directory / "discovery.sqlite3")
                        and (directory / "glosses.bin").is_file()):
                    self._model = Vectors(directory)
                    self._model.sentence_ranking = bool(self.grammar_weights)
            except (OSError, ValueError):
                return None
        return self._model

    def _discovery(self):
        if self._index is None:
            self._index = discovery.open_index(self.directory / "discovery.sqlite3", self._signatures)
        return self._index

    def language_links(self, query, pos=None):
        """Resolve attested forms and phrase entries without guessing from suffixes."""
        key = normalized(query)
        index = self._discovery()
        if not key or index is None:
            return {"version": VERSION, "phrases": [], "inflections": []}
        terms = index.execute("""select phrase,kind from phrases where word=?
            order by weight desc, length(phrase), phrase limit 12""", (key,))
        forms = index.execute("""select form from inflections where lemma=? and form<>?
            order by length(form), form limit 24""", (key, key))
        inflections = []
        for form, in forms:
            if " " in form or not form.isalpha():
                continue
            if self.data_profile != "oewn" and not any(
                key in entry["commonLemmas"] and (not pos or entry["pos"] == pos)
                and any("form-of" in sense["tags"] and not core.LOW_PRIORITY.intersection(sense["tags"])
                        and not set(sense["tags"]).intersection({"dialectal", "misspelling", "proscribed"})
                        and key in sense["definition"].lower().rstrip(".").split()
                        for sense in entry["senses"])
                for entry in core.decoded_entries(core.entry_rows(self.db, form))
            ):
                continue
            inflections.append(form)
        return dict(version=VERSION, phrases=[dict(word=w, kind=k) for w, k in terms],
                    inflections=inflections)

    def reverse(self, query, *, limit=8, semantic=True):
        """Find headwords from a description. Never send the query over the network."""
        check(limit, 1)
        if limit > 50 or type(semantic) is not bool:
            raise ValueError("Expected 1 to 50 results and a boolean semantic flag")
        if not isinstance(query, str) or len(query) > 512:
            raise ValueError("Expected a description of up to 512 characters")
        self._discovery()
        model = self._vectors() if semantic else None
        hits = discovery.retrieve(self._index, query, limit, semantic, model,
                                  lambda term: frequency(self.db, term)) if self._index else []
        return dict(version=VERSION, available=self._index is not None,
                    vectors=model is not None, results=hits)

    def synonyms(self, query, **options):
        # Projecting away synonyms would silently erase all matches.
        options["fields"] = ["synonyms"]
        result = self.lookup(query, **options)
        return {
            "version": VERSION,
            "query": query,
            "synonyms": list(
                dict.fromkeys(
                    w
                    for g in result.get("groups", [])
                    for s in g["senses"]
                    for w in s.get("synonyms", [])
                )
            ),
        }

    def pronounce(self, query, region=None, **options):
        if region not in (None, "US", "UK"):
            raise ValueError("Use US or UK")
        result = self.lookup(query, **options)
        rows = result.get("regions", [])
        if rows and result.get("match") == "lemma":
            selected = next(g for g in result["groups"] if g["senses"])
            rows = selected.get("formRegions", [])
            if not rows:
                # Speech synthesis can still read the requested form. Do not
                # substitute a different word's transcription or recording.
                rows = [dict(region=r, spelling=normalized(query), ipa="", recording="")
                        for r in ("UK", "US")]
        return {
            "version": VERSION,
            "query": query,
            "regions": [r for r in rows if not region or r["region"] == region],
        }


Dictionary = LexCore
