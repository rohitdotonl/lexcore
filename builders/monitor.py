"""Check every pinned data source independently, without accepting changed data."""
import argparse
from http.client import HTTPException
import os
from pathlib import Path
from tempfile import TemporaryDirectory

from builders.full import fetch, sources_with_checksums


def check(directory, download=fetch):
    rows = []
    failures = 0
    for name, url, expected in sources_with_checksums():
        try:
            digest = download(directory, name, url)
            status = "Verified" if digest == expected else "Changed"
        except (OSError, HTTPException, ValueError) as exc:
            status = "Unavailable"
            digest = type(exc).__name__
            print(f"{name}: {exc!r}", flush=True)
        if status != "Verified":
            failures += 1
            (directory / name).unlink(missing_ok=True)
        row = f"| {name} | {status} | {digest} |"
        rows.append(row)
        print(row, flush=True)
    if summary := os.getenv("GITHUB_STEP_SUMMARY"):
        with open(summary, "a") as out:
            print("## Upstream data checks\n\n| File | Result | Observed SHA-256 or error |", file=out)
            print("| --- | --- | --- |", *rows, sep="\n", file=out)
    return failures


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="New directory for verified inputs")
    args = parser.parse_args()
    if args.output:
        args.output.mkdir()
        failed = check(args.output)
    else:
        with TemporaryDirectory() as tmp:
            failed = check(Path(tmp))
    if failed:
        raise SystemExit(f"{failed} upstream checks failed. Review the sources before updating pins.")
