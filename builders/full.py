"""Build the enriched indexes in a disposable directory from verified inputs."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
ENGINE = HERE.parent / "engine"


def sources_with_checksums():
    sources = json.loads((HERE / "sources.json").read_text())
    expected = {name: digest for file in ("SHA256SUMS", "METADATA.sha256")
                for digest, name in (line.split() for line in (HERE / file).read_text().splitlines())}
    return [(name, url, expected[name]) for name, url in sources.items()]


def fetch(directory, name, url, inputs=None):
    path = directory / name
    digest = hashlib.sha256()
    request = Request(url, headers={"User-Agent": "LexCore (https://github.com/rohitdotonl/lexcore)"})
    try:
        source = (inputs / name).open("rb") if inputs else urlopen(request, timeout=120)
    except OSError as error:
        raise OSError(f"Could not open {name}. {error}") from error
    with source, path.open("xb") as output:
        while chunk := source.read(1024 * 1024):
            if output.tell() + len(chunk) > 600_000_000:
                raise ValueError(f"Oversized input: {name}")
            digest.update(chunk)
            output.write(chunk)
    return digest.hexdigest()


def prepare(directory, inputs):
    for name, url, expected in sources_with_checksums():
        print("Checking", name, flush=True)
        if fetch(directory, name, url, inputs) != expected:
            raise ValueError(f"Source changed: {name}. Use matching local inputs or the compact installer.")


def build(directory, inputs=None):
    sys.path.insert(0, str(ENGINE))
    from builders import entry_packing, metadata, parents, wiktionary
    from lexcore import LexCore

    prepare(directory, inputs)
    base = directory / "lexicon.sqlite3"
    meta = directory / "metadata.sqlite3"
    wiktionary.build(directory / "english.gz", base)
    parents.build(directory / "english.gz", directory / "parents.sqlite3")
    for script in ("supplement.py", "phrases.py"):
        subprocess.run([sys.executable, "-B", HERE / script, base], cwd=directory,
                       env=dict(os.environ, PYTHONPATH=str(ENGINE)), check=True)
    metadata.build(base, directory, meta, populate_hints=True)
    packed = directory / "lexicon.v3"
    entry_packing.prepare(base, packed)
    packed.replace(base)
    # Reserve 100 MB of the 2 GB budget for voices, code and cached recordings.
    if sum(p.stat().st_size for p in (base, meta, directory / "parents.sqlite3")) > 1_900_000_000:
        raise ValueError("Indexes exceed the installed size budget")
    with LexCore(directory) as engine:
        for schema in ("main", "meta"):
            if engine.db.execute(f"PRAGMA {schema}.integrity_check").fetchall() != [("ok",)]:
                raise ValueError(f"Invalid index: {schema}")
        if not engine.lookup("dictionary").get("groups") or not engine.lookup("affect").get("zipf"):
            raise ValueError("Enriched lookup failed")
