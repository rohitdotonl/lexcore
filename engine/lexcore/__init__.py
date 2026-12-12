"""LexCore read-only Python interface. One instance per thread."""

import os
import sqlite3
from pathlib import Path

from . import core, vocabulary
from .core import normalized as normalized
from .ranking import identifier
from .spelling import expressions, frequency, lemmas

VERSION = 1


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
    def __init__(self, path=None):
        directory = Path(path or data_path()).resolve()
        self.db = sqlite3.connect(
            (directory / "lexicon.sqlite3").as_uri() + "?mode=ro", uri=True
        )
        try:
            self.db.execute(
                "attach database ? as meta",
                ((directory / "metadata.sqlite3").as_uri() + "?mode=ro",),
            )
            self.db.execute("pragma query_only=on")
            for name, expected in [("main", 2), ("meta", 1)]:
                if (
                    self.db.execute(f"pragma {name}.user_version").fetchone()[0]
                    != expected
                ):
                    raise ValueError("Unsupported index version")
        except Exception:
            self.close()
            raise

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()

    def close(self):
        self.db.close()

    @property
    def data_profile(self):
        row = self.db.execute(
            "SELECT 1 FROM main.sqlite_master WHERE type='table' AND name='reading_list'"
        ).fetchone()
        return "oewn" if row else "enriched"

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
        return {"version": VERSION, "query": key, **core.suggestions(self.db, options)}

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
    ):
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
        key = normalized(query)
        if not key:
            return {"version": VERSION, "invalid": True, "query": ""}
        result = core.lookup(self.db, key, context=context, exact=exact)
        result.update(version=VERSION)
        if not result.get("word"):
            return dict(result, match="missing", confidence="none")
        word = result["key"]
        if context:
            result["expressions"] = expressions(self.db, key, context)
        zipf = frequency(self.db, word) / 100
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
        for group in groups:
            senses = group["senses"]
            group.update(total=len(senses), offset=offset)
            page = senses[offset : None if limit is None else offset + limit]
            group["senses"] = page
            group["regions"] = page[0]["regions"] if page else []
            for sense in page:
                sense["examples"] = sense["examples"][:example_limit]
                sense["exampleSources"] = {
                    e: sense["exampleSources"][e] for e in sense["examples"]
                }
                if fields is not None:
                    for k in set(sense) - fields:
                        del sense[k]
        result.update(
            groups=groups,
            regions=next((g["regions"] for g in groups if g["senses"]), []),
        )
        return result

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
            entries = core.decoded_entries(core.entry_rows(self.db, normalized(query)))
            pos = result["groups"][0]["pos"]
            source = next((entry for entry in entries if entry["pos"] == pos), None)
            if source:
                rows = core.pronunciation_rows(source, None, "")
        return {
            "version": VERSION,
            "query": query,
            "regions": [r for r in rows if not region or r["region"] == region],
        }


Dictionary = LexCore
