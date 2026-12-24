# LexCore maintenance

This repository owns the read-only engine. Keep UI state, user history and Omarchy integration in the separate Lemma repository.

- Before changing ranking, model routing or inference performance, read [experiment decisions](docs/experiment-decisions.md). Identify what differs from the closest prior trial and record new decisions there.
- Review README.md with each change. Update it in the same commit when engine capabilities, API or CLI behavior, data coverage, installation or privacy change. Check the sibling project’s README when a change affects both the plugin and the engine.
- engine/lexcore/__init__.py defines the public Python API. __main__.py dispatches CLI and JSON lines. Keep version 1 responses compatible and preserve the legacy dictionary imports and command.
- core.py runs a lookup in stages: find the entry, gather readings, rank, apply defaults, respond. entries.py decodes rows. regional.py links British and American spellings. phrase_ranking.py scores expressions. sentences.py cleans examples. confusables.py holds usage notes. text.py has shared normalisation and imports no other module. core.py re-exports their names for existing clients.
- spelling.py handles resolution and expressions. ranking.py scores context. vocabulary.py owns study words and attested forms. audio.py handles explicit playback only. Keep normal lookups offline.
- Use one reader per thread. Never write to installed databases. Build candidates in scratch directories per builders/README.md. Keep source attributions, release digests, the 2 GB installed size budget and the 32 MiB cache limit. Raw inputs and databases stay outside Git.
- Test the source tree before deploying. The audio tests require local eSpeak NG or bundled voices. The test suite uses the installed databases unless DICTIONARY_DATA points at a verified stage.

```sh
PYTHONPATH=engine python3 -m unittest discover -s tests
PYTHONPATH=engine python3 builders/smoke.py
```

For a quick check without installed data, build the sample from tests/sample_words.txt. It skips enriched and model tests and never replaces the checks above. CI runs it on the oldest and newest supported Python.

```sh
sample=$(mktemp -d)
python3 tests/sample.py "$sample"
DICTIONARY_DATA="$sample" PYTHONPATH=engine python3 -m unittest discover -s tests
```

When a change must not alter results, compare it with a checkout of the base revision. Pull requests that touch the engine run this against the full dictionary and both models. Explain any intended differences.

```sh
PYTHONPATH=engine python3 -m builders.parity PATH/TO/BASE .
```

For changes to public behavior, run the sibling Lemma suite with PYTHONPATH pointing to this engine directory. For a code update run `python3 install.py` using system Python. This verifies both installed databases. Check both CLI names and a JSON worker request afterward. A running client may retain old code until its worker exits.

For a fresh build use `python3 install.py --auto` in an empty user data directory. Use --compact for the smaller profile. Keep enriched inputs local. Test both profiles when available. Retain PUBLIC-DATA.txt and all upstream notices.
