# LexCore

Read-only English dictionary engine with a Python API and JSON CLI. Lookup requires the verified local databases. It records no history and does not require the Dictionary plugin.

## Quick start

On Linux with Python 3.11 or newer, run these commands from the repository root with the system Python. The first command downloads a checksum-pinned Open English Wordnet 2026 archive and builds both databases. Subsequent lookups are offline. The tested build contains 126,570 normalized headwords and uses about 124 MiB for the indexes.

```sh
python3 install.py --public
python3 -m lexcore lookup dictionary --limit 1
python3 -m unittest discover -s tests
```

Add `$HOME/.local/bin` to PATH to use the short command. To build from an already downloaded archive, use `python3 install.py --public --archive wordnet.xml.gz`. An existing installation is protected from replacement. Use `python3 install.py` for code updates.

The public profile provides definitions, examples, forms, synonyms, contextual ordering, spelling suggestions and available IPA. It has fewer entries and examples than the enriched profile. CEFR levels, Zipf frequencies, supplementary idioms, recorded audio and some contextual cues require additional sources. For optional synthetic speech install eSpeak NG and mpv. See [build notes](builders/README.md).

Original code is [CC0](LICENSE). Third-party content retains [separate terms](LICENSING.md).

## Use the engine independently

```sh
lexcore lookup bank --context 'We sat on the river bank.' --limit 1 --fields definition,examples
lexcore lookup mice
lexcore analyze running
lexcore suggest affe
lexcore synonyms affect --pos verb --limit 1
lexcore pronounce read --context 'I read it yesterday.' --region UK
lexcore pronounce lead --pos noun --region US --speak
echo '{"action":"lookup","query":"affect","limit":1}' | lexcore serve
```

The CLI prints JSON. The worker reads one request per line and closes on EOF.

```python
from lexcore import LexCore

with LexCore() as engine:
    result = engine.lookup("bank", context="We sat on the river bank.", pos="noun", limit=1)
    if result.get("groups"):
        print(result["groups"][0]["senses"][0]["definition"])
```

Use one LexCore per thread. The default directory is ~/.local/share/dictionary under XDG_DATA_HOME. Override it with LexCore(path), DICTIONARY_DATA or the global --data CLI option. The Python package is in the current Python user site and the executable is ~/.local/bin/lexcore. The original dictionary command and Python imports remain available for compatibility. In a virtual environment or after upgrading Python, put this project's engine directory on PYTHONPATH.

## Response version 1

- A successful lookup has query, key, word, id, match, confidence, groups, regions, family, combinations, origins, confused, variant, frequency, zipf, forms and lemmas. Missing entries return suggestions and parts. Invalid inputs set invalid. The query is normalized and limited to 80 characters. Context is optional and limited to 4,096 characters.
- Match reports exact, lemma, phrase, spacing, correction or missing. Confidence describes the headword match. Context scores represent lexical evidence, with no probability interpretation. The engine uses definition, example and synonym overlap, neighboring words and a small set of reviewed cues. Short or ambiguous sentences can give the wrong sense. Explicit pos filters the results. Exact mode keeps the original spelling and bypasses redirection.
- Groups represent parts of speech. Each has id, pos, level, total, offset, senses and regions. Offset and limit apply per group after ranking. An exhausted page has an empty senses list. An absent part of speech returns an empty groups list.
- Sense fields include id, definition, tags, examples, synonyms, antonyms, regions, source and exampleSources. Optional fields include summary, contextScore and wordnetCount. Pass fields as a list to restrict sense output. The ID is always returned. Set example_limit=None in Python for all retained examples. Source data may itself be truncated. IDs depend on normalized headword, part of speech and definition, so ordering changes preserve them and edited glosses get new IDs.
- The enriched profile also uses Wiktionary, EnglishCue, Simple English Wiktionary, Open English WordNet, Tatoeba and editorial examples. Older imported multiword entries combine sources under simple/wn. The regional IPA supplements skip ambiguous readings. Synthetic voices can still mispronounce unusual words. The optional wordnetCount is matched conservatively by overlapping glosses.
- In the enriched profile, frequency comes from wordfreq. English Zipf scores of 5 and above are labeled very common, 4 to under 5 common, 3 to under 4 less common and lower values rare. CEFR-J and Octanove levels apply to the word and part of speech. Neither field is a rating of an individual sense. Missing values stay null.

## Vocabulary helpers

`engine.study_words()` returns an ordered tuple of candidate words from example-bearing entries or the enriched proficiency and frequency indexes. `engine.example_forms(result)` returns attested spellings grouped by headword token for a successful unprojected lookup.
