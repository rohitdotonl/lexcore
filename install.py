"""Install LexCore for the current user. Data replacement requires a verified stage."""

import argparse
import hashlib
import os
from pathlib import Path
import shutil
import site
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent


def copy(source, dest):
    dest.parent.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=dest.parent) as folder:
        tmp = Path(folder) / dest.name
        shutil.copy2(source, tmp)
        os.replace(tmp, dest)


def checksum(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def install(stage=None, *, public=False, archive=None):
    if not site.ENABLE_USER_SITE:
        raise SystemExit("Use the system Python with user packages enabled.")
    data = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share") / "dictionary"
    manifest = data / "public.sha256"
    names = ("lexicon.sqlite3", "metadata.sqlite3")
    if public:
        if any((data / name).exists() for name in names):
            raise SystemExit("Existing dictionary detected. Use a fresh XDG_DATA_HOME for a separate build.")
        from builders.public import build
        build(data, archive)
        manifest.write_text("".join(f"{checksum(data / n)}  {n}\n" for n in names))
    else:
        # The enriched build uses pinned release hashes. Public builds can vary
        # across SQLite versions, so verify against the local build receipt.
        reference = manifest if stage is None and manifest.exists() else ROOT / "builders/DATABASES.sha256"
        expected = {name: digest for digest, name in
                    (line.split() for line in reference.read_text().splitlines())}
        if set(expected) != set(names):
            raise SystemExit("Invalid database manifest")
        for name in names:
            path = (stage or data) / name
            if not path.is_file():
                raise SystemExit("Missing database. Run python3 install.py --public for a new install.")
            if checksum(path) != expected[name]:
                raise SystemExit(f"Checksum mismatch for {path}")
        if stage:
            if manifest.exists():
                raise SystemExit("Use a separate directory for the enriched build.")
            for name in names:
                dest = data / name
                if not dest.exists() or not dest.samefile(stage / name):
                    copy(stage / name, dest)
            if (stage / "tts").is_dir() and not (data / "tts").exists():
                shutil.copytree(stage / "tts", data / "tts", symlinks=True)
    if not public:
        # Refresh the public attribution on upgrades without rebuilding data.
        from builders.public import copy_notices
        copy_notices(data)
    for path in (ROOT / "docs/sources").glob("*.txt"):
        if path.is_file():
            copy(path, data / "sources" / path.name)
    copy(ROOT / "SOURCES.txt", data / "SOURCES.txt")
    packages = Path(site.getusersitepackages())
    copy(ROOT / "LICENSE", packages / "lexcore/LICENSE")
    for path in (ROOT / "engine").glob("*/*.py"):
        copy(path, packages / path.relative_to(ROOT / "engine"))
    command = Path.home() / ".local/bin/lexcore"
    with TemporaryDirectory() as folder:
        script = Path(folder) / "lexcore"
        script.write_text(f"#!{sys.executable}\nfrom lexcore.__main__ import main\nraise SystemExit(main())\n")
        script.chmod(0o755)
        copy(script, command)
    legacy = command.with_name("dictionary")
    if not legacy.exists() and not legacy.is_symlink():
        legacy.symlink_to(command.name)
    print(packages / "lexcore", command)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", type=Path, nargs="?", help="Directory of verified release databases")
    parser.add_argument("--public", action="store_true", help="Build from Open English Wordnet 2026")
    parser.add_argument("--archive", type=Path, help="Local OEWN .xml.gz for --public")
    parser.add_argument("--auto", action="store_true", help="Build only on first installation")
    args = parser.parse_args()
    if args.auto:
        if args.stage or args.public or args.archive:
            parser.error("--auto cannot be combined with an explicit data source")
        data = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share") / "dictionary"
        args.public = not any((data / n).exists() for n in (
            "lexicon.sqlite3", "metadata.sqlite3", "public.sha256"
        ))
    if (args.public and args.stage) or (args.archive and not args.public):
        parser.error("Use --public [--archive FILE] or a verified release directory.")
    install(args.stage, public=args.public, archive=args.archive)
