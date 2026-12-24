"""Read and decode stored dictionary entries."""
import json

from . import codec


def entry_rows(db, key):
    rows = db.execute(
        "SELECT word, entry FROM entries WHERE key = ? ORDER BY (word = ?) DESC, rowid",
        (key, key),
    ).fetchall()
    exact = [row for row in rows if row[0] == key]
    return exact or rows


def decoded_entries(rows):
    entries = []
    for word, payload in rows:
        entry = json.loads(codec.unpack(payload))
        # Some source rows contain only a full stop after markup removal.
        # Filter before choosing a primary sense or constructing a POS group.
        entry["senses"] = [s for s in entry["senses"] if s["definition"].strip().rstrip(".")]
        if entry["senses"]:
            entry["spelling"] = word
            entries.append(entry)
    return entries
