"""Resolve case-only cross-references before ranking an otherwise empty headword."""
import re

from .entries import decoded_entries
from .text import normalized

ALIAS = re.compile(r"Alternative (?:letter-case form|form|spelling|capitalization) of (.+?)\.?$", re.I)


def target(key, entries):
    if not entries or entries[0]["spelling"] != key:
        return None
    spelling = None
    for entry in entries:
        for sense in entry["senses"]:
            match = ALIAS.fullmatch(sense["definition"])
            if (not match or match[1] == key or match[1].lower() != key
                    or (spelling and spelling != match[1])):
                return None
            spelling = match[1]
    return spelling


def resolve(db, key, entries):
    spelling = target(key, entries)
    if not spelling:
        return None
    rows = db.execute("select word,entry from entries where key=? and word=? order by rowid",
                      (key, spelling)).fetchall()
    targets = decoded_entries(rows)
    for entry in targets:
        entry["senses"] = [s for s in entry["senses"] if not s["definition"].startswith("Template:")]
    targets = [entry for entry in targets if entry["senses"]]
    if not targets or all(e.get("lemmaOnly") for e in targets):
        return None
    if any((m := ALIAS.fullmatch(s["definition"])) and normalized(m[1]) == key
           for e in targets for s in e["senses"]):
        return None
    # A phrase such as BRB can coexist with unrelated technical nouns.
    first = targets[0]["pos"]
    preferred = first if first in ("phrase", "prep_phrase", "adv") and any(
        e["pos"] == first for e in entries) else None
    return rows, targets, preferred
