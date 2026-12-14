#!/usr/bin/python3 -B
"""One bounded local lookup per Chromium native messaging connection."""
import json
import struct
import sys

from lexcore import LexCore


def lookup(job):
    query = job.get("query")
    context = job.get("context", "")
    span = job.get("span")
    if not isinstance(query, str) or not 0 < len(query) <= 80:
        raise ValueError("Invalid query")
    if not isinstance(context, str) or len(context) > 1280:
        raise ValueError("Invalid context")
    if context or span is not None:
        if (not isinstance(span, list) or len(span) != 2 or
                not all(type(i) is int for i in span) or
                not 0 <= span[0] < span[1] <= len(context) or context[slice(*span)] != query):
            raise ValueError("Invalid selection")
    with LexCore() as engine:
        result = engine.lookup(query, context=context, span=span, limit=3, example_limit=0)
        readings = [s for g in result.get("groups", []) for s in g["senses"]]
        return {"meanings": [s.get("displayDefinition") or s["definition"] for s in readings[:3]]}


if __name__ == "__main__":
    try:
        length, = struct.unpack("=I", sys.stdin.buffer.read(4))
        if not 0 < length <= 16384:
            raise ValueError("Invalid request size")
        payload = sys.stdin.buffer.read(length)
        if len(payload) != length:
            raise ValueError("Truncated request")
        answer = lookup(json.loads(payload))
    except Exception:
        answer = {"error": True}
    data = json.dumps(answer).encode()
    sys.stdout.buffer.write(struct.pack("=I", len(data)) + data)
