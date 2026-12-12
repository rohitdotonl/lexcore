# Build the public dictionary

From the LexCore repository root, use Python 3.11 or newer. The public builder uses the standard library. It downloads [Open English Wordnet 2026](https://en-word.net/downloads/english-wordnet-2026.xml.gz), checks SHA-256 before parsing and builds both indexes locally. For offline builds append `--archive PATH` to the builder command. Use a fresh directory.

```sh
stage=$(mktemp -d)
python3 builders/public.py "$stage"
export DICTIONARY_DATA="$stage"
export PYTHONPATH="$PWD/engine"
python3 -m unittest discover -s tests
python3 builders/smoke.py
```

For an installed build use `python3 install.py --public` instead. The installer records the generated checksums locally because SQLite layouts may vary by version. Keep PUBLIC-DATA.txt, CC-BY-4.0.txt and oewn-2026.txt with the databases. See [licensing](../LICENSING.md).

## Optional enriched profile

The remaining instructions describe historical local builds. They require external inputs including an existing uncompressed Wiktionary index with the entries, forms and usage_hints schema in pack.py. The original base export is unavailable here. Use the public procedure above for a fresh clone.

Copy the enrichment scripts to a scratch directory with that input named old.db. Set PYTHONPATH to the absolute engine directory, LEXCORE_ROOT to the repository root and DICTIONARY_DATA to the scratch directory.

Use the source files below. The checksums describe the versions tested. Public exports can change.

- [simple.jsonl](https://kaikki.org/simplewiktionary/English/kaikki.org-dictionary-English.jsonl)
- [wn.gz](https://en-word.net/downloads/english-wordnet-2026.xml.gz)
- [cc0.bz2](https://downloads.tatoeba.org/exports/per_language/eng/eng_sentences_CC0.tsv.bz2)
- [pairs.json](https://englishcue.app/datasets/commonly-confused-english-words.json)
- [idioms.json](https://englishcue.app/datasets/english-idioms.json)
- [phrasal-verbs.json](https://englishcue.app/datasets/english-phrasal-verbs.json)
- [collocations.json](https://englishcue.app/datasets/english-collocations.json)

In the scratch directory, with no existing packed.db or lexicon.sqlite3, run

```sh
sha256sum -c SHA256SUMS
python3 pack.py old.db packed.db
python3 supplement.py packed.db
python3 phrases.py packed.db
ln -s packed.db lexicon.sqlite3
python3 verify.py
python3 metadata.py lexicon.sqlite3 "$LEXCORE_ROOT/builders/inputs" metadata.sqlite3
python3 smoke.py
```

## Rebuild just the linguistic index and voices

The local inputs folder contains the exact new source snapshots, excluded from version control. See METADATA.sha256 for the hashes. The base for this release is the existing enriched v2 lexicon. The SHA256SUMS file covers the older enrichment exports separately. Run the following from the project root with Python 3.14 and the build-only dependency msgpack 1.2.4 installed.

```sh
set -eu
(cd builders/inputs && sha256sum -c ../METADATA.sha256)
stage=$(mktemp -d)
ln -s "$HOME/.local/share/dictionary/lexicon.sqlite3" "$stage/lexicon.sqlite3"
PYTHONPATH=engine python3 builders/metadata.py "$stage/lexicon.sqlite3" builders/inputs "$stage/metadata.sqlite3"
manifest="$PWD/builders/DATABASES.sha256"
(cd "$stage" && sha256sum -c "$manifest")
mkdir "$stage/tts"
for package in builders/inputs/*.xz; do
  tar -xJf "$package" -C "$stage/tts" usr
done
PYTHONPATH=engine DICTIONARY_DATA="$stage" python3 -m unittest discover -s tests
PYTHONPATH=engine DICTIONARY_DATA="$stage" python3 builders/smoke.py
```

SQLite and compression versions can change byte layout. The installer deliberately only accepts the verified release digests. The voice packages here are for this Arch Linux ARM machine. On other platforms use a system eSpeak NG installation. The two SQLite databases are portable.

The data snapshots came from [Open Language Profiles](https://github.com/openlanguageprofiles/olp-en-cefrj), [IPA dictionaries](https://github.com/open-dict-data/ipa-dict/tree/master/data), [wordfreq](https://github.com/rspeer/wordfreq/tree/master/wordfreq/data), [NLTK WordNet](https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/corpora/wordnet.zip) and the Arch Linux ARM packages for espeak-ng, pcaudiolib and libsonic. Terms and attribution are in docs/sources and SOURCES.txt.

Run `python3 install.py "$stage"` to install a verified release. Keep the previous database pair together for rollback. A code-only update uses `python3 install.py` with no stage. The Dictionary app has its own installer.
