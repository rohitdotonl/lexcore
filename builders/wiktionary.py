"""Stream an English Kaikki export into a compact LexCore base index."""

import gzip
import json
import sqlite3
import zlib
from contextlib import closing
from pathlib import Path

from lexcore import normalized
from lexcore.audio import recording_url


def pronunciation(sounds):
    ipa, recordings = {}, {}
    for sound in sounds:
        tags = set(sound.get("tags", []))
        name = sound.get("audio", "").lower()
        regions = []
        if tags & {"UK", "British", "Received-Pronunciation", "RP"} or name.startswith("en-uk-"):
            regions.append("UK")
        if tags & {"US", "General-American", "American"} or name.startswith("en-us-"):
            regions.append("US")
        if not regions and not tags:
            regions.append("")
        for region in regions:
            if sound.get("ipa"):
                ipa.setdefault(region, sound["ipa"][:120])
            if region and region not in recordings:
                for field in ("ogg_url", "wav_url", "mp3_url"):
                    url = sound.get(field)
                    if url and recording_url(url):
                        recordings[region] = url
                        break
    return ipa, recordings


def convert(record):
    word = record["word"]
    key = normalized(word)
    if not key or record.get("lang_code") != "en" or word.strip() != word.strip('“”"‘’.,!?():;'):
        return None
    senses, roots, seen = [], [], set()
    for sense in record.get("senses", []):
        glosses = sense.get("glosses")
        if not glosses:
            continue
        gloss = " ".join(glosses[-1].split())[:480]
        if not gloss or gloss in seen:
            continue
        seen.add(gloss)
        tags = sense.get("tags", [])
        inflected = bool(sense.get("form_of") or "form-of" in tags)
        if inflected:
            for form in sense.get("form_of", []):
                root = normalized(form.get("word"))
                if root and root != key and root not in roots:
                    roots.append(root)
        examples = [x["text"][:480] for x in sense.get("examples", []) if x.get("text")]
        row = dict(definition=gloss, examples=examples[:8], tags=tags, inflection=inflected)
        for relation in ("synonyms", "antonyms"):
            row[relation] = [x["word"] for x in sense.get(relation, []) if x.get("word")][:12]
        senses.append(row)
        if len(senses) == 50:
            break
    if not senses:
        return None
    sounds, recordings = pronunciation(record.get("sounds", []))
    entry = dict(pos=record["pos"], senses=senses, sounds=sounds, recordings=recordings,
                 commonLemmas=roots, lemmaOnly=all(s["inflection"] for s in senses),
                 etymology=record.get("etymology_text", "")[:480])
    if " " in key:
        entry["provider"] = "wiktionary"
    payload = zlib.compress(json.dumps(entry, ensure_ascii=False, separators=(",", ":")).encode(), 3)
    return key, word, payload, roots


def build(source, target):
    if target.exists():
        raise FileExistsError(target)
    with closing(sqlite3.connect(target)) as db, gzip.open(source) as lines:
        db.executescript("""
            PRAGMA journal_mode=OFF;
            PRAGMA synchronous=OFF;
            PRAGMA cache_size=-64000;
            PRAGMA page_size=8192;
            CREATE TABLE entries(key TEXT NOT NULL, word TEXT NOT NULL, entry BLOB NOT NULL);
            CREATE TABLE forms(form TEXT, lemma TEXT, PRIMARY KEY(form,lemma)) WITHOUT ROWID;
            CREATE TABLE usage_hints(key TEXT PRIMARY KEY, pos TEXT NOT NULL) WITHOUT ROWID;
        """)
        for i, line in enumerate(lines, 1):
            record = json.loads(line)
            row = convert(record)
            if not row:
                continue
            key, word, payload, roots = row
            db.execute("INSERT INTO entries VALUES(?,?,?)", (key, word, payload))
            if roots:
                db.executemany("INSERT OR IGNORE INTO forms VALUES(?,?)", [(key, x) for x in roots])
            if i % 200000 == 0:
                print(f"Read {i:,} Wiktionary records", flush=True)
        db.execute("CREATE INDEX entry_key ON entries(key)")
        db.commit()


if __name__ == "__main__":
    import sys
    build(*map(Path, sys.argv[1:]))
