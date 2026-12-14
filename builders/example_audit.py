"""Count source annotations separately from example sentences, before enrichment."""
from collections import Counter
import json
import re
import zlib

from lexcore import LexCore, core


def audit(engine):
    counts = Counter()
    affected = set()
    for word, payload in engine.db.execute("select key,entry from entries"):
        entry = json.loads(zlib.decompress(payload) if isinstance(payload, bytes) else payload)
        for sense in entry["senses"]:
            for raw in sense["examples"]:
                line = raw.strip()
                counts["rows"] += 1
                if core.RELATION_ANNOTATION.fullmatch(line):
                    counts["relations"] += 1
                elif core.EXAMPLE_METADATA.match(line):
                    counts["metadata"] += 1
                    affected.add(word)
                    if re.match(r"(?:for quotations|see citations:|see also quotations)", line, re.I):
                        counts["citation pointers"] += 1
                    elif re.match(r"https?://", line, re.I):
                        counts["standalone URLs"] += 1
    counts["headwords with metadata"] = len(affected)
    return dict(counts)


if __name__ == "__main__":
    with LexCore() as reader:
        print(reader.data_profile, audit(reader))
