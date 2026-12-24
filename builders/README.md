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

The default build uses [14 upstream files](sources.json). Each file must match its SHA-256 digest in [SHA256SUMS](SHA256SUMS) or [METADATA.sha256](METADATA.sha256). The historical voice packages in the latter file are unused. For an offline build, put the files under the exact names in the JSON mapping and substitute `install.py --full --inputs /path/to/files`. The sources are copied into a temporary directory. Allow 3 GB of free space beyond your original files.

1. The importer streams English Wiktionary via Kaikki into compressed entries, inflections and regional pronunciation links. The same verified archive supplies a separate parents.sqlite3 index keyed by word and stable sense ID. Rebuild it locally with `python3 install.py --parents --inputs /path/to/files` using the pinned english.gz. Keep this derived Wiktionary data outside Git with its source credits.
2. The supplemental and phrase builders add learner definitions, examples, word families, confusion notes, idioms and collocations.
3. The metadata builder adds frequency, levels, IPA, spelling indexes and usage hints. The frequency reader supports the pinned wordfreq format only.
4. The full builder packs the lexicon into format 3 and verifies every entry and auxiliary table. The installer checks both SQLite indexes, representative lookups and the size budget before replacing an existing compact pair. It records the local checksums in public.sha256 because SQLite output can vary by platform.

5. The installer derives `discovery.sqlite3` from those local files using SQLite FTS5. This index contains searchable definitions, related terms, word forms and phrase links. The extended FTS5 table adds single-word readings outside the common-word and supplemented sets. Keeping them separate bounds the size of the optional vector search and leaves its row mapping intact. The three indexes together must fit within 1.9 GB. Fresh builds publish all three and the receipt together. Updates verify the original pair and reuse the derived index when its schema and base-file signature match. The signature is the verified checksum in `public.sha256`, or in `release.sha256` for a prebuilt pair, so copying the data directory keeps it valid. Earlier indexes bound to a file size and timestamp are still accepted. Standalone builders can add it using `PYTHONPATH=engine python3 -m builders.discovery` with DICTIONARY_DATA pointing at the stage.

Upstream exports change. A digest mismatch stops installation. Keep matching input files for reproducible builds. When refreshing a source, review the format and licensing before changing the checksum and rerun the tests. Kaikki has marked its postprocessed export for eventual retirement. See [English data](https://kaikki.org/dictionary/English/).

## Compress an existing enriched dictionary

Use a trusted, inactive format 2 data directory. This offline command creates a **new** directory next to the original. Allow space for a copy of the data and about 1 GB of temporary files. Leave the original in place for old readers. No model downloads or installation steps are required.

```sh
source_dir="${DICTIONARY_DATA:-${XDG_DATA_HOME:-$HOME/.local/share}/dictionary}"
candidate="$source_dir-v3"
export PYTHONPATH="$PWD/engine"
python3 -m builders.entry_packing "$source_dir" "$candidate"
DICTIONARY_DATA="$candidate" python3 builders/smoke.py
DICTIONARY_DATA="$candidate" python3 -m unittest discover -s tests
```

The builder verifies the original pair against its local receipt or the legacy release hashes. The candidate must pass SQLite integrity checks, row-by-row comparison of IDs, keys, spellings and decoded JSON bytes, and comparisons of forms, usage hints, supplements and combinations. Only then does the builder update matching discovery, vector, grammar and register signatures in the copy and write a new receipt. Stale dependencies stop conversion. Keep all generated data, including the compression dictionary, outside Git with its source notices.

Each format 3 entry is an independent zlib stream. The reader verifies the shared dictionary digest and exposes JSON through a connection-local SQLite view. Supplement blobs retain their original encoding. Python 3.14 can use the standard library Zstandard trainer to choose up to 32 KiB of shared bytes. Earlier Python versions use a deterministic sample of entries. Both use the same zlib reader on Python 3.11 or newer.

## Compare two revisions

`python3 -m builders.parity BASE HEAD` answers the same queries with two checkouts and reports every changed field, with timings. Queries come from the installed dictionary: plain and inflected words, phrases, misspellings, study cards, reverse searches and sentences. It exits with status 1 if anything differs. Pull requests that change the engine run it against data and models installed by the base revision, which also checks that existing installations stay readable. Parity shows that results are unchanged, not that they are correct.

## Compact build and updates

Use `install.py --compact` in an empty data directory for Open English Wordnet alone. Add `--archive /path/to/wordnet.xml.gz` for offline use. Use `--full` to upgrade a verified compact installation. Normal updates verify and reuse both profiles. Legacy enriched installations are verified against DATABASES.sha256 and retain their existing indexes and voices.

The repository ships code and notices. Review [source credits](../SOURCES.txt) and [licensing](../LICENSING.md) before sharing any generated data. Install eSpeak NG and mpv separately for local synthesized speech.

## Optional semantic ranking

Run `python3 install.py --auto --semantic` to install with local vectors. For an offline full build, add `model.safetensors` and `vocab.txt` from the revision pinned in [semantic.py](semantic.py) to the verified inputs directory and use `--full --inputs /path/to/files --semantic`. The additional files are checked against their own SHA-256 digests. The 14-file base manifest stays unchanged.

For a scratch profile, build the discovery index first. Then run `PYTHONPATH=engine python3 -m builders.semantic "$DICTIONARY_DATA"` and rerun the content benchmark and context audit. Set `--inputs /path/to/files` to avoid downloading the weights. The local search codes depend on the discovery index. Rebuild them if you replace it. The engine ignores stale codes and can look up words without model files.

## Optional offline sense model

Run `python3 install.py --full --senses` with system Python and uv on a machine with compatible binary wheels. For local inputs, supply the full and semantic files above plus `ettin/model.safetensors`, `ettin/tokenizer.json` and `ettin/answer_letters.json` under the same `--inputs` directory. Use the exact [pinned revision](senses.py). For a disconnected installation also prepopulate the uv wheel cache for the target Python and platform and export `UV_OFFLINE=1`. A model checkpoint alone is insufficient.

Run `python3 install.py --fallback` for the two-model profile. For local builds include the same three filenames under `modernbert/` from the pinned fallback revision. Both workers use the same runtime. The installer checks the 395M bundle independently and replaces the old files in `senses/teacher` only after the new model passes its smoke check.

The installer checks the three inputs, converts the checkpoint with [sense_graph.py](sense_graph.py), verifies the graph digest and runs a CPU smoke test before publishing the model. Conversion needs extra memory and disk space. The original checkpoint is temporary. Native packages live in a private folder under the Python user site. Data under `$XDG_DATA_HOME/dictionary/senses` cannot supply Python modules. Re-run the sense installer after changing Python versions. Close any long-lived readers before testing an upgrade.

Use `LexCore(use_senses=False)` for a per-reader comparison without the extra model. The context, inflection, paired spelling and WiC audits accept `--without-senses`. The grammar audit disables this step on both sides. The separate sense audit measures the whole lookup by default. Add `--replay` to apply the raw eight-choice step to the existing first category after spelling comparison, without the production guards for explicit form links. Replay is a component diagnostic.

Use `python3 install.py --full --syntax` for a grammar upgrade without downloading vectors or a transformer model. The sense profile also fits a four-category grammatical model and binary classifiers for proper names and verb object patterns from the [pinned English Web Treebank training file](https://raw.githubusercontent.com/UniversalDependencies/UD_English-EWT/491be069d36e378f67c29f183699eea88308ea42/en_ewt-ud-train.conllu). For local inputs place `en_ewt-ud-train.conllu` beside `vocab.txt`. Training runs in memory for seven deterministic passes. Only the frequency-based hints and learned parameters go into `senses/syntax.json`. Both the training input and output must match their pinned SHA-256 digests. A missing or invalid model falls back to the existing dictionary classifier. Re-run the installer with `--senses` to add these parameters to an older sense installation.

If the sense graph is present, `--syntax` and `--senses` also derive `senses/register.json` locally from the enriched dictionary. Run `PYTHONPATH=engine python3 -m builders.register` with `DICTIONARY_DATA` set to a separate stage to reproduce just this step. The builder omits the study list and reserved headwords, deduplicates sentences and uses all eligible archaic and obsolete examples plus a deterministic subsample of others. It fits six passes of logistic regression with 7,375 retained features on the tested build. The file includes the source index signature. Missing, malformed or mismatched weights disable this step. No searches, bookmarks or history enter training. Keep derived coefficients outside Git with the dictionary attribution and share-alike notice.

By default `LexCore(use_senses=False)` disables both optional steps. Pass `use_syntax=True` alongside it to isolate the new grammatical model. Use `LexCore(use_syntax=False)` to keep only the optional definition comparison. The part-of-speech audit disables the definition step on both sides since it operates after the category decision.

## Spelling index storage

The full and compact builders use the pair of columns in each of `grams`, `edits` and `joined` as its primary key in a SQLite `WITHOUT ROWID` table. A set of distinct trigrams or deletions is generated per vocabulary ID. The joined forms preserve each original word alongside its folded spelling. The query interface is unchanged. For installations with a verified local `public.sha256` receipt, the installer packs a staged copy once and publishes the checked metadata and updated receipt together. A duplicate pair fails the upgrade. Externally pinned stage files keep their original checksums.

To compare two builds, keep both metadata files outside Git and run

```sh
PYTHONPATH=engine python3 -m builders.packing_audit OLD/metadata.sqlite3 NEW/metadata.sqlite3
```

The audit compares the three pair streams in sorted order and the ranked corrections for 300 seeded one-letter deletions per profile. The order of the two readers alternates. Each timing pair gives median and 95th percentile milliseconds on a Linux ARM64 laptop with concurrent evaluation.

| Profile | Metadata bytes before → after | Pairs matched | Identical corrections | Time before → after |
|---|---:|---:|---:|---|
| Full | 249,675,776 → 122,851,328 | 6,106,040 | 300 / 300 | 4.32, 13.43 → 4.34, 13.27 |
| Compact | 84,402,176 → 38,420,480 | 2,189,360 | 300 / 300 | 2.69, 5.57 → 2.73, 5.59 |

These measurements compare staged upgrades to their original databases. File sizes depend on SQLite and source versions. Suggestions matching the original list establish consistency on these inputs. They do not measure the linguistic accuracy of corrections.

## Larger model experiment

Use a working enriched installation with `--senses` and a separate development directory. These commands compare the standalone 395M model with the primary model. Use a primary-only installation for the control. Set `WORK` to a fresh absolute path outside the checkout. The downloaded model is [ModernBERT-Large-Instruct-WSD](https://huggingface.co/sign/ModernBERT-Large-Instruct-WSD/tree/e26867fb25a86e7491b9f08a0216e93dcff3dec0) under Apache 2.0. Allow several GB of temporary disk space and memory. The converter checks the SHA-256 hashes of the checkpoint, tokenizer, answer labels and output graph. It loads no model scripts. Keep all data, weights and archives out of Git.

```sh
set -eu
mkdir -p "$WORK/source"
url=https://huggingface.co/sign/ModernBERT-Large-Instruct-WSD/resolve/e26867fb25a86e7491b9f08a0216e93dcff3dec0
for file in model.safetensors tokenizer.json answer_letters.json
do
  curl -fLsS "$url/$file" -o "$WORK/source/$file"
done
uv venv --python /usr/bin/python3 "$WORK/env"
py="$WORK/env/bin/python"
uv pip install --python "$py" --only-binary=:all: onnx==1.23.2 onnxruntime==1.32.0 tokenizers==0.23.3 numpy==2.5.5
export PYTHONPATH="$PWD/engine:$PWD" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1
"$py" -m builders.teacher_audit "$WORK/model" --build "$WORK/source"
"$py" -m builders.teacher_audit "$WORK/model" --exact
"$py" -m builders.teacher_audit "$WORK/model" --regional
```

For external comparisons, supply the local archives described in the [evaluation notes](../README.md). Run each command from the same shell. These use the development splits and preserve both sentences’ example exclusions.

```sh
"$py" -m builders.teacher_audit "$WORK/model" --wic "$WORK/WiC_dataset.zip"
"$py" -m builders.teacher_audit "$WORK/model" --mcl "$WORK/MCL-WiC.zip"
```

The exact and paired reports include a paired 95% bootstrap interval for the change in percentage points, resampling whole headwords 2,000 times. The regional check substitutes spellings in otherwise identical sentences, masks both forms and scores each variant independently against the shared gloss. Agreement can include shared mistakes. The candidate runs directly in the evaluation process while the regular model uses its own worker. Use the same worker configuration for both models in a separate timing test.

### Timing and direct definition checks

To measure the lookup the reader waits for, run this separately on an otherwise idle machine. Both graphs use the installed offline worker runtime. Keep the two readers open. Warm each with one bank lookup, then alternate which model goes first on the first sentence of each of 60 random development pairs per archive. The script reports the initial call separately, warm median and p95 milliseconds, and final per-worker Linux RSS in KiB. RSS includes shared pages and excludes the client. Each reader verifies its own graph, tokenizer and answer labels. Run the script in its own process.

```sh
"$py" -m builders.teacher_timing "$WORK/model" "$WORK/WiC_dataset.zip" "$WORK/MCL-WiC.zip"
```

A separate experiment uses [GliteTech lexEN v2](https://github.com/GliteTech/lexen/tree/b0f98bd1f6e6b544a04e64a5ac7383070f98a319) with the English WSD framework of Raganato et al. (2017) and Maru et al. (2022). Follow the [dataset licence](https://github.com/GliteTech/lexen/blob/b0f98bd1f6e6b544a04e64a5ac7383070f98a319/LICENSE). The upstream Maru benchmark is CC BY-NC 4.0. Use lexEN only for local non-commercial research evaluation. Keep it outside the repository, training data, builds and releases. The second input is Princeton University’s WordNet 3.0 via NLTK. See wordnet/LICENSE in that archive. The script verifies both input hashes.

```sh
curl -fLsS https://raw.githubusercontent.com/GliteTech/lexen/b0f98bd1f6e6b544a04e64a5ac7383070f98a319/data/lexen-v2/items.jsonl -o "$WORK/items.jsonl"
curl -fLsS https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/corpora/wordnet.zip -o "$WORK/wordnet.zip"
"$py" -m builders.lexen_audit "$WORK/items.jsonl" "$WORK/wordnet.zip" "$WORK/model" --half 1
```

The development half uses headword buckets 0–4. The evaluation half uses 5–9. Match WordNet glosses and synonyms to the dictionary without the sentence or answer. Require multiple readings in the supplied part of speech, an alphabetic lemma, one instance of the target form and a unique mapping for every accepted key. Other candidates can remain unmapped. Mask matching example sentences and compare the first one and first two dictionary IDs against all mapped answers. The default uses only the lemma and part of speech. Report reviewed items separately. The interval resamples whole headwords. This is a selective proxy with alignment errors, unsuitable for comparison with published lexEN scores.
