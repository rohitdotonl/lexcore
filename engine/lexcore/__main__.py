import argparse
import json
import sqlite3
import sys

from . import VERSION, LexCore

ACTIONS = ("lookup", "suggest", "analyze", "synonyms", "pronounce", "reverse", "study")


def respond(engine, action, options):
    if action == "suspend":
        engine.suspend_inference(**options)
        return {"version": VERSION}
    if action not in (*ACTIONS, "status"):
        raise ValueError("Unknown action")
    return getattr(engine, action)(**options)


def serve(engine):
    for line in sys.stdin.buffer:
        request = None
        try:
            job = json.loads(line.decode("utf-8"))
            if not isinstance(job, dict):
                raise TypeError("Expected an object")
            request = job.pop("requestId", None)
            if request is not None and type(request) not in (int, str):
                request = None
                raise ValueError("Expected a string or integer requestId")
            result = respond(engine, job.pop("action", "lookup"), job)
        except Exception as e:
            # One failed request must not end a session shared by later ones.
            result = {"version": VERSION, "error": str(e) or type(e).__name__}
        if request is not None:
            result["requestId"] = request
        print(json.dumps(result), flush=True)


def parse_span(value):
    parts = value.split(":")
    if len(parts) != 2:
        raise ValueError("Span must use START:END format")
    return [int(parts[0]), int(parts[1])]


def main():
    parser = argparse.ArgumentParser(
        description="LexCore offline dictionary. Outputs JSON unless --speak is given."
    )
    parser.add_argument("--data")
    subs = parser.add_subparsers(dest="action", required=True)
    subs.add_parser("serve")
    subs.add_parser("status", help="Show which optional features are working")
    for action in ACTIONS:
        cmd = subs.add_parser(action)
        cmd.add_argument("query")
        if action in ("lookup", "synonyms", "pronounce"):
            cmd.add_argument("--context", default="")
            cmd.add_argument("--pos")
            cmd.add_argument("--exact", action="store_true")
            cmd.add_argument("--span", type=parse_span)
        if action in ("lookup", "suggest", "synonyms"):
            cmd.add_argument("--limit", type=int, default=argparse.SUPPRESS)
        if action == "study":
            cmd.add_argument("--context", default="")
            cmd.add_argument("--pos")
            cmd.add_argument("--sense-id")
            cmd.add_argument("--span", type=parse_span)
        if action == "reverse":
            cmd.add_argument("--limit", type=int, default=8)
            cmd.add_argument("--literal", action="store_false", dest="semantic")
        if action == "lookup":
            cmd.add_argument("--offset", type=int, default=0)
            cmd.add_argument("--example-limit", type=int, default=3)
            cmd.add_argument("--fields", type=lambda x: x.split(","))
        if action == "pronounce":
            cmd.add_argument("--region", choices=("UK", "US"))
            cmd.add_argument(
                "--speak", action="store_true", help="Use local synthesized speech"
            )
    args = vars(parser.parse_args())
    try:
        return run(args, parser)
    except (ValueError, sqlite3.Error, OSError) as exc:
        parser.error(str(exc))


def run(args, parser):
    directory = args.pop("data")
    with LexCore(directory) as engine:
        action = args.pop("action")
        if action == "serve":
            return serve(engine)
        if args.pop("speak", False):
            from .audio import speak

            args["region"] = args["region"] or "UK"
            rows = engine.pronounce(**args)["regions"]
            if not rows:
                parser.error("No pronunciation entry for this selection")
            row = rows[0]
            return int(not speak(row["spelling"], row["region"], row["ipa"], directory=directory))
        print(json.dumps(getattr(engine, action)(**args), ensure_ascii=False))


if __name__ == "__main__":
    sys.exit(main())
