# LexCore

**A free, offline English dictionary engine for readers, vocabulary learners and the applications they use.** Built by [Rohit Kumar](https://github.com/rohitdotonl).

Give LexCore a word and the sentence you found it in. It ranks existing dictionary meanings, shows the evidence available for each reading and lets you explore alternatives. A word alone works too. After setup, ordinary lookups run locally without an account, API key or hosted model.

Looking for a desktop dictionary? [Lemma](https://github.com/rohitdotonl/lemma) installs LexCore and adds an Omarchy panel. For your own reader, use Python, the command line or a persistent JSON worker.

[Capabilities](#capabilities) · [Examples](#see-the-difference-a-sentence-makes) · [Install](#quick-start) · [Architecture](#how-it-works) · [Benchmarks](#measured-results) · [API](#integrate-lexcore) · [Privacy](#privacy-and-offline-use)

## Where it fits

| Good fit | Where to be cautious |
| --- | --- |
| Reading prose and choosing among familiar meanings | A short fragment, a metaphor or two very similar senses can defeat the ranking. Keep alternatives accessible. |
| Learning vocabulary through examples, contrasts and recall prompts | Quality varies by source and sense. The project has no learner retention study. |
| Looking up forms, expressions and British or American usage | A regional spelling may have a transcription without a matching recording. New slang and specialist senses may be missing. |
| Adding a local dictionary to a reading app | The host must supply the sentence. A bare word gives the engine no access to the page. |

For authoritative legal or clinical usage, check a specialist source. LexCore works with an English sense inventory. It cannot translate a passage or supply a missing definition from a language model.

## Capabilities

| Task | What the engine returns |
| --- | --- |
| Find an entry | Prefix suggestions, spelling candidates, inflected forms, phrase matches and reverse search by description |
| Read a sentence | Ranked parts of speech and meanings, links to expressions and, where supported, a close alternative |
| Understand a definition | Source wording, usage labels, optional parent meaning, supporting term and simpler explanation |
| Choose a word | Sense-specific examples, synonyms, antonyms, comparisons, collocations and confusion notes where available |
| Hear or practise it | UK and US pronunciation metadata, optional playback, sentence blanks and definition clues |

### See the difference a sentence makes

These are short descriptions of the first readings returned by the [tested enriched installation](docs/benchmarks.md). The last row is a separate expression link.

| Target | Sentence or description | Result |
| --- | --- | --- |
| bank | She deposited money at the **bank**. | Financial institution |
| bank | We sat on the river **bank**. | Edge of a watercourse |
| beam | The crane lifted the steel **beam**. | Structural member |
| beam | A **beam** of sunlight entered the room. | Ray of light |
| Reverse search | fear of heights | acrophobia |
| turned | She **turned** the light off. | *turn off* — deactivate a device |

A lookup can succeed while the explanation needs help. For *collaboration*, the first definition reads “The act of collaborating.” Its separate, AI-written explanation reads “Working together on something.” Keeping the two fields distinct lets readers check the source wording.

## Quick start

On Linux, use a regular account with Git and system Python 3.11+ with user packages enabled. The commands below install from a checkout. The optional [Bash installer](install.sh) fetches the main branch for you.

```bash
git clone https://github.com/rohitdotonl/lexcore.git
cd lexcore
/usr/bin/python3 install.py --auto
/usr/bin/python3 -m lexcore lookup dictionary --limit 1
```

The first build downloads source data and builds local indexes. Allow several GB of temporary space, especially for model conversion. Add `$HOME/.local/bin` to PATH for the shorter `lexcore` command. To update a clean checkout, run `git pull --ff-only` and repeat the installer. Restart long-running readers to pick up changes.

### Choose an installation

Use one of these option sets with `/usr/bin/python3 install.py` from the checkout. For a new installation, choose the profile you want directly.

| Option | What it installs | When to use it |
| --- | --- | --- |
| `--auto` | Enriched dictionary on first install, verifies existing data on update | Start here for general reading |
| `--compact` | Open English Wordnet in a fresh data directory | Smaller vocabulary, no enriched recording links |
| `--full` | Enriched data, including an upgrade from compact | Broader vocabulary, forms, usage and regional data |
| `--auto --semantic` | Adds local English vectors | Rank by similarity as well as lexical evidence |
| `--syntax` | Enriched data and a lightweight grammatical classifier | Help choose the part of speech without neural sense inference |
| `--senses` | Also installs vectors and Ettin 150M | Compare competing definitions in context |
| `--fallback` | Adds ModernBERT 395M to the 150M configuration | Give uncertain decisions a second pass, with higher latency |

The last two profiles require [uv](https://docs.astral.sh/uv/) and compatible wheels. On upgrades, omitting a flag can leave an installed feature in place. Use `--fallback` to replace the retired 1B model. Use `--parents` on an existing enriched build to add broader definitions. See the [build guide](builders/README.md) for local inputs, isolated installations and [compression of existing data](builders/README.md#compress-an-existing-enriched-dictionary).

<details>
<summary>Data paths, compatibility and recovery</summary>

The installer writes to `$XDG_DATA_HOME/dictionary`, normally `~/.local/share/dictionary`. A reader can override this with `DICTIONARY_DATA`, an explicit Python path or the global CLI option `--data`. The installer uses the XDG location independently of that override. The original `dictionary` command and Python package remain available.

If the CLI is missing, try the module command above and check the interpreter and PATH. After a Python upgrade, reinstall into the new user site. If checksum verification fails, preserve the files and investigate the mismatch before rebuilding. Run `lexcore status` to see which optional features are active, missing or out of date. Copy or restore the whole data directory, including its `.sha256` receipt. Indexes built before receipt-based matching still depend on file timestamps, so preserve those or run the installer again afterwards. Test a fresh profile with an isolated home as described in the build guide.

</details>

## How it works

```mermaid
flowchart TD
    A[Word and optional sentence] --> B[Resolve spelling, forms and expressions]
    D[(Local SQLite indexes)] --> B
    B --> C[Rank grammatical groups and meanings]
    C --> E{Eligible sentence and model?}
    E -->|No| R[Assemble readings and study material]
    E -->|Yes| F[Ettin 150M]
    F -->|Primary scores| R
    F -->|Uncertain and fallback installed| G[ModernBERT 395M]
    G --> H[Combine scores]
    H --> R
```

1. **Resolve the entry.** [Spelling and phrase matching](engine/lexcore/spelling.py) can connect a surface form to a base word or recognise a separated expression. The result can include both the selected word and a phrase.
2. **Rank the available readings.** [Lexical ranking](engine/lexcore/ranking.py) uses evidence such as definitions and examples. Frequency and grammatical cues help with defaults. Optional syntax and vectors supply additional evidence.
3. **Compare definitions when warranted.** The [sense ranker](engine/lexcore/contextual.py) scores a shortlist, often up to eight readings. A close margin or a high abstention score can trigger the larger model. When both score vectors are compatible, the blend gives 35% weight to Ettin and 65% to ModernBERT. These scores are internal ranking signals, not calibrated probabilities.
4. **Prepare the response.** [The Python reader](engine/lexcore/__init__.py) groups senses, applies result limits and adds display examples. Plain searches skip neural sense inference. The [CPU workers](engine/lexcore/sense_worker.py) load on demand, so the first contextual request can take seconds.

### Data and coverage

The compact profile uses [Open English Wordnet](https://en-word.net/). Enriched builds draw on additional sources including English and Simple English Wiktionary, EnglishCue, Tatoeba and wordfreq. The [source register](SOURCES.txt) records provenance. A spelling, an entry key and a meaning count different things. The tested lexicon held **1,374,256 distinct keys** across **1,510,169 entry rows**.

SQLite allows a reader to fetch individual entries and search a separate full-text index locally. Fresh enriched builds use [format 3](engine/lexcore/codec.py), sharing a zlib dictionary across independently compressed entries. The reader also accepts format 2. Code updates alone leave the existing lexicon format intact.

Examples and explanations can include prewritten AI material. Clients can inspect `exampleSources` and `explanation.source` for `lexcore-ai`. Editorial checks and coverage tests cannot guarantee that every paraphrase preserves nuance. Keep labels, the original definition and its source visible.

## Measured results

[Benchmark notes](docs/benchmarks.md) cover the hardware, sample, latency distribution, model trade-offs and reproduction limits for [376702e](https://github.com/rohitdotonl/lexcore/tree/376702ea09d57f5977ce8a1660077dc77e9229b1).

| Check | Result | Interpretation |
| --- | ---: | --- |
| Contextual first choice | 761/1,000 | Exact sense ID on previously used dictionary citations with the test example masked |
| Warm median / P95 | 1.9 / 4.8 ms plain, 134 / 460 ms contextual | One CPU run, including masking for contextual requests |
| Reverse search | 99/120 first, 115/120 top five | Fixed descriptions |
| Spelling | 198/200 top three | Synthetic errors |
| Active installation | 1.660 GB | Enriched format 2, 150M + 395M, Python packages, dedicated runtime and launchers |

### Study coverage

All 2,637 first readings in the tested study list had three distinct examples, a simpler explanation and both UK and US IPA. All 2,637 study words had both types of practice question. Only 637 had synonym comparisons. These are availability checks on a selected list. They say little about rarer senses, teaching quality or long-term recall.

The [ten-category reader scorecard](docs/reader-scorecard.md) defines the fixed weights and the historical baseline. **9.5/10 is a target.** This run checks individual measures and leaves the editorial categories unrated.

## Integrate LexCore

```python
from lexcore import LexCore

with LexCore() as reader:
    result = reader.lookup("bank", context="We sat on the river bank.", limit=1)
    for group in result.get("groups", []):
        for sense in group["senses"]:
            print(group["pos"], sense["definition"])
```

To use the engine as a dependency in a virtual environment, install the package with pip. This adds only the Python code. Build the data once with `install.py`, or point `DICTIONARY_DATA` at an existing directory. The optional models also need the runtime that `install.py` sets up for the same Python version.

```sh
pip install git+https://github.com/rohitdotonl/lexcore.git
```

Keep one reader per thread. For a separate process, send one JSON object per line to `lexcore serve`. A persistent worker reuses open indexes and model state. Clients can [release idle inference workers](docs/integration.md#idle-inference) while keeping recent scores in memory.

```sh
lexcore reverse 'fear of heights'
lexcore study collaboration
lexcore status
echo '{"action":"lookup","query":"bank","context":"We sat on the river bank.","span":[20,24],"limit":1}' | lexcore serve
```

Python clients that always need a final answer can use `reader.lookup_progressively()` to receive a provisional definition during the same lookup. See the [integration guide](docs/integration.md) for response fields, previews, selection offsets, study cards and JavaScript. The [Chromium prototype](clients/chromium/README.md) requires Linux native messaging and permission to load unpacked extensions. Web and mobile hosts must supply a bridge to the engine. The JavaScript module alone cannot run the Python dictionary.

## Privacy and offline use

The engine opens dictionary indexes read-only and keeps no personal history. Client applications may save visits. Shell history can retain arguments, so pass private sentences through standard input or Python. The engine itself never reads the screen or clipboard.

Setup may contact GitHub, dictionary providers, Hugging Face and a Python package index. After setup, local ranking needs no network. Pronunciation metadata alone triggers no download. Explicit recording playback may request a word-identifying file from Wikimedia and cache up to 32 MiB under `$XDG_CACHE_HOME/dictionary/audio` (normally `~/.cache/dictionary/audio`). Local synthesis uses eSpeak NG and mpv.

## Development and priorities

For the audio tests, provide eSpeak NG or bundled voices. From a checkout with data installed, follow the [maintenance notes](AGENTS.md).

```sh
PYTHONPATH=engine /usr/bin/python3 -m unittest discover -s tests
PYTHONPATH=engine /usr/bin/python3 builders/smoke.py
node --test tests/client.test.mjs
```

Without installed data, build an 80-word sample in under a second. It covers the compact profile. Tests that need enriched data or models are skipped, so run the full set before a release.

```sh
sample=$(mktemp -d)
python3 tests/sample.py "$sample"
DICTIONARY_DATA="$sample" PYTHONPATH=engine python3 -m unittest discover -s tests
```

The next evaluation priorities are independent prose with human sense labels, review of example quality beyond the study list, and lower tail latency without losing correct readings. Track storage against the **2,000,000,000-byte** budget including dedicated dependencies. Review the [experiment decisions](docs/experiment-decisions.md) before revisiting a ranking or inference design.

## Credits and reuse

The original software is dedicated under [CC0](LICENSE). Other terms apply to data and models. Open English Wordnet is distributed under CC BY 4.0 and derives from Princeton WordNet. Preserve the [public data credits](PUBLIC-DATA.txt) and [upstream notices](LICENSING.md). Review the [full source list](SOURCES.txt) before redistributing any built index.
