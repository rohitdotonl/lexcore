#!/usr/bin/python3 -B
"""Bounded local lookups over one Chromium native messaging connection."""
import json
import os
import selectors
import struct
import sys

from lexcore import LexCore

# Exit when unused, releasing the dictionary and any model processes.
IDLE_SECONDS = 300


def lookup(job, reader):
    """Validate a selection first. reader() opens the dictionary on demand."""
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
    result = reader().lookup(query, context=context, span=span, limit=3, example_limit=0)
    readings = [s for g in result.get("groups", []) for s in g["senses"]]
    return {"meanings": [s.get("displayDefinition") or s["definition"] for s in readings[:3]]}


def receive(source, size):
    """Read exactly size bytes. The browser closes the pipe to end the session."""
    data = b""
    while len(data) < size:
        chunk = os.read(source, size - len(data))
        if not chunk:
            break
        data += chunk
    return data


def serve(source, output, *, idle=IDLE_SECONDS):
    engine = None

    def reader():
        nonlocal engine
        if engine is None:
            engine = LexCore()
        return engine

    try:
        with selectors.DefaultSelector() as poll:
            poll.register(source, selectors.EVENT_READ)
            while poll.select(idle):
                header = receive(source, 4)
                if not header:
                    return
                length = struct.unpack("=I", header)[0] if len(header) == 4 else 0
                payload = receive(source, length) if 0 < length <= 16384 else b""
                # The next message cannot be located after a bad frame.
                broken = not payload or len(payload) != length
                number = None
                try:
                    job = json.loads(payload)
                    number = job.get("requestId")
                    answer = lookup(job, reader)
                except Exception:
                    answer = {"error": True}
                if type(number) is int:
                    answer["requestId"] = number
                data = json.dumps(answer).encode()
                output.write(struct.pack("=I", len(data)) + data)
                output.flush()
                if broken:
                    return
    finally:
        if engine is not None:
            engine.close()


if __name__ == "__main__":
    serve(sys.stdin.fileno(), sys.stdout.buffer)
