# Build LexCore indexes

Run these commands from the LexCore checkout with system Python 3.11 or newer. This example isolates the installed package, commands and data from your normal home directory.

```sh
(
    set -eu
    unset DICTIONARY_DATA PYTHONUSERBASE PYTHONPATH
    export HOME="$(mktemp -d)"
    export XDG_DATA_HOME="$HOME/data"
    echo "Build directory is $HOME"
    /usr/bin/python3 install.py --auto
    export DICTIONARY_DATA="$XDG_DATA_HOME/dictionary"
    export PYTHONPATH="$PWD/engine"
    /usr/bin/python3 -m unittest discover -s tests
    /usr/bin/python3 builders/smoke.py
)
```

## Full build

The default build uses [14 upstream files](sources.json). Each file must match its SHA-256 digest in [SHA256SUMS](SHA256SUMS) or [METADATA.sha256](METADATA.sha256). The historical voice packages in the latter file are unused. For an offline build, put the files under the exact names in the JSON mapping and substitute `install.py --full --inputs /path/to/files`. The sources are copied into a temporary directory. Allow 2 GB of free space beyond your original files.

1. The importer streams English Wiktionary via Kaikki into compressed entries, inflections and regional pronunciation links.
2. The supplemental and phrase builders add learner definitions, examples, word families, confusion notes, idioms and collocations.
3. The metadata builder adds frequency, levels, IPA, spelling indexes and usage hints. The frequency reader supports the pinned wordfreq format only.
4. The installer checks both SQLite indexes, representative lookups and the size budget before replacing an existing compact pair. It records the local checksums in public.sha256 because SQLite output can vary by platform.

5. The installer derives `discovery.sqlite3` from those local files using SQLite FTS5. This index contains searchable definitions, related terms, word forms and phrase links. The extended FTS5 table adds single-word readings outside the common-word and supplemented sets. Keeping them separate bounds the size of the optional vector search and leaves its row mapping intact. The three indexes together must fit within 1.9 GB. Fresh builds publish all three and the receipt together. Updates verify the original pair and reuse the derived index when its schema and base-file signature match. Standalone builders can add it using `PYTHONPATH=engine python3 -m builders.discovery` with DICTIONARY_DATA pointing at the stage.

Upstream exports change. A digest mismatch stops installation. Keep matching input files for reproducible builds. When refreshing a source, review the format and licensing before changing the checksum and rerun the tests. Kaikki has marked its postprocessed export for eventual retirement. See [English data](https://kaikki.org/dictionary/English/).

## Compact build and updates

Use `install.py --compact` in an empty data directory for Open English Wordnet alone. Add `--archive /path/to/wordnet.xml.gz` for offline use. Use `--full` to upgrade a verified compact installation. Normal updates verify and reuse both profiles. Legacy enriched installations are verified against DATABASES.sha256 and retain their existing indexes and voices.

The repository ships code and notices. Review [source credits](../SOURCES.txt) and [licensing](../LICENSING.md) before sharing any generated data. Install eSpeak NG and mpv separately for local synthesized speech.

## Optional semantic ranking

Run `python3 install.py --auto --semantic` to install with local vectors. For an offline full build, add `model.safetensors` and `vocab.txt` from the revision pinned in [semantic.py](semantic.py) to the verified inputs directory and use `--full --inputs /path/to/files --semantic`. The additional files are checked against their own SHA-256 digests. The 14-file base manifest stays unchanged.

For a scratch profile, build the discovery index first. Then run `PYTHONPATH=engine python3 -m builders.semantic "$DICTIONARY_DATA"` and rerun the content benchmark and context audit. Set `--inputs /path/to/files` to avoid downloading the weights. The local search codes depend on the discovery index. Rebuild them if you replace it. The engine ignores stale codes and can look up words without model files.
