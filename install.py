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


def publish(directory, data, files):
    """Keep the old pair available for rollback until all replacements succeed."""
    backups = {}
    try:
        for name in files:
            dest = data / name
            backup = directory / (name + ".old")
            if dest.exists():
                os.link(dest, backup)
            os.replace(directory / name, dest)
            backups[dest] = backup
    except BaseException:
        for dest, backup in backups.items():
            if backup.exists():
                os.replace(backup, dest)
            else:
                dest.unlink(missing_ok=True)
        raise


def install(stage=None, *, public=False, archive=None, full=False, inputs=None, semantic=False,
            senses=False, syntax=False, parents=False, fallback=False):
    senses = senses or fallback
    if not site.ENABLE_USER_SITE:
        raise SystemExit("Use the system Python with user packages enabled.")
    data = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share") / "dictionary"
    manifest = data / "public.sha256"
    names = ("lexicon.sqlite3", "metadata.sqlite3")
    existing = any((data / n).exists() for n in (*names, manifest.name))
    if public and existing:
        raise SystemExit("Existing dictionary detected. Use a fresh XDG_DATA_HOME for a separate build.")
    if existing or stage or not (public or full):
        reference = manifest if stage is None and manifest.exists() else ROOT / "builders/DATABASES.sha256"
        expected = {name: digest for digest, name in
                    (line.split() for line in reference.read_text().splitlines())}
        if set(expected) != set(names):
            raise SystemExit("Invalid database manifest")
        for name in names:
            path = (stage or data) / name
            if not path.is_file():
                raise SystemExit("Missing database. Run python3 install.py --auto for a new install.")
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
        if not manifest.exists():
            # Lets derived indexes bind to the verified content, not a timestamp.
            with TemporaryDirectory(dir=data) as folder:
                receipt = Path(folder) / "release.sha256"
                receipt.write_text("".join(f"{expected[n]}  {n}\n" for n in names))
                os.replace(receipt, data / receipt.name)
    from builders.public import copy_notices
    from builders import discovery
    if full and existing:
        from lexcore import LexCore
        with LexCore(data) as engine:
            full = engine.data_profile == "oewn"
    if full or public:
        from builders import full as enriched, public as compact
        data.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=data) as folder:
            candidate = Path(folder)
            if full:
                enriched.build(candidate, inputs)
            else:
                compact.build(candidate, archive)
            receipt = candidate / manifest.name
            receipt.write_text("".join(f"{checksum(candidate / n)}  {n}\n" for n in names))
            discovery.build(candidate)
            extras = ("parents.sqlite3",) if full else ()
            publish(candidate, data, (*names, "discovery.sqlite3", *extras, manifest.name))
    else:
        if manifest.exists() and not stage:
            from builders import packing
            with TemporaryDirectory(dir=data) as folder:
                candidate = Path(folder)
                if packing.prepare(data / names[1], candidate / names[1]):
                    receipt = candidate / manifest.name
                    receipt.write_text(f"{expected[names[0]]}  {names[0]}\n"
                                       f"{checksum(candidate / names[1])}  {names[1]}\n")
                    publish(candidate, data, (names[1], manifest.name))
        discovery.build(data)
    from builders import grammar
    grammar.build(data)
    if syntax or senses or parents:
        from lexcore import LexCore
        with LexCore(data) as reader:
            if reader.data_profile == "oewn":
                raise ValueError("Upgrade compact data with --full to use enriched features")
    if parents and not full:
        from builders.parents import upgrade
        upgrade(data, inputs)
    if semantic or senses or (data / "semantic/signature").is_file():
        from builders.semantic import build as build_semantic
        build_semantic(data, inputs if semantic or senses else None)
    if senses:
        from builders.senses import build as build_senses
        build_senses(data, inputs)
    if syntax or senses:
        from builders.syntax import build as build_syntax
        build_syntax(data, inputs)
        from builders.register import build as build_register
        build_register(data)
    elif (data / "senses/register.json").is_file():
        from builders.register import build as build_register
        build_register(data)
    if fallback:
        from builders.senses import build_fallback
        build_fallback(data, inputs)
    copy_notices(data)
    for path in (ROOT / "docs/sources").glob("*.txt"):
        if path.is_file():
            copy(path, data / "sources" / path.name)
    copy(ROOT / "SOURCES.txt", data / "SOURCES.txt")
    packages = Path(site.getusersitepackages())
    copy(ROOT / "LICENSE", packages / "lexcore/LICENSE")
    for path in (ROOT / "engine").glob("*/*.py"):
        copy(path, packages / path.relative_to(ROOT / "engine"))
    for folder in (ROOT / "engine").iterdir():
        # A module deleted from the source must not stay importable.
        for path in (packages / folder.name).glob("*.py"):
            if not (folder / path.name).exists():
                path.unlink()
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
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--public", "--compact", action="store_true", help="Build only Open English Wordnet")
    mode.add_argument("--full", action="store_true", help="Build enriched data or upgrade compact data")
    mode.add_argument("--auto", action="store_true", help="Build enriched data on first installation")
    parser.add_argument("--archive", type=Path, help="Local OEWN .xml.gz for --compact")
    parser.add_argument("--semantic", action="store_true", help="Install offline English vectors")
    parser.add_argument("--syntax", action="store_true", help="Fit the lightweight English syntax model")
    parser.add_argument("--senses", action="store_true", help="Include vectors and the offline English sense model")
    parser.add_argument("--fallback", action="store_true",
                        help="Include --senses and the optional ModernBERT 395M fallback")
    parser.add_argument("--parents", action="store_true", help="Rebuild broader meanings for existing enriched data")
    parser.add_argument("--inputs", type=Path, help="Local source directory for enriched data or optional features")
    args = parser.parse_args()
    args.senses = args.senses or args.fallback
    if args.stage and (args.auto or args.public or args.full):
        parser.error("Use one data source at a time")
    if (args.archive and not args.public) or (args.inputs and not (
            args.full or args.semantic or args.syntax or args.senses or args.parents)):
        parser.error("Use --archive with --compact or --inputs with enriched features")
    if (args.syntax or args.senses or args.parents) and args.public:
        parser.error("--syntax, --senses and --parents require enriched data")
    if (args.syntax or args.senses) and not args.stage:
        args.full = True
    elif args.auto:
        data = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share") / "dictionary"
        args.full = not any((data / n).exists() for n in (
            "lexicon.sqlite3", "metadata.sqlite3", "public.sha256"
        ))
    try:
        install(args.stage, public=args.public, archive=args.archive, full=args.full,
                inputs=args.inputs, semantic=args.semantic, senses=args.senses, syntax=args.syntax,
                parents=args.parents, fallback=args.fallback)
    except (OSError, ValueError) as error:
        raise SystemExit(f"Installation stopped. {error}") from error
