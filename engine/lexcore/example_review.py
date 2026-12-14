"""Reviewed links for imported examples. Keep the underlying source text intact."""
from .ranking import identifier
from .reviewed_links import LINKS, UNLINKED_GLOSSES


def apply(word, pos, pairs):
    links = LINKS.get((word, pos))
    if not links:
        return
    readings = {}
    for sense, _ in pairs:
        gloss = " ".join(sense["definition"].casefold().split()).rstrip(".")
        readings.setdefault(identifier(word, pos, gloss), []).append(sense)
    for old, digest, new in links:
        for sense in readings.get(old, ()):
            sources = sense["exampleSources"]
            for line in list(sense["examples"]):
                if sources.get(line) != "simple" or identifier(line) != digest:
                    continue
                sense["examples"].remove(line)
                del sources[line]
                # An absent destination cannot justify attaching the line to
                # another meaning. Preserve any independently sourced duplicate.
                if new in readings:
                    dest = readings[new][0]
                    if line not in dest["examples"]:
                        dest["examples"].append(line)
                        dest["exampleSources"][line] = "simple"
    for old, senses in readings.items():
        for sense in senses:
            for field in ("learnerDefinition", "summary"):
                if field in sense and (old, identifier(sense[field])) in UNLINKED_GLOSSES:
                    del sense[field]
