# LexCore

An offline English dictionary engine by [Rohit Kumar](https://github.com/rohitdotonl).

Give LexCore the word *bank* and a sentence about a river, and it can bring the waterside meaning to the top. Give it a sentence about depositing cash, and it can lead with the financial institution. Your application gets structured definitions, examples, pronunciations and related words it can display in its own way.

Use LexCore as a Python library, a command-line tool or a JSON worker. It powers [Lemma for Omarchy](https://github.com/rohitdotonl/lemma) and works independently of the desktop. If you want the Omarchy panel, its installer sets up both projects for you.

The [reader scorecard](docs/reader-scorecard.md) tracks ten weighted measures of dictionary quality, including definition clarity, example usefulness and contextual accuracy. It records the evaluation limits and the size of the tested installation.

## Install or update

On Linux, run the following as your regular user. You’ll need Bash, curl, Git and system Python 3.11 or newer with user packages enabled.

```bash
curl -fsSL https://raw.githubusercontent.com/rohitdotonl/lexcore/main/install.sh | bash
```

The [installer](install.sh) downloads LexCore from GitHub and builds the indexes on your computer.

A fresh install downloads about 606 MB from 14 source files and takes several minutes. Allow 3 GB of free space during setup, including temporary compression and verification files. The three finished indexes use about 560 MB on the tested Python 3.14 build, including offline search. Sizes vary by Python and SQLite version. The full builder caps the indexes at 1.9 GB to leave 100 MB of the 2 GB installation budget for code, voices and cached audio. The installer verifies every source against a pinned SHA-256 checksum and removes the temporary files after building.

For optional offline semantic ranking, replace `| bash` in the install command with `| bash -s -- --semantic`. This downloads about 31 MB of pinned [MinishLab English embeddings](https://huggingface.co/minishlab/potion-base-8M) and builds a local search index. Allow about 42 MiB of additional disk space for the full edition or 35 MiB for compact. Once installed, ordinary updates reuse the model. No account, hosted inference or API key is required.

For a lightweight grammar upgrade, use `| bash -s -- --syntax`. This selects the part of speech from a sentence, as in *The sun rose at six* and *The red rose was beautiful*. It can also recognise a common form like *asked* or *books* without a sentence when the dictionary confirms the base word. It needs the full dictionary and adds about 2.5 MB. It works without the vector index or a separate inference runtime. The shell installer upgrades compact data to full.

For closer distinctions between meanings, use `| bash -s -- --senses` instead. This installs the full dictionary, the grammar upgrade, the vectors above and [Ettin-150m-WSD](https://huggingface.co/sign/Ettin-150m-WSD). It requires [uv](https://docs.astral.sh/uv/) and compatible Python wheels. Allow about 360 MiB beyond the vector installation on Linux ARM64, plus temporary build space. This option upgrades compact data to full. Ordinary updates retain installed options. If you already have the sense model, rerun the installer with `--syntax` to upgrade older grammar files. When two close verb meanings differ over whether the verb takes an object, LexCore checks the surrounding words. Compare *We tried to budge the wardrobe* with *The wardrobe would not budge*. This runs offline. The same upgrade uses sentence style to reconsider an archaic or obsolete first choice in contemporary writing. It can still misread short sentences and historical quotations.

To add a second opinion on uncertain lookups, use `| bash -s -- --fallback` or run `python3 install.py --fallback` from the checkout. This includes `--senses` and the 395M [ModernBERT-Large-Instruct-WSD](https://huggingface.co/sign/ModernBERT-Large-Instruct-WSD/tree/e26867fb25a86e7491b9f08a0216e93dcff3dec0) fallback. It adds about 456 MB to the 150M profile and shares its CPU runtime. The two models run offline. On a fresh install, `--senses` alone uses only the 150M model. Existing installations with a legacy 1B fallback continue with the primary model until you run `--fallback`. The installer verifies the replacement before overwriting the three old model files. Restart readers after upgrading.

The extra model compares competing definitions when you supply a sentence. It starts on the first eligible lookup and runs locally on the CPU. A plain word search skips it. It can still pick the wrong meaning, so other readings remain available. If the model cannot load, ordinary ranking continues.

Fresh full builds use a shared zlib dictionary for individual entries (lexicon format 3). The reader also accepts existing format 2 enriched and compact data. Updating code leaves existing lexicon files in their original format. To compress an existing enriched dictionary in a separate directory, follow the [staging guide](builders/README.md#compress-an-existing-enriched-dictionary). Older readers need the original format 2 files.

Run the same command to update the code and verify your existing indexes. The first update of an older locally built dictionary packs the spelling tables offline. Allow 500 MB of temporary free space. This saves about 127 MB in the full dictionary and 46 MB in the compact edition. The first update from an older search index rebuilds it locally. If vectors are installed, it also regenerates their search codes. To upgrade an older compact installation, replace `| bash` with `| bash -s -- --full` in the command above. For a smaller first install, use `| bash -s -- --compact` for Open English Wordnet alone (about 116 MiB).

Try your first lookup with `/usr/bin/python3 -m lexcore lookup dictionary --limit 1`. Add `$HOME/.local/bin` to PATH for the shorter `lexcore` command.

### From a checkout

Run `python3 install.py --auto` to install or update without the shell wrapper. To build offline from the [original archive](https://en-word.net/downloads/english-wordnet-2026.xml.gz), use `python3 install.py --public --archive wordnet.xml.gz` in a fresh data directory. See the [build guide](builders/README.md) for an isolated build that leaves your installation alone.

Fresh full builds include parent definitions. On an existing full installation, run `python3 install.py --parents` once or pass `--parents` to the shell installer. This downloads the pinned English Wiktionary archive again (534 MB) and keeps a 4.8 MiB local index. Use `--inputs /path/to/files` with the Python installer to supply `english.gz` locally. Ordinary updates and lookups do not request this download.

## Data and coverage

| | Compact | Full (default) |
| --- | --- | --- |
| Distinct words and expressions | 126,570 | 1,374,256 |
| Approximate local footprint | 116 MiB | 538 MiB |
| Definitions, synonyms, examples, spelling suggestions and IPA | Where available | Where available |
| Additional idioms, CEFR levels, word frequencies and recorded pronunciation links | Unavailable | Where available |

The compact build uses [Open English Wordnet](https://en-word.net/). It runs offline after setup. Install eSpeak NG and mpv separately for optional local speech. The enriched build draws from several additional datasets with different redistribution terms. Those databases are excluded from this repository. The same engine can read either build.

## Command line

```sh
lexcore lookup bank --context 'We sat on the river bank.' --limit 1 --fields definition,examples
lexcore reverse 'fear of heights'
lexcore study depend --context 'It depends on the weather.'
lexcore lookup mice
lexcore analyze running
lexcore suggest affe
lexcore synonyms affect --pos verb --limit 1
lexcore pronounce read --context 'I read it yesterday.' --region UK
lexcore pronounce lead --pos noun --region US --speak
echo '{"action":"lookup","query":"affect","limit":1}' | lexcore serve
```

The CLI prints JSON. For a long-running application, use `lexcore serve` to keep the indexes open. The worker reads one JSON object per line, writes a response for each request and closes on EOF. A malformed request returns an error so the next request can still run.

## Python API

```python
from lexcore import LexCore

with LexCore() as engine:
    result = engine.lookup("bank", context="We sat on the river bank.", pos="noun", limit=1)
    if result.get("groups"):
        print(result["groups"][0]["senses"][0]["definition"])
```

Use one LexCore per thread. The default directory is ~/.local/share/dictionary under XDG_DATA_HOME. Override it with LexCore(path), DICTIONARY_DATA or the global --data CLI option. The Python package is in the current Python user site and the executable is ~/.local/bin/lexcore. The original dictionary command and Python imports remain available for compatibility. In a virtual environment or after upgrading Python, put this project's engine directory on PYTHONPATH.

### Optional contextual preview

For interactive reading, pass `preview=True` in Python or `"preview": true` in a JSON lookup. This runs the usual small model and uses any available cached fallback scores. Only preview requests add `refinementPending`. If it is false, the answer is complete. If true, the leading meaning may change. Repeat the same lookup without the flag to get the full answer. The engine does not start background work. A client can skip refinement if the reader moves on. Use the full result for saved vocabulary and study.

```python
with LexCore() as engine:
    sentence = "She took a seat by the window."
    result = engine.lookup("seat", context=sentence, preview=True)
    print(result)
    if result["refinementPending"]:
        result = engine.lookup("seat", context=sentence)
        print(result)
```

Reuse the same reader or JSON worker for both calls. Each model keeps up to 64 input digests and score vectors in memory to avoid repeating inference. Closing the reader clears them. The cache stores no sentence text and writes nothing to disk. Ordinary lookups retain their existing response format and fallback thresholds.

### Ranking and evidence

For a sentence lookup, a distinctive three-word phrase from a separate example can bring a reading into the model’s eight candidates. The cue must include a content word and occur for only one reading. During a secondary check for another grammatical category or a longer shortlist, a tie between existing readings can bypass the larger model when every challenger and the abstention option are more than two model score units behind. The initial pass retains its normal thresholds. The preview flag also applies to linked base readings.

For plain lookups, the corpus hint and a beginner or intermediate learner level can jointly promote a common grammatical category. Explicit preferences and paired regional spellings retain their existing priority. Display order and dedicated practice prompts stay stable. When there are more than three possible exercises, additional practice prompts favour single blanks with clues shared with the definition. These are selection heuristics. Their effects on retention have not been measured.

A single spelling edit receives extra weight for queries of five or more characters. Reverse search can try attested base forms in a combined query before falling back to partial matches. Both use the installed indexes.

## Reading a result

- The `confused` field covers 196 commonly confused pairs. Each note links two distinct headwords and gives a marked example for each.
- A successful lookup has query, key, word, id, match, confidence, groups, regions, family, combinations, origins, confused, variant, frequency, zipf, forms and lemmas. Missing entries return suggestions and parts. LexCore skips blank definitions and lone full stops. If no readings remain, it reports the entry as missing. Invalid inputs set invalid. The query is normalized and limited to 80 characters. Context is optional and limited to 4,096 characters. Pass optional `span=(start, end)` (or CLI `--span START:END` / JSON `"span": [start, end]`) to mark a specific occurrence in repeated-word sentences or long paragraphs; LexCore uses up to 80 words for syntax and sense scoring in long contexts. It keeps the target sentence intact when it fits and adds neighbouring sentences for very short targets. If the sentence itself exceeds the budget, the window centers on the selected word. Without a span, a unique word in a multi-sentence paragraph can also trigger both models. Above 100 words the automatic sense comparison starts with four readings and can expand on close scores. Repeated targets still require a span, even in the same sentence. The confidence field describes headword resolution only. An exact headword can still have several plausible meanings.
- A plain lookup of a rare or unlisted-frequency exact word can also return up to two suggestions formed by inserting one letter. For example, *padle* retains its fish definition and suggests *paddle*. These suggestions use the local spelling index for lowercase ASCII words of 5–20 letters. An explicit exact lookup, a sentence, a part-of-speech filter or a later page suppresses them.
- Match reports exact, lemma, phrase, spacing, correction or missing. Confidence describes the headword match. Context scores describe sense evidence before the separate part-of-speech adjustment, with no probability interpretation. The engine uses definition, example and synonym overlap, neighboring words and a small set of reviewed cues. Short or ambiguous sentences can give the wrong sense. Explicit pos filters the results. Exact mode keeps the original spelling and bypasses redirection.
- Groups represent parts of speech. Each has id, pos, level, total, offset, senses and regions. Offset and limit apply per group after ranking. An exhausted page has an empty senses list. An absent part of speech returns an empty groups list.
- A nested Wiktionary meaning may include `parentDefinition`, the source entry’s immediately preceding level. That relationship can be figurative. For presentation, prefer `displayDefinition` when present. It repairs a dangling introduction or spacing, or joins a dependent fragment to its parent. A countable reading such as *An instance of such use* can also include the immediately preceding uncountable definition for context. Recall cues mask the answer after this expansion. The original `definition`, source and ID stay intact for links and exact requests. Pass both display and source fields if filtering.
- A part-of-speech group may include `sections` for a page of three or more consecutive meanings with the same short source heading. Each object has a zero-based `start` within the returned `senses` array, a `count` and a plain-text `title`. Add the group’s `offset` when numbering across pages. For example, *run* has sections for moving swiftly and flowing. Headings leave ranking, IDs and saved readings intact. Request `parentDefinition` and `displayDefinition` together when using a field projection to reproduce the full heading checks.
- A short definition can include `glossReading` with the supporting term’s word, pos, id, definition and source. For *visibility*, “The condition of being visible” can expand *visible* to “Able to be seen.” This requires an explicit pattern and a single eligible reading in the target category. The term explains part of the definition and may have a different grammatical role.
- A capitalised query such as *March* can add a proper name alongside *march*. In mixed entries use each group's optional `spelling` for display and for study requests with a sense ID. The lookup key stays lowercase. Word-level frequency, family and expressions describe the shared key. Avoid applying those to an individual name. Use `pos="name"` to request a name directly.
- With optional syntax, `formAlternativeId` on the leading group can point to a verb form in another group when a sentence suggests an *-ed* or *-ing* verb. Only show it when the matching form and its `baseWord` are present. First choices stay in place.
- A group can include `alternativeId` when the first two meanings are close in context and both are in the response. An obsolete, archaic or dated first reading allows a wider score gap for an unmarked alternative (15 points instead of 5). It normally identifies the second sense. With a cluster index, if the first two senses share a cluster, the preview prefers the first eligible reading outside that cluster on the same page. The second model pass also prioritizes readings from outside the initial clusters. Clients can offer that reading without another lookup. The score gap is a heuristic and carries no probability guarantee.
- Sense fields include id, definition, tags, usageLabels, examples, synonyms, antonyms, regions, source and exampleSources. Optional fields include summary, contextScore, wordnetCount and clusterId (when the optional offline `clusters.sqlite3` sidecar is built via `python3 -m builders.clusters` to group near-duplicate sub-senses without altering sense IDs). Pass fields as a list to restrict sense output. The ID is always returned. Set example_limit=None in Python for all retained examples. Source data may itself be truncated. IDs depend on normalized headword, part of speech and definition, so ordering changes preserve them and edited glosses get new IDs.
- The enriched profile also uses Wiktionary, EnglishCue, Simple English Wiktionary, Open English WordNet, Tatoeba and editorial examples. Older imported multiword entries combine sources under simple/wn. For ambiguous readings, a regional IPA supplement can fill a gap when exactly one transcription agrees with that lexical entry, ignoring syllable separators and tie bars. Synthetic voices can still mispronounce unusual words. The optional wordnetCount is matched conservatively by overlapping glosses.
- In the enriched profile, frequency comes from wordfreq. English Zipf scores of 5 and above are labeled very common, 4 to under 5 common, 3 to under 4 less common and lower values rare. CEFR-J and Octanove levels apply to the word and part of speech. Neither field is a rating of an individual sense. Missing values stay null.

For display, use `usageLabels`. A verb such as *read* can take a direct object or stand alone. The panel shows “transitive or intransitive” and the study card explains both uses together. `tags` retains the original labels for filtering. A frequency such as “usually” joins a label only when its scope is clear.

Run `PYTHONPATH=engine python3 -m builders.usage_audit` to count notes across the enriched study list. Of 16,703 readings, 10,415 carried tags and 9,636 had at least one plain-language note, up from 7,481. The display changed on 4,612 readings, including 3,098 with both countability labels and 72 with both transitivity labels. These are coverage counts. Source labels can be incomplete or imprecise.

Run `PYTHONPATH=engine python3 -m builders.gloss_audit` to check supporting terms for alphabetic headwords. The enriched build resolved 15,772 links across 15,751 headwords (4,406 nouns, 3,167 adverbs and 8,199 adjectives), up from 10,383. Compact resolved 1,194 links, up from 882. The audit includes alphabetic references to entries with a matching definition pattern. Both *palaeontologist* and *paleontologist* can now explain *paleontology*. A negative definition such as *not grandiloquent* retains its negation when the reader opens the supporting definition of *grandiloquent*. Each target matched its category, ID, source and text. This checks link integrity. A reader may still find a definition unhelpful.

With the syntax and sense models enabled, `PYTHONPATH=engine python3 -m builders.inflection_audit --surface` tested 2,402 sentences. There were 945 direct matches and 543 correct base words among 544 primary links. Another 133 optional verb links all reached the expected base word. Only 68 of those identified the exact target sense. A trial that automatically promoted verbs instead lost 110 first-choice matches on the two reserved buckets. Keeping these as options preserved 7,370/10,813 first choices, including 3,017/4,123 among single-category words.

An explicit spelling, synonym or short-form pointer may carry a `reference` with the target word, original label, sense ID, definition and source. A short form or synonym must have a single reading in the matching part of speech or exactly one reading that explicitly lists the original word as a synonym. This prevents an ambiguous target from silently supplying its first definition. Qualified short forms and chains of pointers are skipped.

Run `PYTHONPATH=engine python3 -m builders.reference_audit` to check the enriched data. Of 23,442 candidate short-form readings, 5,764 resolved to a definition. These included 240 with multiple target readings, of which 74 selected a later meaning. All 5,764 matched the recorded ID and wording. The synonym checks withhold unsupported clues. See [current study coverage](#study-coverage) for the two practice modes.

## Find a word by meaning

Try `lexcore reverse "person who collects stamps"` or `engine.reverse("study of birds")`. The response has an `available` flag and a ranked list of `results` with a word, part of speech, definition and source. Pass a result’s definition as the lookup context to put the matching definition first when present. Send up to 512 characters. The engine uses the first 12 distinct content words and returns up to eight results by default. Set `limit` between 1 and 50.

The local SQLite FTS5 index searches selected English Wiktionary, Simple English Wiktionary and Wordnet definitions where available. Compact installations use Wordnet alone. The engine tries all of the literal concepts first, then uses related terms, inflections and clues about the kind of answer you want. It can fall back to partial matches. Use `--literal` or `semantic=False` to turn off expansion. If installed, the optional vector model helps rank meanings in context and can supplement reverse search with nearby definitions. A full page of matches usually suffices for a general query. For a person, subject category or negative description, the engine also checks whether a direct match fits that request. When ranking occupations, the action following *who* can help separate roles that share an object. The `vectors` flag reports whether the search has model support. LexCore compares compact sign codes before rescoring 160 candidates with full vectors. If NumPy 2 is available in the reader’s Python environment, it accelerates that scan. The standard-library path uses the same distances and tie order. Each reader can reuse up to 64 recent neighbour lists in memory and releases them on close. A result can still be wrong, especially with negation, rare meanings and abstract descriptions. No hosted model or account is required.

The default search weighs the kind of answer requested, where that subject appears in a definition and how common the headword is. For example, a search for a field of study can prefer the discipline to a person working in it. When a result comes from a supplemental dictionary, passing its definition back as context can identify the intended part of speech and, when the evidence is unambiguous, the corresponding primary meaning.

## Two layers for one meaning

Read `definition` first. When present, `explanation.text` gives a simpler way to read that same sense. The two share one ID, pronunciation and set of examples. A client can request just these fields with `engine.lookup("meticulous", fields=["definition", "explanation"])`. Study cards expose the same fields. If the explanation is absent, keep the dictionary wording. The older `learnerDefinition` field is a raw match and may point to a different meaning.

| Explanation source | How it works |
|---|---|
| `lexcore-rule` | A complete definition matches a restricted pattern. For example, “Of or relating to language.” becomes “Connected with language.” The subject stays intact. |
| `simple` | A selected Simple English Wiktionary explanation matches both the sense ID and the exact alternative text. Changing either invalidates the match. |
| `lexcore-ai` | A prewritten AI paraphrase is tied to a specific sense ID. For example, a material that springs back into shape and a person recovering from adversity have separate explanations for *resilient*. |

All three work offline. Selection and review were AI-assisted. There has been no independent editorial review. Shorter wording can lose detail. Rule matches can still include unfamiliar words. No text is generated during lookup.

## Study cards and app integration

Use `engine.study("depend")["card"]` to prepare one reading. Pass `context` or `pos` to narrow the choice. To revisit exactly the reading you saved, pass its `sense_id` or the CLI option `--sense-id`. A missing reading gives a null card. Clients own scheduling, storage and synchronization.

- A card carries the original sense, including the source, example credits and regional pronunciations. When a Simple English definition can be matched to a reading, `learnerDefinition` provides an additional explanation. Matches are heuristic. Keep the original definition available.
- `grammar` explains supported usage labels. `patterns` shows prepositions from the actual examples. A pattern can be incidental. `combinations` contains curated collocations, and `phrases` lists linked expressions from the dictionary.
- `usageExamples` quotes phrases from this reading’s credited examples. Each item has `kind`, `phrase`, `sentence` and `source`. A following word illustrates one occurrence and may be incidental. Generated practice sentences are excluded.
- `usageContrasts` compares explicit labels across meanings of the same part of speech. Each comparison supplies `label`, `otherLabel`, `otherSenseId`, `definition` and `source` for checking the distinction. Missing tags alone never establish a contrast.
- `family` includes parts of speech and marks derivations linked to the selected sense. `inflections` lists attested forms. Enriched data supports filtering by part of speech and usage labels. Compact data has fewer form annotations.
- `alternatives` gives up to three related readings with definitions, labels and available examples. Comparison checks meaning through shared content and links between readings. It filters marked older, rare and offensive readings, spelling partners, shared lemmas and duplicate definitions. Among matching candidates, it favours familiar words (local Zipf score of at least 3), concise noncircular definitions and readable examples. Less frequent terms and phrases without frequency data can still appear when no familiar match qualifies. Similar words can differ in tone and usage.
- `recall` gives a definition clue with the answer masked where it occurs, plus the expected headword and source. When the wording repeats the answer or the original definition exceeds 20 words, a sense-specific plain explanation can supply the clue instead. The clue credits its actual source. A spelling or synonym reference may supply the underlying meaning. The original sense keeps the reference and its source. A clue can have several reasonable answers.
- `confused` carries the headword-level distinction from lookup. Check which meaning the note discusses before showing it alongside a particular reading.
- `prompts` contains up to three sentence questions for the selected reading. Clients can rotate these locally. The first is also available as `prompt`. Older workers may return only `prompt`. LexCore keeps no learner history and schedules no reviews.
- When a suitable example exists, `prompt` contains a sentence with blanks, an ordered list of the exact missing forms, the complete sentence and its source. An unsuitable or missing example leaves the prompt null.

The [JavaScript client](clients/lexcore.mjs) accepts an asynchronous function that takes a JSON object and returns one response. A desktop host can use the line-based worker, and a mobile or web host can supply a native bridge. The client includes no transport or Python runtime. See [the worker test](tests/client.test.mjs) for a working Node example.

```js
import {lexCore} from "./clients/lexcore.mjs"
const dictionary = lexCore(requestFromHost)
const {results} = await dictionary.reverse("study of birds")
const card = await dictionary.study(results[0].word)
```

### Look up selected text

Web readers can call `await dictionary.lookupSelection(document)` from a lookup button or shortcut before focus changes. The helper reads a single ordinary text selection and nearby text in its block. It passes the exact occurrence as a Unicode character span, even when a word repeats. It returns `null` for unsupported selections, including form fields and editable text. Mark other sensitive regions with `data-lexcore-private`. Use a local request bridge for private or offline reading. There are no background selection listeners.

For native or EPUB reader bridges that already know the selected UTF-16 offsets, call `selectionRequest(text, start, end)` from the same module on a permitted block. The end is exclusive. Pass the returned query and options to the client. With only a word, call `dictionary.lookup(word)`. The [Linux Chromium action](clients/chromium/README.md) provides an optional popup. The Python engine never reads screen or clipboard contents itself.

The optional `lookupProgressively` iterator yields the preview first. Break out of the loop after that result to skip the fallback. Continuing requests a final result only when needed. This requires a worker that supports `preview`.

```js
for await (const result of dictionary.lookupProgressively("seat", {context: "She took a seat by the window."})) {
    render(result)
}
```

For a sentence containing an expression, look at `expression` before the single-word groups. For example, `bank` in “He banked on a quick recovery” can resolve to *bank on*. The selected headword stays available. The optional `expression.usageLabels` list describes the linked meaning, including regional and register labels where available. Minor regional vowel variants appear in `ipaAlternatives` where supported.

With the enriched data, try `engine.lookup("turned", context="She turned the light off.")` or enter `turned the light off` directly. LexCore checks for a separable reading of *turn off* and can also match the expression from *off*. This covers pronouns and some short noun phrases. Try *tripped him up* or *broke it apart*. When the source lacks a separation label, a verb that takes an object can still support a pronoun before a particle. The particle can end the sentence or precede a connector such as *before* or *because*. For example, *She sent it off to the workshop* links to *send off*. Some short noun phrases also qualify, as in *She wrote the debt off after a year*. An explicit inseparable label rules out that inference. If two base verbs fit the same span, an explicit separation label takes priority. For example, *laid him off* links to *lay off*. A full entry such as *hear me out* still takes precedence. A preposition, long object or ambiguous verb can still cause a miss. Punctuation such as a full stop prevents a phrase from spanning two sentences. Pass the returned phrase definition as context when opening the link.

With `--senses`, try `engine.lookup("turned", context="She turned down a generous job offer.")` and `engine.lookup("turned", context="The music was too loud, so he turned it down.")`. Both link to *turn down*. The optional model compares meanings using the complete expression in its original tense, including a supported object of up to four words when present. A separable label gives a meaning priority by default. Other readings that take an object can still compete in context, as in *I mixed them up in the bowl*. It requires a single recognised span within 5–100 words and competing verb readings. It skips ambiguous repetitions, explicit definition links and unsupported gaps. A plain search still skips the model.

Use the comparison’s `senseId` to open its exact reading. The selector checks the part of speech and evidence in the definitions, favours reciprocal links and skips ties, duplicate glosses, inflection pointers and readings marked obsolete or otherwise unsuitable for a general comparison. A related meaning can still differ in scope, register or grammar.

Run `PYTHONPATH=engine python3 -m builders.comparison_audit` to check the links. The enriched study list offered 939 comparisons across 630 words. All 939 matched the target ID and definition, including 396 where a plain lookup would have selected another meaning. This verifies navigation and wording. It does not establish that the two words are interchangeable.

## Vocabulary helpers

`engine.suggest("f", limit=3)` returns up to three matches from the first letter. Read the words from `suggestions` and their parts of speech from `parts`, keyed by word. The default limit is eight. For a single letter, LexCore puts an exact match first and uses word frequency where available to rank the remaining words. Longer prefixes can also match phrases.

`engine.study_words()` returns an ordered tuple of candidate words from example-bearing entries or the enriched proficiency and frequency indexes. `engine.example_forms(result)` returns attested spellings grouped by headword token for a successful unprojected lookup.

## Quality checks

The evaluation sections record experiments at different revisions. Each comparison describes the data, model and sample used at the time. For a local release check, run these commands from the checkout with installed data.

```sh
PYTHONPATH=engine python3 -m unittest discover -s tests
PYTHONPATH=engine python3 builders/smoke.py
PYTHONPATH=engine python3 -m builders.benchmark
PYTHONPATH=engine python3 -m builders.reverse_audit
PYTHONPATH=engine python3 -m builders.extended_audit
PYTHONPATH=engine python3 -m builders.polish_audit
```

The enriched profile includes the additional definitions sampled by the extended audit. For first-reading availability, see [study coverage](#study-coverage). For the latest reverse results, see [reverse search evaluation](#reverse-search-evaluation).

### Context evidence and independent review

When sentence grammar is enabled, LexCore checks local constructions before the optional sense model runs. For example, *They made him smile* favours a verb. A protected category skips the competing category prompt. A direct object after *wore* can favour clothing, and two distinct topic clues within the clause can favour a matching definition. After model comparison, another example with both neighbouring words can break a close tie among the first five readings. These heuristics can be wrong. They preserve the remaining meanings and require no additional downloads. Ordinary word searches skip them.

For a separate blind review, keep source text and reviewer files outside Git. Supply one JSON object per line with `word` and `sentence`, using a single occurrence of the target. Use a new file for each reviewer.

```sh
PYTHONPATH=engine python3 -m builders.context_review prepare "$INPUT" > "$PACKET"
PYTHONPATH=engine python3 -m builders.context_review score "$ADJUDICATED"
```

Preparation shuffles cases and definitions and omits predictions and references. Have two people independently replace each `answer` with an array of all acceptable IDs, or the string `"unclear"` or `"missing"`. Resolve disagreements before scoring. The scorer masks the test sentence, counts exclusions separately and reports how often any accepted ID ranks first or within five. This diagnostic leaves the reader scorecard and its single-reference test unchanged.

### Meanings of inflected words

For a sentence containing a recognised form such as *booked*, the optional model now compares up to eight initial meanings of *book* when dictionary evidence is close. Trying eight in every case misread both “They booked a table for dinner” and “He broke the glass”. The two-point cutoff keeps the four-candidate comparison for stronger leads. It is a development choice.

| Check | Four initial choices | Adaptive |
|---|---:|---:|
| WiC development | 450 / 638 | 454 / 638 |
| English MCL-WiC development | 754 / 1,000 | 758 / 1,000 |
| WiC test | 966 / 1,400 | 967 / 1,400 |
| English MCL-WiC test | 743 / 1,000 | 749 / 1,000 |
| Direct inflection matches | 964 / 2,402 | 981 / 2,402 |
| Correct linked meaning / links with a target | 329 / 495 | 340 / 500 |
| Correct preview / previews shown | 223 / 277 | 215 / 259 |

Fewer previews appeared, with precision rising from 80.5% to 83.0%. The study result held at 1,573 / 2,500. Use the audits in the next section against [5a0cb90](https://github.com/rohitdotonl/lexcore/tree/5a0cb90) and the updated engine. These repeated checks include small differences that may not generalise. Running `PYTHONPATH=engine python3 -m builders.shortlist_latency /path/to/WiC_dataset.zip --forms` on Linux ARM64 during another evaluation gave 103 vs 96 ms median and 187 ms p95 for both across 80 mixed queries. Timing noise and shared load prevent a speed claim.

### Wider sense comparison

With `--senses`, when some definitions did not fit and the first two scores differ by less than 12 points, the worker compares those leaders against up to six unscored readings. A challenger must beat both leaders by at least 7.5 points. When the first pass scored fewer than eight readings, we require a 12-point margin because fewer readings were compared together. We keep decisive first choices after a wider trial misread “He broke the glass.” The cutoffs are development choices. Scores from separate prompts are never treated as probabilities.

Run `PYTHONPATH=engine python3 -m builders.clusters` to build the optional cluster index after installing the enriched data with vectors. With the 150M model, `python3 -m builders.error_audit --bucket 0` (same `PYTHONPATH`) recorded 3,714 first choices and 240 additional preview hits in 5,390 cases, both before and after using the clusters. Bucket 1 recorded 3,797 first choices and 223 preview hits in 5,441 cases with clusters. These tests hide the example sentence during ranking.

On a Linux x86-64 cloud machine with four CPUs worth of processing time, Python 3.13 and the installed 150M model, 1,300 warm contextual lookups took 72.6 ms at the median and 215.1 ms at the 95th percentile. This timing used ordinary lookups with examples available, mixing 500 sentences from each reserved bucket and 300 from study words. This timing used no fallback.

| Diagnostic | Previous shortlist | Wider comparison |
|---|---:|---:|
| WiC test pairs | 956 / 1,400 | 966 / 1,400 |
| English MCL-WiC test pairs | 740 / 1,000 | 743 / 1,000 |
| Reserved examples after metadata filtering | 7,354 / 10,786 | 7,378 / 10,786 |
| Single grammatical category within that set | 3,014 / 4,111 | 3,017 / 4,111 |
| Study examples | 1,567 / 2,500 | 1,573 / 2,500 |
| Direct matches for inflected forms | 948 / 2,402 | 964 / 2,402 |

Reproduce with `builders.wic_audit` and `builders.mcl_audit` using `--split test`, `builders.sense_audit` on both buckets, `builders.context_audit` and `builders.inflection_audit --surface`. Compare with [22de3c8](https://github.com/rohitdotonl/lexcore/tree/22de3c8) on identical inputs. WiC matched 407 same and 559 different pairs. MCL-WiC matched 328 same and 415 different pairs. Both external sets have been checked during development. Small changes on these sets need corroboration on fresh data. Matching a pair does not establish an exact sense or an overall quality grade.

Run `PYTHONPATH=engine python3 -m builders.shortlist_latency /path/to/WiC_dataset.zip` to time the first 80 development sentences in alternating order on a warm worker. One Linux ARM64 run measured 88.2 to 95.2 ms mean, 92.7 to 90.3 ms median and 155.0 to 171.5 ms at the 95th percentile. Expect hardware and load variation. Word-only lookups and suggestions bypass this step.

### Nested definitions

Run `PYTHONPATH=engine python3 -m builders.parent_audit` after building the parent index. The pinned input has 53,549 nested readings. The index retains 52,965 unique eligible links. Through exact lookups, 42,995 resolved across 9,895 headwords, and 347 of these supplied adjusted display text. Case selection, merged or omitted readings and spelling variants can prevent resolution. These figures measure coverage. They do not certify each definition’s quality.

### Browsing related meanings

LexCore keeps narrower readings distinct even when Wiktionary puts them under the same heading. For example, *point* can be a punctuation mark or a mathematical location. Treating the same broader definition as a match on DWUG EN would recover 384 related pairs but misclassify 287 distinct pairs. This diagnostic includes resolved references and compares normalized glosses. The display rule uses only explicit shared parent text on consecutive readings. Run `PYTHONPATH=engine python3 -m builders.parent_audit` to check the sections against their source IDs. The enriched build has 4,742 sections covering 28,544 readings across 3,873 entries. These are coverage counts. The compact profile has no parent index.

### Comparing close meanings

With `--senses`, when exactly two meanings compete and their combined scores differ by at most 6.25, the engine also tries the definitions in reverse order. It averages the two model scores for each meaning if the second comparison accepts a candidate. A separate 5-point cutoff controls the optional alternative link. This also works for longer lists when the two leading readings remain in place after regional matching.

The following enriched results compare [a63eee1](https://github.com/rohitdotonl/lexcore/tree/a63eee1) with the second comparison enabled. Reproduce with the audit commands below, including both reserved buckets. During development we reused identical local model calls keyed by model, tokenizer, marked sentence and ordered options. This cache is absent from the installed engine.

| Check | Before | With second comparison |
|---|---:|---:|
| Reserved exact first meaning | 7,348 / 10,813 | 7,370 / 10,813 |
| Single grammatical category | 2,999 / 4,123 | 3,017 / 4,123 |
| Multiple categories | 4,349 / 6,690 | 4,353 / 6,690 |
| Study examples | 1,564 / 2,500 | 1,563 / 2,500 |
| Both UK and US spellings correct | 294 / 440 | 294 / 440 |
| Direct inflected lookup | 946 / 2,402 | 945 / 2,402 |
| WiC development | 447 / 638 | 448 / 638 |
| WiC test | 955 / 1,400 | 956 / 1,400 |

Of 1,400 reserved examples where the engine offered an alternative, 574 matched the first meaning, 473 the second and 353 neither. Only first matches count toward accuracy. The interface can suppress a link further. In a wider experiment, comparing just the leaders even when more meanings competed improved study examples to 1,580 but reduced WiC test agreement to 948. We kept the narrower rule. These checks informed development, so small gains on repeated tests need fresh independent confirmation. The remaining tables below describe earlier snapshots.


[GitHub Actions](https://github.com/rohitdotonl/lexcore/actions) runs the compact build, engine tests, 4,000 sampled lookups and [content benchmark](builders/benchmark.py) on every push and pull request. To score your own installation, run `PYTHONPATH=engine python3 -m builders.benchmark` from this checkout.

The benchmark checks the first definition and part of speech for everyday words, the first meaning in context, irregular forms and UK and US phonetic transcriptions. It reports each category separately. A single missed case fails the check. The compact profile has 49 cases and the full profile has 143. Paired sentences check changes in meaning and pronunciation, such as *She wound the clock* and *The wound healed quickly*. The full benchmark also checks 38 British and American spelling pairs in both directions. These are regression checks for selected words. They do not measure overall accuracy or the sound quality of recordings.

The [study coverage report](builders/coverage.py) counts first definitions, examples, regional transcriptions and card features across each profile’s study list. It also restores every blanked sentence from its answers and checks its source credit. Run `PYTHONPATH=engine python3 -m builders.coverage` to find coverage gaps locally. Each profile has its own list, and the report measures availability only. Both workflows include it in their summaries.

[The context audit](builders/context_audit.py) takes up to 2,500 examples from ambiguous study words per profile and withholds the exact sentence from the example-overlap score. Run `PYTHONPATH=engine python3 -m builders.context_audit` to compare the result against choosing the default sense. This is a diagnostic on dictionary data. Related examples, duplicate meanings and ranking choices can affect it. It is not an independent estimate of accuracy in everyday reading.

### Reading examples

After sense selection, LexCore favours complete sentences of 6–22 words with an initial capital and terminal punctuation. It lowers the priority of fragments, long quotations, older spellings and verb forms, dates from 1600 to 1899, verse breaks, repeated parentheses, bracketed text and long uppercase words. These signals can also flag ordinary prose, including acronyms. The original evidence order for contextual ranking stays intact.

The [editorial collection](engine/lexcore/examples.py) grew from 72 sentences for 25 readings to 482 sentences for 435 readings. The 410 new AI-written sentences are tied to individual glosses and added only for display. Existing study questions take precedence over these new examples. The sentences have no independent editorial review. Each targets an enriched first reading where no example passed the readability check.

| Readable first example | Before | Ordering alone | With new sentences |
|---|---:|---:|---:|
| Highest Zipf scores (500 words, ties alphabetical) | 388 | 399 | 494 |
| All 2,637 enriched study words | 1,920 | 1,973 | 2,383 |

The check counts a first example that starts with a capital, ends in `.`, `!` or `?`, contains 6–22 words and fits on one line of at most 160 characters without a `LESS_READABLE` flag. All first-reading IDs and previous examples were retained. Five further words have a qualifying sentence later in their practice sets.

Run `PYTHONPATH=engine python3 -m builders.readability_audit` for the enriched study list. In an earlier audit across 10,966 readings with examples on 2,637 lookups, 706 lookups changed example order and 597 readings changed first example. First examples with terminal punctuation rose from 9,539 to 9,596. First examples over 150 characters fell from 1,921 to 1,881. Those containing a long *ſ* fell from 296 to 248. The audit checks that all example texts remain available. These are mechanical signals, not a judgment of relevance.

### Study coverage

When you look up *antics* by itself, the first reading now describes ridiculous behaviour. *Queue* opens on the line of people or vehicles. Supply a sentence and the context ranker chooses independently. The [first-reading list](engine/lexcore/defaults.py) contains 743 AI-assisted first choices and two additional verb preferences, each tied to a specific sense ID. An earlier review added 200 choices for words with a Zipf score of at least 4 and three or more senses. For example, *team* starts with a group of people and *date* with a day on the calendar. Seven use existing licensed definitions from Simple English Wiktionary or Open English Wordnet to fill gaps in the main entries. Pronunciations retain their own credits.

Wave 5 added 251 choices at Zipf 3.8 or above. *Truck* opens on the vehicle, *concert* on a musical performance and *headline* on a title. Twenty new explanations preserve reading aids for changed defaults. For other bare headwords, a marked specialist, regional or older reading can yield to an unmarked reading in the same part of speech with a readable example or WordNet evidence. A short definition that repeats the headword’s root needs extra caution. Only the next reading can replace it, with at least three readable examples or a WordNet count of five, and the original must lack examples and a reviewed paraphrase.

Across 12,046 exact alphabetic matches at Zipf 3.5 or above, 253 first readings changed. The count of flagged first readings with a supported unmarked alternative in the same part of speech fell from 121 to 108. This diagnostic includes explicit specialist and regional tags and the circular wording check. It excludes inflections and requires a readable example containing the headword or a positive WordNet count for the alternative. The flags are review prompts, since a definition with a shared root can still describe the ordinary meaning.

For a repeatable card sample, use `random.Random(5).sample(sorted(engine.study_words()), 200)` on the enriched profile. Cards with alternatives rose from 45 to 49. Of 73 alternatives, 45 reached Zipf 3, up from 32 of 70. Cards with a single-word alternative below that threshold or missing a frequency fell from 22 to 14. No sampled alternative repeated the headword’s spelling family after the change. These counts measure coverage and frequency, not interchangeability.

The enriched dictionary includes 894 prewritten AI practice sentences for 298 meanings that lacked examples. These appear only when the selected sense has no retained examples. Each is tied to a sense ID and credited as `lexcore-ai` in `exampleSources` and any derived sentence question. They are excluded from sense ranking, observed preposition patterns and the held-out context and inflection audits. They were checked against the definitions with AI assistance and have no independent editorial review. No generation happens during lookup.

The [additional reader examples](engine/lexcore/reader_examples.py) supply 1,841 sentences for 1,307 readings. Each requires a matching headword and sense ID. A teaching sentence can lead the display, with existing editorial examples and inherited regional wording keeping priority. Use `example_limit=None` for the complete set. Added lines carry `lexcore-ai` credit and never vote in sense ranking or supply observed preposition patterns. Review was AI-assisted. Automated checks cover placement, spelling, uniqueness and credit. They cannot establish naturalness or teaching quality.

The first-reading changes include *abandoned* for something deserted, *browser* for software, *mango* for fruit and *telescope* for an instrument. A specific sentence can still select other readings. Definition-only projections and `example_limit=0` skip display processing for examples.

The following results cover the **first reading of each of the 2,637 enriched study words**. They describe availability. The wider dictionary and later meanings can still lack examples. A definition question can be available even when an example is too short or too long for a sentence question.

| Feature | Before the reading review | After |
|---|---:|---:|
| At least one example | 2,384 | 2,637 |
| Three distinct examples | 1,088 | 2,637 |
| Sentence question | 1,892 | 2,637 |
| Either type of question | 2,633 | 2,637 |
| Explain simply | 267 | 2,637 |

All 2,637 first readings have definition questions. Plain explanations use 2,504 AI paraphrases, 118 Simple English definitions and 15 whole-definition rules. A prompt can have several plausible answers. These counts do not measure retention.

Wave 4 raised study coverage from 1,437 by adding 1,185 paraphrases. *Nerve* and *nerves* share a reading. For *cordon*, *geological* and *misfortune*, the synonym and its linked sense must both match their reviewed IDs. Another 500 paraphrases cover non-study first readings. We took alphabetic lowercase headwords without an explanation, excluding names, inflections and form references, with definitions of at least 12 words. Sorting by descending Zipf score (at least 4.5) and then alphabetically gave a cutoff of 4.78.

Run `PYTHONPATH=engine python3 -m builders.polish_audit` for a read-only report. The clean modern example count (2,390 of 2,637) uses the display checks across all examples on each first reading. A sentence must start with a capital, end with punctuation, contain 6–22 words and at most 160 characters, and pass the readability filters for older language and formatting. This estimates readability without dating the examples or counting separate study prompts. The audit also checks low-priority tags on exact alphabetic headwords at Zipf 4.0 or above, counts default overrides and confused pairs, and reports indexed words and senses when the cluster database is installed.

An earlier review changed 77 first choices, including *commute* for travel to work and *decade* for ten years. Of the 526 previous gaps, 49 now use a suitable source sentence on the new first reading and nine use newly supplied sets of three practice examples. The remaining 468 used [study-only prompts](engine/lexcore/study_prompts.py) when source examples are fragments or otherwise unsuitable. These have `prompt.source="lexcore-ai"` and never replace entry examples or contribute to ranking. On the cleaned 2,500-sentence study audit, word-only matches rose from 666 to 681 and contextual matches stayed at 1,567.

Run `PYTHONPATH=engine python3 -m builders.prompt_audit` as an internal consistency check. Before the placement review, the ranker agreed with 372/468 study-only targets and 646/885 entry examples on the first guess. The intended reading was among the first three in the leading category for 450 and 836 respectively. These AI-written cases are development material. Nearby meanings can overlap, and neither model agreement nor complete coverage establishes independent accuracy.

The example checks verify the intended sense ID, matching word, source and exact reconstruction from the blanked prompt. A separate model pass flagged possible mismatches for review. Matching a model prediction cannot certify editorial quality.

Reproduce these counts with `PYTHONPATH=engine python3 -m builders.coverage`. Run `PYTHONPATH=engine python3 -m builders.regional_audit` for the 109 listed UK/US spelling pairs. All 218 first readings had both transcriptions and three examples. The first category matched across 107 pairs. *Cheque* opens on a noun and *check* on a verb. No first reading was just a redirect to its partner or carried the opposite region’s label. These checks measure transcription presence. They do not evaluate speech quality.

### Pronunciation by meaning

All 2,637 enriched first study readings now include UK and US phonetic text, up from 2,617 with both. This measures presence only. Recordings are separate. [LexCore’s supplemental transcriptions](engine/lexcore/pronunciation.py) are AI-written broad phonemic readings marked `ipaSource="lexcore-ai"`. We checked pronunciation choices against the installed lexical sources, eSpeak NG output and reference entries including [duplicate](https://dictionary.cambridge.org/pronunciation/english/duplicate), [permit](https://dictionary.cambridge.org/pronunciation/english/permit), [genomic](https://dictionary.cambridge.org/pronunciation/english/genomic) and [underestimate](https://dictionary.cambridge.org/pronunciation/english/underestimate). No external lookup occurs at runtime.

Run `PYTHONPATH=engine python3 -m builders.pronunciation_audit` with enriched data and eSpeak NG. The [audit](builders/pronunciation_audit.py) compares 18 contrasting pairs in both accents. For example, the noun *permit* has initial stress and the verb has final stress. The check reads recording labels and synthesises speech in memory without playing or downloading it.

| Check | [dae4219](https://github.com/rohitdotonl/lexcore/tree/dae4219) | Reading-specific voices |
|---|---:|---:|
| Expected printed contrast | 16 / 36 | 36 / 36 |
| Different synthesised audio samples | 0 / 36 | 36 / 36 |
| Recording links with conflicting category labels | 9 / 34 | 0 / 25 |

These are targeted regression examples. Different audio samples alone cannot establish naturalness or accuracy. File labels do not verify spoken content, and some recordings lack grammatical labels. Nine conflicting links were withheld. No recordings were added.

### Plural nouns without a sentence

*Belongings* can mean possessions, while *belonging* can mean a feeling of acceptance. When a plural resolves to a noun, LexCore checks for an unqualified plural link to the same base. If the opening senses are explicitly uncountable, a nearby countable-only reading can take priority. The check stops at an unlabelled or mixed reading and examines at most four senses. This word-only rule skips direct entries, explicit exact lookups and sentence searches. The resolved key and reading IDs remain unchanged.

On the enriched installation, `PYTHONPATH=engine python3 -m builders.plural_audit` checked 12,882 forms with plural links to nouns with an uncountable sense. Of 6,496 ambiguous noun lookups resolving to a base entry, 1,766 changed first choice. Exactly one reading contained the plural in non-AI examples for 1,648 lookups. First-choice agreement with that reading rose from 523 to 948. There were 434 gains, nine losses and 67 changes with neither choice matching. This is an internal check of example agreement. The heuristic uses labels from the same dictionary and individual examples can be unrepresentative.

When *malapropisms* opens on “An instance of such use”, the display now supplies the source explanation of that use first. The check requires the first two noun readings of one Wiktionary entry, only the uncountable and countable tags respectively, and a matching word in the earlier definition. This is a textual heuristic. A shared word does not prove the intended reference.

Run `PYTHONPATH=engine python3 -m builders.standalone_audit` on enriched data. Of 278 matching source readings, 275 returned the expanded text in lookup and study, all with recall cues. Three capitalised spellings shared a key with a lowercase entry and the expected expansion was unavailable through that key. These are presentation counts, separate from sentence accuracy.

With the optional sentence model, *She suffered many misfortunes* favours an instance of bad luck. After the noun category wins, a verified plural can move a countable-only second choice above an uncountable first choice when the score gap is below 12. The rule requires a single changed form in the sentence and an explicit plural link.

Run `PYTHONPATH=engine python3 -m builders.plural_context_audit --half 0` and repeat with `--half 1`. The audit masks one eligible non-AI example per reading containing the plural and compares the same model with and without the adjustment. Splitting by base word gave 606 → 641 / 946 and 603 → 643 / 962. Overall, 80 choices gained the example's reading, five lost it and 13 changed between two other readings. Both halves contain development material. This measures internal consistency. The broader inflection check moved from 995 to 997 / 2,403. WiC gained one pair, English MCL-WiC was unchanged and DWUG English balanced agreement stayed at 65.50%.

A separate AI review compared both definitions in ID order against the matching plural uses in the three English treebanks below. Only the word was supplied to the engine. The pilot includes changed defaults for 32 forms across 51 contexts. The reviewer accepted the old choice six times and the new one 45 times. Both were acceptable in three cases, neither in three. For example, neither option for *hearings* captured the sense of formal proceedings. The reviewer knew the rule and some example words. These results cannot establish overall plural accuracy or independent human agreement.

Run `PYTHONPATH=engine python3 -m builders.plural_audit --pilot EWT.conllu GUM.conllu PUD.conllu` with the pinned test files to score the [frozen pairs](builders/plural_pilot.json). The pairs contain source identifiers, sentence fingerprints, candidate IDs and accepted IDs. A changed pair needs fresh review.

### Looking up a word on its own

The full dictionary preserves separate noun and verb roots for forms such as *lives* and *leaves*. This keeps the matching pronunciation and link available when changing category. With the grammar upgrade, the most frequent training category for a spelling seen at least three times can promote a verified form. The link needs a matching definition, a form index record and a base entry. Learner-level headwords and editorial choices take priority. No definition model runs on a bare word.

The word-only audit uses the three pinned test files below. It hides the sentence and measures how often the first result fits the original use. It counts occurrences, so a common word can appear many times. In the subset of plural or conjugated nouns and verbs with a different alphabetic ASCII lemma, both the category and the first reading’s base link or resolved headword must match the treebank. A correct category does not establish the exact meaning.

| Split | Category without upgrade | Category with upgrade | Category and base without | Category and base with |
|---|---:|---:|---:|---:|
| EWT | 5,330 / 6,867 | 5,784 / 6,867 | 618 / 1,596 | 1,218 / 1,596 |
| GUM | 5,768 / 7,617 | 6,306 / 7,617 | 997 / 2,421 | 1,693 / 2,421 |
| PUD | 4,282 / 5,856 | 4,759 / 5,856 | 839 / 1,936 | 1,420 / 1,936 |
| Total | 15,380 / 20,340 | 16,849 / 20,340 | 2,454 / 5,953 | 4,331 / 5,953 |

Add `--word-only` to both audit commands below. Both columns use the same updated dictionary. Preserving separate roots added two eligible GUM occurrences relative to the older table. We examined development examples and monitored test aggregates while refining the rule. Unseen texts may differ.

### Choosing the part of speech

#### Languages and nationalities

A lowercase spelling can point to another capitalisation without explaining the word. When every lowercase reading points to the same spelling, LexCore checks that entry directly. Try *faq*, *CEO*, *DNA*, *BRB* or *Caps Lock*. The returned `word` and group `spelling` follow the source, and `key` stays lowercase. A separate lowercase meaning prevents the redirect. Without a sentence, a phrase or adverb that leads the source entry and also appears in the lowercase references can take priority over unrelated nouns.

Run `PYTHONPATH=engine python3 -m builders.alias_audit` on enriched data. Of 1,904 keys with only matching case references, 1,892 opened the capitalised entry, exposing 3,279 readings. All 1,892 gave the same first ID for both spellings and retained that ID in Study. All 2,005 former spelling-reference IDs could still be retrieved in Study. This checks identity, not whether a definition makes a useful recall cue. Twelve keys did not switch. Of 32 opening definitions with another alternative form or spelling reference, 26 provided a linked explanation. These checks measure retrieval and leave the relevance of individual definitions open.

In the enriched profile, *Polish* as a language has different definitions and regional pronunciations from *polish* as a verb. Try *They speak Polish at home* and *We studied Polish literature*. A capitalised query can select a distinct source entry. Each group then has a `spelling` field. Keep it when requesting a study card. The first eight suggestions can also reflect a capitalised prefix of two or more letters. The lowercase spelling is still the shared key.

`PYTHONPATH=engine python3 -m builders.language_audit` found 64 capitalised entries with lowercase competitors matching the language or nationality rules. In 34 constructed English examples per pattern the first gloss mentioned “language” 34 times for the standalone query, 34 after *speak* and the first category was adjective 34 times before *literature*. These are development checks of specific patterns. They do not establish that every returned gloss is correct. Source wording and capitalisation vary, and an initial capital can also mark a sentence boundary.

#### Names that share a spelling with common words

Try *Turkey* and *turkey*, or compare *May I help you?* with *We depart in May.* The full dictionary checks for an exact case match with a proper name. An initial capital alone provides little evidence in a sentence. To upgrade an older grammar file, run `python3 install.py --syntax`. The previous weights still load.

Run `PYTHONPATH=engine python3 -m builders.name_audit *-ud-test.conllu` on the three pinned files below. The audit uses the enriched dictionary and the grammar model, with definition comparison off. It selects single-occurrence alphabetic tokens of at least three letters from sentences with 3–100 English tokens, where the lowercase dictionary entry previously hid a proper name. It compares the first group with the treebank's proper noun label against noun, verb, adjective and adverb. The baseline always chose the common reading.

| Split | Cases | Proper nouns | Name available | Correct name first | Incorrect name first |
|---|---:|---:|---:|---:|---:|
| EWT | 3,290 | 479 | 369 | 179 | 5 |
| GUM | 3,414 | 539 | 511 | 211 | 6 |
| PUD | 2,789 | 530 | 515 | 217 | 31 |
| Total | 9,493 | 1,548 | 1,395 | 607 | 42 |

Binary accuracy rose from 7,945 to 8,510 of 9,493. The first name choice had 93.5% precision and 39.2% recall. The labels do not tell us whether the selected place, person or other meaning is correct. Test results informed threshold selection, so treat this as a regression check. Only EWT training data supplied learned parameters.

#### Grammatical categories in sentences

The optional [grammar model](engine/lexcore/syntax.py) learns from the [English Web Treebank training split](builders/syntax.py). It uses the target spelling, nearby words, word endings and common grammatical categories. When the target repeats or the predicted category is unavailable, the previous ranking stays in place. Explicit definitions and selected categories take priority.

For a spelling missing from the model’s hint table, the classifier combines suffix and nearby-word evidence with a dictionary grammar score. When the grammar score favours a noun but the classifier prefers another available category, the grammar weight drops from 0.65 to 0.30. This adjustment skips entries where any category starts with an inflection. The local syntax model and its verified digest are unchanged.

With the enriched data and sentence scoring disabled, the change raised correct first categories from 18,951 to 18,974 across 20,346 ambiguous tokens in the pinned test files below. EWT rose from 6,492 to 6,496, GUM from 7,037 to 7,047 and PUD from 5,422 to 5,431. The comparison used the same installed model for both runs.

The earlier comparison below used the enriched dictionary with vectors on Linux ARM64 at [533304b](https://github.com/rohitdotonl/lexcore/tree/533304b), before the first-reading review. Each cell counts correct first categories. The pooled result weights every word occurrence equally.

| English test split | Ambiguous words | No sentence | Previous context ranking | With grammar upgrade |
|---|---:|---:|---:|---:|
| [EWT](https://raw.githubusercontent.com/UniversalDependencies/UD_English-EWT/491be069d36e378f67c29f183699eea88308ea42/en_ewt-ud-test.conllu) | 6,867 | 5,323 | 4,936 | 6,493 |
| [GUM](https://raw.githubusercontent.com/UniversalDependencies/UD_English-GUM/8e168382a25686ca6253deb7c4ef839494ddb154/en_gum-ud-test.conllu) | 7,615 | 5,762 | 5,260 | 7,014 |
| [PUD](https://raw.githubusercontent.com/UniversalDependencies/UD_English-PUD/a697bab43d4111073356de0df5802488bca3de7e/en_pud-ud-test.conllu) | 5,856 | 4,278 | 4,030 | 5,438 |
| Total | 20,338 | 15,363 (75.5%) | 14,226 (69.9%) | 18,945 (93.2%) |

The [audit](builders/pos_audit.py) uses original sentences with 3–100 words and a single occurrence of an ASCII alphabetic target at least three letters long. It keeps dictionary entries offering at least two of noun, verb, adjective and adverb. A missing gold category counts as a miss. This tests grammatical selection only. Several meanings can share the correct category. The EWT development split and dictionary examples informed design. An earlier experiment that gave the treebank classifier priority reached 19,148 correct categories here but reduced exact meaning recovery on the 2,500 dictionary examples from 1,554 to 1,506. The released model gives more weight to dictionary clues when a spelling occurs fewer than three times in the training data. This trades some grammatical accuracy for better meaning selection on less familiar words. These test files were used for evaluation and regression checks, never for fitting. Words may recur across splits.

Download the linked files separately under their respective terms (including the noncommercial restriction on GUM). From the checkout with the optional upgrade installed, run both commands against the same files. The audit verifies their hashes and disables the subsequent definition comparison for both runs.

```sh
PYTHONPATH=engine python3 -m builders.pos_audit --baseline en_{ewt,gum,pud}-ud-test.conllu
PYTHONPATH=engine python3 -m builders.pos_audit en_{ewt,gum,pud}-ud-test.conllu
```

### Offline sense selection

With `--senses`, LexCore first selects a grammatical category and then compares candidate definitions against the sentence. For example, *bank* can refer to a financial institution or the land beside a river even when both readings are nouns. To compare results in Python, open a second reader with `LexCore(use_senses=False)` to disable both optional steps. Use `LexCore(use_syntax=False)` to disable just the grammar upgrade or `LexCore(use_senses=False, use_syntax=True)` to disable just the definition comparison.

The CPU worker uses a locally converted [Ettin model](https://huggingface.co/sign/Ettin-150m-WSD). It starts with up to eight definitions within a 256-token input. For a single recognised inflection it keeps the original sentence. It starts with four readings when the leading dictionary score is at least two points ahead, otherwise up to eight. A close result can trigger one more comparison against unscored definitions. Explicit form links, selected definitions and ordinary lookups without context bypass this step. Ambiguous repetitions and a “none of the above” decision leave the previous ranking in place. A reader reuses its worker until it closes. The Python integration was tested on Linux ARM64. A mobile or browser host would need its own inference runtime or access to the local engine.

If the first category is uncertain, one additional prompt can compare up to three categories. It includes at most three definitions per category and eight in total. A challenger must beat the leading category by 1.5 points for two categories or 2 for three. When the first comparison already ranked definitions, the required margin is 2.5. An incomplete response leaves the order unchanged. If a leading verb ending in *-ed* or *-ing* has only inflection pointers, LexCore can compare definitions from the verified base verb while keeping the original form links. Selecting a category explicitly bypasses this comparison.

On a fixed sample from [c3af5b8](https://github.com/rohitdotonl/lexcore/tree/c3af5b8), the category comparison and syntax adjustment together raised exact first choices from 890 to 895. The comparison alone reached 894. These are development checks on the first cases in dictionary order. They do not estimate accuracy on new text.

| Masked examples | Exact first ID before → after | Wrong category before → after | Target second in leading group |
|---|---:|---:|---:|
| Reserved bucket 0 (500) | 337 → 339 | 31 → 29 | 83 both times |
| Reserved bucket 1 (500) | 356 → 357 | 30 → 28 | 69 both times |
| Study words (300) | 197 → 199 | 18 → 16 | 57 both times |

The sample used `grammar_audit.held_out` and `context_audit.audit` with example placement corrections disabled during selection. Each lookup masked the tested sentence using `context_audit.ranked_groups`. With the offline 150M model on Linux x86-64, the pooled median was 76.3 ms in both runs after ten warmup lookups. The study subset’s 95th percentile rose from 267.8 to 294.4 ms. Timing varies with load.

On this Linux ARM64 installation, data, code, native packages and Lemma together occupied about 1.35 GB before audio caching. The worker consumes additional RAM. The full installer and test procedure are in the [build guide](builders/README.md#optional-offline-sense-model).

#### Gloss hints and order effects

We replayed the same masked examples on [353c947](https://github.com/rohitdotonl/lexcore/tree/353c947) using the offline 150M worker. Each run started with ten warmup lookups. We tested domain and usage tags, parent text for glosses under 60 characters, and up to two synonyms for glosses of four words or fewer. Tags alone had the highest combined score among the seven gloss trials. No combination improved exact matches in all three samples, so prompts retain the original definitions.

For lists of at least three fully scored definitions, we tested a second prompt with the two leading senses. Reversing their score order can repeat their original order when a later option overtakes the first. We also tried reversing their order in the original prompt and limiting the comparison to cases where the first option still led. Each threshold measures the gap after scoring, including the original context evidence.

LexCore keeps the 2.5-point check only when the first option still leads. The worker compares the runner-up first and the leader second, then averages the two score margins while preserving their midpoint. Invalid or abstaining replies leave the original scores intact. The existing two-sense comparison and incomplete shortlists are unchanged.

This rule corrected one first choice in bucket 0 and three in bucket 1 without losing any previously correct choices in either bucket. On the study sample it corrected *alphabetical* and missed *anticipate*, leaving the total unchanged. The broader 4.0-point check tied the baseline in bucket 0. The small gains need confirmation on fresh examples.

Each sample cell gives **exact first IDs / wrong categories / second-place targets**, followed by **median / p95 milliseconds** in parentheses. The last column pools all 1,300 timings. These are repeated development measurements on one machine. Load varied between runs.

| Trial | Reserved 0 (500) | Reserved 1 (500) | Study (300) | Pooled median / p95 (ms) |
|---|---:|---:|---:|---:|
| C1 baseline | 339/29/83 (72.8/244.0) | 357/28/69 (87.1/258.9) | 199/16/57 (104.4/340.1) | 86.2/270.7 |
| Tags | 344/28/80 (79.3/260.8) | 358/28/65 (83.7/250.8) | 199/17/56 (99.3/345.5) | 86.9/277.0 |
| Parent | 335/30/90 (73.2/254.8) | 359/28/66 (69.6/206.6) | 198/16/59 (70.3/216.8) | 70.8/230.3 |
| Synonyms | 337/29/83 (76.1/257.1) | 358/28/67 (77.4/230.4) | 200/16/56 (91.2/297.8) | 81.2/259.0 |
| Tags + parent | 342/29/85 (64.1/222.8) | 358/27/66 (70.4/220.6) | 198/17/58 (91.5/324.3) | 73.5/239.3 |
| Tags + synonyms | 343/28/80 (70.7/232.1) | 357/29/65 (64.2/190.7) | 198/18/55 (72.9/215.8) | 69.4/214.5 |
| Parent + synonyms | 336/30/87 (65.1/226.8) | 359/28/65 (63.7/183.1) | 199/16/58 (83.4/277.0) | 70.6/221.9 |
| All three | 344/29/82 (78.1/263.5) | 356/28/67 (69.4/215.7) | 197/18/57 (87.0/293.1) | 76.9/254.8 |
| Reverse score order, 2.5 | 340/29/82 (67.7/230.1) | 364/28/62 (68.2/192.7) | 198/16/58 (102.2/311.2) | 76.1/229.9 |
| Reverse score order, 4.0 | 341/29/81 (71.4/212.9) | 366/28/59 (88.5/257.2) | 197/16/59 (108.7/314.6) | 86.5/251.1 |
| Reverse prompt order, 2.5 | 341/29/81 (72.3/228.2) | 360/28/65 (78.1/220.0) | 197/16/59 (98.7/290.8) | 80.0/236.3 |
| Reverse prompt order, 4.0 | 340/29/82 (71.4/210.4) | 362/28/62 (62.0/171.5) | 195/16/62 (77.1/217.9) | 69.6/198.0 |
| First option still leads, 2.5 | 340/29/82 (67.2/251.2) | 360/28/66 (80.9/223.4) | 199/16/57 (92.9/276.5) | 79.3/249.9 |
| First option still leads, 4.0 | 339/29/83 (68.8/225.0) | 362/28/64 (66.0/193.4) | 200/16/56 (92.5/278.4) | 73.5/221.4 |

#### Ranking evaluation

The following comparisons isolate the grammar upgrade at [533304b](https://github.com/rohitdotonl/lexcore/tree/533304b). Each column uses the same on-device definition model. The middle column shows an experiment in which a valid treebank prediction always took priority over dictionary scores. It helped with surface forms but overrode useful clues about unfamiliar words.

| Check | Before grammar upgrade | Treebank priority | Combined grammar |
|---|---:|---:|---:|
| Exact study meaning, 2,500 | 1,554 | 1,506 | 1,565 |
| Reserved exact meaning, 10,813 | 7,332 | 6,869 | 7,348 |
| Single grammatical category, 4,123 | 2,999 | 2,999 | 2,999 |
| Direct inflected lookup, 2,401 | 823 | 1,001 | 946 |
| Correct linked meaning, same 2,401 | 219 | 429 | 323 |
| Correct preview / previews shown | 148 / 175 | 291 / 359 | 217 / 264 |

The upgrade affected words with competing categories. Exact recovery within one category remains a separate challenge. On 421 shared spelling examples the combined result was 289 UK, 285 US and 281 correct on both, down from 284 on both. The same 978 Wikipedia contexts scored 70.9% balanced agreement compared with 71.1% before. These are repeated checks. The development process included inspecting errors and comparing alternative weightings on dictionary examples.

##### Earlier definition model results

The following sense measurements predate the optional grammar upgrade. Reproduce that configuration at [e08fad7](https://github.com/rohitdotonl/lexcore/tree/e08fad7).

The deployed profile runs the complete lookup, including spelling comparison and form-link safeguards. Each run hides the tested example from both readers. The local grammar training excludes both word buckets. The results below combine the two buckets on Linux ARM64.

| Exact meaning | Cases | Vectors | Full sense model | Corrected | Lost | In first three |
|---|---:|---:|---:|---:|---:|---:|
| One part of speech | 4,123 | 2,468 | 2,999 | 808 | 277 | 4,016 |
| Several parts of speech | 6,690 | 3,503 | 4,333 | 1,087 | 257 | 5,375 |
| Total | 10,813 | 5,971 | 7,332 | 1,895 | 534 | 9,391 |

Top-one recovery rose from 55.2% to 67.8%. The top three within the chosen part of speech contained the target in 86.8% of cases. These figures measure example recovery and include upstream source overlap. They do not support an overall quality rating.

### Isolating the model step


The component check applies the model to the existing first grammatical category after ordinary ranking. A reserved headword was excluded from local grammar training. Its example was hidden during ranking. These examples may still overlap the pretrained model’s sources. This is an internal diagnostic. The 2,500-example study sample informed the model weight and shortlist length.

| Reserved examples, both buckets | Cases | Vectors | With raw sense pass | Fixed | Lost |
|---|---:|---:|---:|---:|---:|
| One part of speech | 4,123 | 2,468 | 3,001 | 810 | 277 |
| Several parts of speech | 6,690 | 3,503 | 4,339 | 1,092 | 256 |
| Total | 10,813 | 5,971 | 7,340 | 1,902 | 533 |

Run the following from a checkout with the full sense profile. Omit `--replay` to evaluate the full lookup including regional averaging and form links.

```sh
PYTHONPATH=engine python3 -m builders.sense_audit --bucket 0 --replay
PYTHONPATH=engine python3 -m builders.sense_audit --bucket 1 --replay
```

### Learning the weights of existing clues

We tested whether learning the relative weight of model scores, lexical evidence, grammar labels, word overlap and position would improve ranking. The experiment stayed outside the installed engine. On the fixed checks it gained five reserved answers, lost seven study answers and lost ground in both spelling groups.

| Fixed check | Shipped at 41f5879 | Experimental |
|---|---:|---:|
| Reserved examples | 7,375 / 10,786 | 7,380 / 10,786 |
| Study sentences | 1,572 / 2,500 | 1,565 / 2,500 |
| UK spelling | 302 / 439 | 301 / 439 |
| US spelling | 298 / 439 | 296 / 439 |
| WiC development | 453 / 638 | 452 / 638 |
| English MCL-WiC development | 758 / 1,000 | 761 / 1,000 |

The local trial started with 27,149 source examples from the dictionary. We excluded study and external evaluation headwords, repeated sentences and the two reserved grammar buckets. Each headword supplied at most four readings. We masked the example and supplied its grammatical category. For fitting and the internal check, we used cases with one successful model comparison where the target appeared among the scored choices. That restriction makes these cases easier than general lookup. The fixed checks above retain their original denominators.

We fitted regularised softmax weights on 17,334 cases from grammar hash buckets 4–9, used 2,970 cases from bucket 3 for development and kept bucket 2 separate. On that last group the result changed from 2,184 to 2,191 correct out of 2,877, with 28 gains and 21 losses. The paired 95% bootstrap interval for the change was −0.28 to +0.75 percentage points over 1,969 headwords. This is an exploratory measurement. The local fit and its weights are not distributed. The [fixed reference checks](#example-quality-and-current-evaluation) reproduce the shipped baseline.

### Short forms and competing meanings

The [linked sense check](builders/linked_sense_audit.py) covers 1,097 alphabetic headwords in the enriched installation. It scans for entries containing short forms or synonym links. In a grammatical category with at least one resolved link and a competing reading, it takes the first eligible source sentence per sense. It excludes shared examples, inflections and AI examples, hides the target sentence, supplies the part of speech and checks the first ID. The dictionary supplies the labels, so inaccurate source assignments and overlapping meanings can affect the results.

| Local model input | Linked meaning, 478 | Other meaning, 1,934 | Total, 2,412 |
|---|---:|---:|---:|
| Original text, as shipped | 316 | 1,257 | 1,573 |
| Expand short links and synonyms | 389 | 1,228 | 1,617 |
| Expand only with word overlap | 334 | 1,251 | 1,585 |

The experiment replaces a pointer in the model prompt with its target label and a linked definition of up to 170 characters. The last row requires at least one shared content word beyond the headword. Both variants helped linked senses at the expense of other readings. On WiC and MCL-WiC development pairs, the original scored 453 and 758, expansion scored 452 and 758, and the overlap rule scored 453 and 756. We kept the original input in normal lookups.

```sh
PYTHONPATH=engine python3 -m builders.linked_sense_audit
PYTHONPATH=engine python3 -m builders.linked_sense_audit --mode expand
PYTHONPATH=engine python3 -m builders.linked_sense_audit --mode overlap
```

### External same-meaning check

[WiC 1.0 by Pilehvar and Camacho-Collados](https://pilehvar.github.io/wic/) asks whether two sentences use a noun or verb in the same sense. For noncommercial evaluation, download the authors’ archive under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) and run the following commands. The archive is never installed or distributed with LexCore.

```sh
PYTHONPATH=engine python3 -m builders.wic_audit /path/to/WiC_dataset.zip
PYTHONPATH=engine python3 -m builders.wic_audit /path/to/WiC_dataset.zip --split test
```

The audit supplies the headword and grammatical category, leaves both sentences as published and compares the top sense IDs. It ignores target offsets, so repeated words can be ambiguous. A missing answer counts as a miss. It removes examples matching either sentence after ignoring case and punctuation. Shared dictionary sources and possible training overlap remain. Two wrong readings can still have the same ID.

On the enriched installation with vectors at `ef03c5a`, LexCore got 380 of 638 development pairs right and 842 of 1,400 test pairs (60.1%). The balanced test set gave 290 of 700 same-meaning pairs and 552 of 700 different-meaning pairs. One pair had no answer. The audit masked overlapping examples in 602 test pairs. Always predicting the same label scores 50%. These figures measure sense consistency on external labels, separately from exact definition recovery. Future comparisons on this published split are regression checks.

On the enriched installation with the optional sense pass, WiC test agreement rose from 854 to 955 of 1,400 (61.0% to 68.2%). Agreement on same-meaning pairs rose from 295 to 398 of 700. Different-meaning pairs slipped from 559 to 557 of 700. The audit masked overlapping examples on 602 pairs and missed one pair entirely. Development agreement was 446 of 638. The internal context check rose from 1,135 to 1,554 of 2,500. For a comparison with vectors alone, add `--without-senses`. The test set has been used for repeated evaluation.

### Independent English sentence pairs

The [MCL-WiC benchmark by Martelli, Kalach, Tola and Navigli](https://zenodo.org/records/5144515) provides a second external test. Download the authors’ `MCL-WiC.zip` under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The [audit](builders/mcl_audit.py) verifies the archive and reads only the English–English task. It uses the same top-ID method, masking and limitations as the WiC audit above. No sentence pairs are installed, redistributed or used to fit the engine.

```sh
PYTHONPATH=engine python3 -m builders.mcl_audit /path/to/MCL-WiC.zip
PYTHONPATH=engine python3 -m builders.mcl_audit /path/to/MCL-WiC.zip --split test
```

Add `--without-senses` to each command for the vector baseline. At [bb56e7d](https://github.com/rohitdotonl/lexcore/tree/bb56e7d), the enriched installation scored as follows.

| English split | Vectors | With optional models | With models, same meaning | With models, different meanings |
|---|---:|---:|---:|---:|
| Development | 603 / 1,000 | 747 / 1,000 | 331 / 500 | 416 / 500 |
| Test | 600 / 1,000 | 741 / 1,000 | 324 / 500 | 417 / 500 |

The model test result includes 400 of 528 noun pairs, 213 of 298 verb pairs, 104 of 144 adjective pairs and 24 of 30 adverb pairs. There were no missing predictions or matching source examples to mask. This tests agreement on a distinction, not whether either definition is exactly right. Splitting near-identical meanings across IDs can yield a false disagreement. We cannot rule out overlap with upstream pretraining.

A second pass adding grammar and register labels to close options gained 18 exact study meanings, 10 reserved meanings and two MCL-WiC test judgments. It lost 12 WiC test judgments and required extra inference, so it remains outside the engine. The MCL-WiC test split was first evaluated after fixing that experimental rule. Later comparisons reuse the split.

### Current fallback

On 1,000 held-out headwords, switching from the former 1B fallback to 395M reduced warm P95 from 1,997 to 536 ms and saved 328 MB. Exact first choices fell from 776 to 761, with 38 gains and 53 losses. These measurements used an experimental native CPU worker on one Linux x86-64 host. They do not predict timings for the standard Python worker. The sample favoured longer dictionary examples.

### Historical comparison of standalone models

An earlier development experiment compared Ettin-150m-WSD with [Rylo Sign’s Ettin-1B-WSD](https://huggingface.co/sign/Ettin-1B-WSD/tree/e6fc37a7e11fee91a600a0cd8e7423bcc639a1cc). Both use the same dictionary, grammar and ranking rules. We converted the larger model locally, with four bits per transformer weight and a scale per 32 weights. The experimental graph occupies 780,820,106 bytes, compared with 191,155,184 for the installed graph.

| One part of speech per headword | Examples | Current correct | Candidate correct | Gains | Losses |
|---|---:|---:|---:|---:|---:|
| Noun | 630 | 473 | 507 | 70 | 36 |
| Adjective | 238 | 183 | 185 | 22 | 20 |
| Verb | 90 | 68 | 74 | 12 | 6 |
| Adverb | 42 | 26 | 30 | 5 | 1 |
| **Total** | **1,000** | **750** | **796** | **109** | **63** |

Two local runs agreed on every total in the table. Use [the evaluation revision](https://github.com/rohitdotonl/lexcore/tree/c0c0edb) to repeat this comparison. The net gain was 4.6 percentage points, with a paired 95% bootstrap interval of +2.0 to +7.2 points across headwords. Nineteen further choices changed between incorrect readings. The check samples 500 distinct headwords from each reserved grammar bucket and one example per word with seed 45615. It freezes the example links before editorial review, masks the test sentence during ranking and checks the selected dictionary ID. The buckets have been inspected previously. Their sentences may overlap model training, and other definitions may also fit. This measures internal consistency, with limited evidence for verbs and adverbs. It cannot establish accuracy on independent prose or a quality score for the dictionary.

See [the original experiment instructions](https://github.com/rohitdotonl/lexcore/blob/c0c0edb/builders/README.md#larger-model-experiment) for the exact sample, the UK and US spelling check and the external pair comparisons. The larger model takes more memory and computation. No trial model is downloaded during installation.

#### Accuracy and speed outside the internal sample

| Development check | Installed | Larger model | Gains | Losses | 95% interval for change |
|---|---:|---:|---:|---:|---:|
| WiC | 453 / 638 | 454 / 638 | 51 | 50 | −2.83 to +3.38 points |
| English MCL-WiC | 760 / 1,000 | 817 / 1,000 | 121 | 64 | +2.81 to +8.85 points |

These tests supply the headword and part of speech. They ask whether two sentences get the same dictionary ID. Two wrong choices can agree. WiC gained nine correct matches while losing eight correct distinctions. MCL-WiC gained 31 matches and 26 distinctions. The intervals resample headwords and cover sampling variation only. Both development sets have informed earlier experiments. For the final counts we replayed saved model outputs in archive order, keyed by graph, input and answer options. A stopped run resumed after the first 816 MCL-WiC pairs. All 1,000 contributed once to the report.

For 440 dictionary examples with substituted spellings, British accuracy went from 314 to 340 correct and American accuracy from 310 to 340. Both spellings were correct together in 306 cases with the installed model and 336 with the candidate. Both spellings were masked in example matching. This tests spelling consistency on shared senses. It does not measure accuracy on distinct regional usage.

| Local CPU, 120 sentence lookups | Initial call | Warm median | Warm p95 | Final worker RSS |
|---|---:|---:|---:|---:|
| Installed | 690 ms | 81 ms | 188 ms | 361 MiB |
| Larger model | 2,160 ms | 421 ms | 911 ms | 1,079 MiB |

One run on Apple M2 Linux with the same worker runtime for each model. The timings include dictionary lookup. The first call uses *bank*. The larger model improved some measures but had over five times the median wait. We kept the smaller model. A plain headword search skips both models entirely.

#### Direct reading selection on external sentences

We used [GliteTech lexEN v2](https://github.com/GliteTech/lexen/tree/b0f98bd1f6e6b544a04e64a5ac7383070f98a319) locally for non-commercial evaluation. See the [method, credits and data terms](builders/README.md#timing-and-direct-definition-checks). No benchmark items are included or used for training. This estimates agreement with automatically mapped WordNet readings. It is **not an official lexEN score**.

Of 2,411 items in the reserved half, 2,367 had alphabetic lemmas and 2,301 offered multiple readings in the supplied grammatical category. Only 470 had usable mappings for all accepted labels. Removing repeated target forms left 434 sentences across 195 headwords, or 18% of that half. No example needed exact sentence masking. Training overlap remains unknown.

| Expected reading | Default with part of speech | Installed with sentence | Candidate with sentence |
|---|---:|---:|---:|
| First | 221 / 434 | 271 / 434 | 287 / 434 |
| First or second | — | 334 / 434 | 344 / 434 |
| First on source-marked reviewed items | 10 / 17 | 7 / 17 | 6 / 17 |

There were 47 gains and 31 losses. The paired 95% interval for the change in first-place accuracy was −1.15 to +8.72 percentage points. Only 17 eligible items carried the review flag. An AI spot check of 40 mappings on the separate development half found at least two clear mismatches, including confusion between going back and putting an object back. The selection bias, mapping errors and small reviewed subset limit this comparison. It provides no basis for an overall dictionary rating.

### Choosing a sense inventory

Would a different dictionary or a larger model choose meanings more reliably? We compared these alternatives on development sentences using the engine at [7654504](https://github.com/rohitdotonl/lexcore/tree/7654504). No change to the installed engine followed from these experiments.

| Configuration | WiC development, 638 pairs | English MCL-WiC development, 1,000 pairs | Median / p95 ms |
|---|---:|---:|---:|
| Enriched dictionary with Ettin | 454 | 758 | 138 / 340 |
| Enriched with larger model | 433 | 765 | 331 / 754 |
| Enriched with conditional second model | 456 | 773 | 171 / 969 |
| Compact dictionary with Ettin and enriched form matching | 516 | 756 | 83 / 227 |

The last row is an experiment. It uses the compact Open English Wordnet profile for candidates and lexical ordering, plus the enriched installation for form recognition and neural sense scoring. It skips enriched vectors and syntax. This changes several inputs at once. Correct answers mean the two top IDs agreed or differed as labelled. They do not certify either displayed definition.

Run from an enriched installation with the optional models. Supply a separate [compact build](builders/README.md#compact-build-and-updates) and the local archives described above.

```sh
PYTHONPATH=engine python3 -m builders.inventory_audit /path/to/compact wic /path/to/WiC_dataset.zip
PYTHONPATH=engine python3 -m builders.inventory_audit /path/to/compact mcl /path/to/MCL-WiC.zip
```

* On WiC the compact experiment corrected 126 answers and lost 64. Matches on same-meaning pairs rose from 192 to 245. Matching source examples were masked in 570 compact and 268 enriched pairs. The overlap with WordNet makes transfer uncertain.
* On MCL-WiC it corrected 147 and lost 149. Same-meaning matches rose from 342 to 369 while different-meaning matches fell from 416 to 387. Neither profile contained matching examples on this check.
* The paired 95% bootstrap intervals for the change were +5.56 to +13.88 percentage points on WiC and −4.02 to +3.71 on MCL-WiC. We resampled whole headwords 2,000 times with seed 74 across 599 and 493 distinct headwords respectively. This measures sampling variability on these sets. It cannot remove shared-source bias or repeated development use.

The middle rows are exploratory local measurements. We used a separate quantised conversion of [ModernBERT-Large-Instruct-WSD](https://huggingface.co/sign/ModernBERT-Large-Instruct-WSD/tree/e26867fb25a86e7491b9f08a0216e93dcff3dec0) with 28 layers, local and global rotary bases 10000 and 160000, and the same 256-token prompt budget. The conditional run averaged corresponding logits when Ettin's top two candidate logits differed by at most 1.5 and both models returned compatible valid choices. Keeping both added 456,078,681 bytes of model files. The experimental conversion is outside this repository. Results apply only to this local build. Timings rotated all four approaches across the first sentence of each of 80 WiC development pairs on a warm Linux ARM64 machine with concurrent evaluation, without reusing inference results. Shared load limits timing precision.

### Independent human judgments across time

The [DWUG EN 3.0.0 dataset](https://zenodo.org/records/14028531) by Dominik Schlechtweg, Haim Dubossarsky, Simon Hengchen, Barbara McGillivray and Nina Tahmasebi provides graded judgments for English word uses from different periods. See [DWUG](https://aclanthology.org/2021.emnlp-main.567/) and the [dataset licence](https://creativecommons.org/licenses/by-nd/4.0/). Download the original archive separately. We distribute no source sentences, annotations or modified data and use none for fitting.

```sh
PYTHONPATH=engine python3 -m builders.dwug_audit dwug_en.zip --without-senses
PYTHONPATH=engine python3 -m builders.dwug_audit dwug_en.zip
```

The [audit](builders/dwug_audit.py) verifies the digest and reads only the usage and judgment tables. It pools unordered pairs, discards self-pairs and zero votes, takes the median per voter, then requires two or more voters. Median ratings of 3 or more count as related, 2 or less as distinct. We exclude intermediate ratings. The lookup receives the lemma, grammatical category and sentence. We hide matching dictionary examples. If the top IDs match, the prediction is related. Balanced accuracy averages the two class rates with equal weight.

| Enriched profile | Related, same ID | Distinct, different ID | Balanced accuracy |
|---|---:|---:|---:|
| Current vectors and grammar without the sense model | 1,874 / 8,088 | 6,655 / 7,331 | 56.97% |
| With sense model at [5a0cb90](https://github.com/rohitdotonl/lexcore/tree/5a0cb90) | 3,218 / 8,088 | 6,690 / 7,331 | 65.52% |
| With sense model at [5d2226c](https://github.com/rohitdotonl/lexcore/tree/5d2226c) | 3,247 / 8,088 | 6,663 / 7,331 | 65.52% |

For the older result run the current audit with the older engine on the Python path and the same enriched data. The two model runs traded gains for losses. Among different IDs, treating equal parent or resolved definition text as identical would recover 383 related pairs and lose 282 distinct ones. Shared synonyms would recover 282 and lose 80. Neither shortcut is used in scoring. The 15,419 pairs share 7,170 contexts and only 46 headwords. Their errors are correlated. The task measures agreement with a grouping decision, including closely related senses and historical language. It cannot establish that either selected definition is correct. There may also be overlap with upstream model training.

### Transfer check on different words

The [transfer audit](builders/unseen_audit.py) reserves 537 English words in the WiC training archive for evaluation here. It excludes the enriched study list, the WiC and English MCL-WiC development and test headwords, and the DWUG EN targets. It uses a deterministic hash over each pair without its label to choose one pair per alphabetic ASCII headword. These cases have not been used to choose a ranking rule. The source split is public training material and overlap with external training or dictionary content is possible. Use the original archives under their respective terms.

```sh
PYTHONPATH=engine python3 -m builders.unseen_audit WiC_dataset.zip MCL-WiC.zip dwug_en.zip
```

On the first comparison, the enriched engine before and after example corrections matched 373 pairs (251/372 same and 122/165 different). Always answering “same” would get 372. The compact inventory experiment matched 427 (290 same and 137 different). It corrected 99 and lost 45 relative to the updated enriched reader. The paired bootstrap interval was +5.77 to +14.15 percentage points. Overlapping examples were masked on 441 compact and 262 enriched pairs. These words were held out from ranking-rule development. WiC draws on WordNet and the split has now been evaluated. Future use is a regression check.

On DWUG the compact experiment matched 5,037 related and 5,575 distinct pairs, or 69.16% balanced accuracy. It recognised more related pairs while losing 1,088 distinct matches against the enriched baseline above. The experiment remains outside normal lookup.

```sh
PYTHONPATH=engine python3 -m builders.inventory_audit /path/to/compact transfer WiC_dataset.zip --mcl MCL-WiC.zip --dwug dwug_en.zip
PYTHONPATH=engine python3 -m builders.inventory_audit /path/to/compact dwug dwug_en.zip
```

### Wikipedia contexts

We used [CoarseWSD-20 by Loureiro, Rezaee, Pilehvar and Camacho-Collados](https://github.com/danlou/bert-disambiguation) for a separate grouping check. Download the [pinned archive](https://codeload.github.com/danlou/bert-disambiguation/zip/d8728bc5f0bbd2a14cdeb19aa71844fb89a31cb6) locally. No sentences are bundled.

```sh
PYTHONPATH=engine python3 -m builders.coarse_audit /path/to/archive.zip --without-senses
PYTHONPATH=engine python3 -m builders.coarse_audit /path/to/archive.zip
```

From 10,196 test sentences, we sampled up to 20 per Wikipedia class in SHA-256 order, giving 978 contexts across 20 words. LexCore received the word and sentence without a grammatical hint. The audit compared every pair within each word and averaged rates across words with equal weight. Both runs returned all 978 readings.

| Profile | Same class, same ID | Different classes, different IDs | Mean |
|---|---:|---:|---:|
| Vectors | 32.5% | 89.8% | 61.1% |
| Vectors and sense model | 53.0% | 89.2% | 71.1% |

This measures grouping consistency. It cannot verify the exact chosen definition. Dictionary meanings can be narrower than Wikipedia topics, proper names may be absent, repeated mentions are ambiguous and pairs reuse sentences. This custom diagnostic is separate from the authors’ classification task. Pretraining may include Wikipedia text.

### Earlier baseline before the explanation review

The enriched installation with optional local vectors produced this baseline before the final definition comparison on 14 December 2026. The compact profile uses different data.

| Check | Result | Interpretation |
|---|---:|---|
| Context audit | 1,130 / 2,500 (45.2%) | The previous ranker got 967 (38.7%). The default reading got 644 (25.8%). The first 1,250 cases informed development. |
| Reserved words with several parts of speech, exact meaning | 1,746 / 3,397 (51.4%) | The previous ranker got 1,436 (42.3%). The change corrected 407 cases and lost 97. |
| Reserved words with several parts of speech, grammatical category | 2,994 / 3,397 (88.1%) | Previously 2,544 (74.9%). A correct part of speech can still have the wrong meaning. |
| Reserved words with a single part of speech, exact meaning | 1,176 / 1,987 (59.2%) | Previously 1,143 (57.5%). The change corrected 89 cases and lost 56. |
| Raw learner matches | 605 / 2,637 | First study meanings with a Simple English candidate |
| Explain simply | 267 / 2,637 (10.1%) | First study meanings with a displayable explanation, including 47 Simple English, 4 rules and 216 original paraphrases |
| Whole-gloss rewrites | 20,463 senses across 19,797 resolved keys | Lookup coverage across the enriched dictionary, including secondary meanings. This measures availability, not editorial accuracy. |

At that point the rule pass distinguished possibility from impossibility, preserved the full complement and screened some circular restatements. It matched 33,144 raw senses. Lookup filtering, duplicate removal, exact reading overrides and the wording checks reduced that to 20,463 displayed explanations. The old rule set covered 20,209 senses across 19,934 keys. More readings gained an explanation overall, while fewer distinct entries passed the stricter checks.

Reproduce the last row with `PYTHONPATH=engine python3 -m builders.frame_audit`. For a review queue, run `PYTHONPATH=engine python3 -m builders.explanations` or add `--all` to scan supplemented entries. The queue checks length, overlap, uncommon words and qualifications. It never approves a pair. Compare both meanings, grammar, scope and examples before accepting a fingerprint.

Run `PYTHONPATH=engine python3 -m builders.circular_audit --details` for a local review list. It flags definitions with one or two content words that share a long prefix with the headword. On the enriched study list, it flagged 130 first definitions. Of those, 129 have a plain alternative and one has an explanation with similar wording. The AI-written clues are tied to specific readings. They were compared with the source wording and nearby meanings using AI. Broad definitions can still lose nuance. For example, *collaboration* gives the clue “Working together on something.” Shared letters can be coincidental, and the test can miss related words with different spellings. No independent reviewer has assessed comprehension.

### How the sentence ranker works

### Example quality and current evaluation

A second review covered WordNet examples. Of 2,893 placements, 2,039 had competing senses. The model flagged 274 with the same threshold as the Simple English audit below. One *Manx* example changed spelling category in context and had no directly comparable ID. AI-assisted review of the flags and duplicates moved 109 examples, consolidated 37 duplicate placements and omitted 25 misleading ones across 146 headwords. Each change requires the original provider, exact sense ID and sentence digest. For example, a sentence locating a bank on a street corner now illustrates a branch office. The two reviews together cover 412 distinct headwords.

Run `PYTHONPATH=engine python3 -m builders.placement_audit --source wn --original` for the WordNet counts. The latest fixed checks reached 7,376 / 10,786 reserved answers, 1,572 / 2,500 study answers and 302 UK and 298 US answers out of 439 each. External test results were 966 / 1,400 on WiC and 750 / 1,000 on English MCL-WiC. These small differences on repeated tests do not establish general improvement. All 2,637 first study readings still supply a sentence question. *Carrier* now uses an imported prompt, *ultimate* gained an AI fallback question and *splinter* gained three AI practice examples.

The enriched dictionary now places the example about advancing to the next round under making progress. The example about a nuclear family appears under the family meaning. The imported text and source stay intact. Looking up *waist* alone opens on the human body and *evolution* opens on gradual change.

The [placement audit](builders/placement_audit.py) found 6,505 Simple English example placements on alphabetic headwords. For 5,302 with competing readings, it hid all Simple English examples plus matches to the target sentence. It flagged 659 when another reading led by at least 17 internal score units. This threshold prioritises review. It does not measure confidence. AI-assisted editorial review including related entries produced [344 placement corrections](engine/lexcore/reviewed_links.py) across 276 words, moving 304 and suppressing 40. We also removed 64 mismatched learner gloss links. Tests check every affected ID and source. The decisions have no independent editorial validation.

Two newly available source sentences replaced fallback prompts. One new study-only prompt brings the total to 467. Two meanings gained three AI examples each. Run the following checks with an enriched installation and the optional models.

```sh
PYTHONPATH=engine python3 -m builders.placement_audit --original
PYTHONPATH=engine python3 -m builders.placement_regression
PYTHONPATH=engine python3 -m builders.placement_regression --bucket 0
PYTHONPATH=engine python3 -m builders.placement_regression --bucket 1
```

The regression check keeps the prior example assignments as reference answers, including imperfect labels. Against [42bfb1d](https://github.com/rohitdotonl/lexcore/tree/42bfb1d), exact matches changed from 7,378 to 7,375 of 10,786 reserved examples and from 1,573 to 1,572 of 2,500 study examples. UK and US scores held at 302 and 298 of 439, with 294 correct in both spellings. WiC development changed from 454 to 453 of 638 and MCL-WiC held at 758 of 1,000. On the repeated external test splits, WiC moved from 967 to 966 of 1,400 (407 same, 559 different, one missing). MCL-WiC moved from 749 to 748 of 1,000 (332 same, 416 different). The separate 537-word check stayed at 373. The benefit is better example placement. These results show no gain in contextual accuracy.

Run `PYTHONPATH=engine python3 -m builders.example_audit` to inspect the local sources. Of 752,839 raw example rows, 3,240 were editorial metadata on 2,837 headwords, including 1,424 citation pointers and 31 standalone URLs. Another 3,674 rows were relation annotations. These counts include previously filtered labels. The reader keeps genuine uses of a URL in a sentence. Installation rebuilds the local grammar weights once to exclude metadata and relation labels from training.

With the optional models, both `builders.sense_audit --bucket 0` and `--bucket 1` together gave 7,354/10,786 exact matches, including 3,014/4,111 on single-category words. The earlier 10,813-case set included editorial text. On the cleaned set, keeping the old grammar weights gave 7,359 matches. The rebuilt weights recovered 1,567/2,500 study examples compared with 1,565 on the same cleaned sample using the old weights. These are mixed results. The reason for the change is to keep source annotations out of lessons, training and evaluation.

On external test pairs, WiC stayed at 956/1,400 and MCL-WiC moved from 741 to 740/1,000 (324 same and 416 different). On the 2,402 surface forms, 948 matched directly, 547 of 548 primary links had the correct base word, and all 131 additional verb candidates reached the correct base, with 70 exact sense matches. Earlier measurements below describe previous builds.

Enriched installation fits a small classifier from local dictionary examples once. It adds about 70 KB in `grammar.json`. It examines two words on either side of a single occurrence of the headword and estimates the part of speech from those neighbours. It only compares noun, verb, adjective and adverb readings. An exact selected definition stays first. A missing or invalid file falls back to the earlier ranking. No user searches, history or private examples enter training. The compact installation keeps its existing ranker.

If the headword is absent from a sentence of 3 to 100 words, LexCore looks for one recorded inflection. For example, *break* in “He broke the glass” can use the words around *broke*. Only a temporary copy for scoring changes. Two occurrences, competing forms or an exact selected definition bypass this step. A recorded form may be nonstandard.

After selecting a part of speech, the ranker uses local grammar to distinguish competing usage labels. For example, a direct object favours a transitive reading and an indefinite article favours a countable noun. It subtracts three points from a conflicting reading only if there is an explicitly labelled alternative. A meaning with both labels remains eligible without a penalty. Short fragments, repeated headwords and selected definitions bypass this step. These clues can mislead when an object is implied or appears elsewhere in the sentence.

Run `PYTHONPATH=engine python3 -m builders.inflection_audit` on enriched data to compare ranking with and without form matching on the first eligible example for each meaning of an ambiguous study word. It withholds the sentence from example scoring. With vectors, exact recovery rose from 673 to 854 of 2,401 (28.0% to 35.6%), with 394 gains and 213 losses. Correct parts of speech rose from 1,581 to 1,674. Without vectors, exact recovery rose from 577 to 669.

In development, using the form only for grammatical evidence recovered 728 meanings with vectors. Matching the form for semantic evidence too reached 836. Usage labels then added 18 correct answers overall. The broader approach traded some agreement on external WiC pairs for better exact recovery on dictionary examples. WiC went from 842 to 835 with form matching and to 833 with usage labels (306 same and 527 different). These checks informed development.

The optional semantic model compares each of up to three examples separately with the sentence. A close match can then contribute even when the other examples cover different situations. With grammar alone, the enriched context audit scored 989 / 2,500. The aggregate gains coexist with errors, especially for multiple meanings of the same part of speech.

Run `PYTHONPATH=engine python3 -m builders.grammar_audit` against an enriched installation to compare with the previous ranker on the same examples. Results depend on whether optional vectors are installed. The local run above used 1,593 headwords with multiple parts of speech and 1,423 additional headwords with multiple meanings in one part of speech. In the second group, choosing a grammatical category cannot improve the result. The small gain there is weaker evidence for generalisation. The training split excludes study headwords and reserves two of ten hash buckets. This comparison uses bucket zero, excludes duplicate sentences and sentences repeated verbatim in training, and withholds the tested example from sense scoring. It uses one example per eligible meaning. The labels come from the dictionary itself. These results do not establish accuracy on independently annotated prose.

Use `--bucket 1` for the other reserved headwords. On that second set with vectors, exact matches rose from 1,406 to 1,717 of 3,293 among words with several parts of speech. Grammatical category matches rose from 2,455 to 2,912. Among words with one part of speech, exact matches rose from 1,217 to 1,246 of 2,136, with 88 gains and 59 losses. Both buckets compare the combined grammar and sentence changes against disabling those features on the same installation.

With vectors and the optional sense model, exact matches for the inflection check rose from 865 to 1,118 of 2,401. This check uses the base word as the query with an inflected form in the sentence.

### Following a form back to its base word

A sense can include `baseWord` when its unqualified noun or verb form definition, the local form index and the grammatical category of a base entry agree. For example, *broke* can link to *break*. The link preserves the original gloss, pronunciation and sense ID. Clients can pass the original sentence to a new lookup of the base word. The link identifies the word, leaving the choice of meaning to that lookup.

Run `PYTHONPATH=engine python3 -m builders.inflection_audit --surface` with enriched data and vectors. It searches the form in each of the same 2,401 sentences and hides matching examples during scoring. Before the short-form updates, the first result directly recovered the source meaning in 635 cases. In 343 cases it was an inflection note. All 343 supplied the expected base word. These links do not count as exact meaning matches. The examples come from the same dictionary and the sample requires a recorded form.

When the first reading has a verified form link and the sentence contains a single matching form, `baseReading` can also identify a candidate definition within that same part of speech. It includes the word, part of speech, ID, source, definition and `preview` flag. Only show a preview for a sole candidate or a score gap of at least 12. This threshold came from development examples and is not a probability. Repeated forms, conflicting expressions and reference chains can suppress the preview.

| Surface forms in 2,401 examples | Direct match | Correct base links | Correct target readings | Correct previews |
|---|---:|---:|---:|---:|
| Vectors only | 636 | 343 / 343 | 150 / 305 | 13 / 16 |
| Vectors and sense model | 823 | 358 / 358 | 219 / 324 | 148 / 175 |

Run the surface audit above with `--without-senses` for the lighter configuration. These counts use the earlier definition model before the grammar upgrade. The 175 previews included 27 misses. These are possible meanings and the complete entry stays accessible. The audit hides the test sentence at both lookup steps. It measures dictionary example recovery and uses the same sample that informed the threshold.

### Pronouncing the entered form

When a query such as *went* opens *go*, `lookup` keeps the headword’s pronunciation in `regions`. A group may additionally include `formRegions` if a single entry links the typed form to that headword and part of speech. For example, *axes* from *axis* sounds different from *axes* from *axe*. The `pronounce` API uses the form tied to the resolved meaning. It preserves the typed spelling for local speech even when no reliable transcription or recording can be supplied.

Run `PYTHONPATH=engine python3 -m builders.form_audio_audit` to compare this path with the previous first-entry fallback. It checks single-word forms from the exception index and study inflections that resolve to a base entry. On 7,344 enriched lookups, the API returned the wrong spelling in 326 cases before and zero after. UK transcriptions for the entered spelling increased from 908 to 3,469, US transcriptions from 974 to 2,829. Recording links remained available on 313 forms. In 332 cases the engine could not identify a unique entry with the appropriate grammatical link. The compact profile preserved the requested spelling on all 1,449 tested queries and supplied no form transcriptions. These checks cover spelling and availability. They do not judge transcription quality, playback or whether the right lemma was selected.

### Comparing definitions within a part of speech

With grammar and vectors enabled, a final comparison scores the sentence against each definition alone. This gives the definition a separate vote even when a synonym or example dominates the earlier similarity score. It adds up to eight points within each grammatical category and preserves the order of categories. Repeated targets, selected glosses and short contexts with strong grammatical cues bypass the extra comparison.

Run `PYTHONPATH=engine python3 -m builders.grammar_audit --definitions-only` and repeat with `--bucket 1`. Both sides use the same grammar and examples. The baseline disables only the last comparison.

| Reserved bucket | Parts of speech | Before | After | Gains | Losses |
|---|---|---:|---:|---:|---:|
| 0 | One | 1,176 / 1,987 | 1,180 / 1,987 | 65 | 61 |
| 1 | One | 1,246 / 2,136 | 1,289 / 2,136 | 108 | 65 |
| 0 | Multiple | 1,746 / 3,397 | 1,768 / 3,397 | 74 | 52 |
| 1 | Multiple | 1,717 / 3,293 | 1,735 / 3,293 | 70 | 52 |

The two sets together gained 87 exact matches across 10,813 cases. Grammatical category scores stayed unchanged. The study context check reached 1,133 / 2,500 and the inflection check reached 863 / 2,401. WiC test agreement rose from 833 to 854 / 1,400 (296 same and 558 different). Different-meaning pairs account for the gain, with ten fewer same-meaning pairs correct. These are repeated regression measurements. The two reserved sets show uneven gains and have been inspected during development.

### How far down is the intended meaning?

Run `PYTHONPATH=engine python3 -m builders.rank_audit` and repeat with `--bucket 1`. The audit uses the same reserved examples as the grammar comparison. It searches only the first part of speech chosen by the engine. If that choice is wrong, every cutoff counts a miss. Results below use the enriched engine with vectors at `a24d89c`.

| Reserved bucket | Sentences | First | First two | First three | First five |
|---|---:|---:|---:|---:|---:|
| 0 | 5,384 | 2,948 | 3,935 | 4,331 | 4,646 |
| 1 | 5,429 | 3,024 | 4,083 | 4,491 | 4,794 |
| Combined | 10,813 | 5,972 | 8,018 | 8,822 | 9,440 |

The intended reading was second in 2,046 cases and third in 804. Among the 4,123 sentences with only one possible part of speech, 2,469 matched first and 3,877 appeared in the first three. Short lists can help readers choose among meanings. These numbers do not measure how often readers actually find the right meaning.

The gap between the first two context scores is a clue to ambiguity. With a tie or a lead below two points, the top reading matched in 1,669 of 4,379 cases (38.1%). With a lead of at least five points, it matched in 1,701 of 2,301 (73.9%). These diagnostic bands exclude single readings. Scores are uncalibrated and should never be displayed as probabilities.

### Reverse search evaluation

Run `PYTHONPATH=engine python3 -m builders.reverse_audit`. The [prompt and answer lists](builders/reverse_audit.py) are fixed. The report prints misses and counts an answer if it matches one of the listed words. Against `bb77d5d`, enriched search with vectors moved from 98 to 99 first answers out of 120. Top-five coverage held at 115. Each additional prompt retained its previous accepted rank.

| Fixed prompts | First before → after | Top five before → after |
|---|---:|---:|
| Development (60) | 51 → 51 | 58 → 58 |
| Additional (30) | 25 → 25 | 30 → 30 |
| Roles (30) | 22 → 23 | 27 → 27 |

For *a person who translates books*, the first answer changed from *writer* to *translator*. The remaining misses include cases where a narrower term wins and cases where the answer key omits plausible synonyms. These prompts have been used during development.

On Linux x86-64 with the enriched indexes, Python 3.12 and NumPy 2, the 120 distinct descriptions in audit order took 9.4 ms median and 33.1 ms p95 at limit five. Repeating the list for 500 calls after ten warmups gave 7.3 ms median and 26.3 ms p95, down from 68.8 and 143.9 ms at `bb77d5d`. Repeated descriptions benefit from the reader’s cache. With the updated ranking fixed, switching from the previous vector scan to the optimized one returned identical results for all 120 descriptions. The separate scan comparison reduced end-to-end p95 from 70.4 to 30.9 ms. Timings vary with hardware and load.

#### Earlier index comparison

The baseline for this earlier experiment was commit `f2f5bea`. The expanded index includes less common headwords. A whole-definition match can compete with common readings. Partial matches from this additional index require all the main query terms and no direct hit in the main index. For people and occupations, LexCore checks for literal matches as well as stemmed words so that “buildings” and “builds” carry different weight.

| Profile and prompts | First before → after | Top five before → after |
|---|---:|---:|
| Enriched with vectors, 60 development prompts | 43 → 51 | 53 → 58 |
| Enriched with vectors, 30 additional prompts | 17 → 25 | 22 → 30 |
| Enriched without vectors, 60 development prompts | 41 → 46 | 53 → 55 |
| Enriched without vectors, 30 additional prompts | 17 → 21 | 22 → 25 |
| Compact, 60 development prompts | 17 → 17 | 26 → 29 |
| Compact, 30 additional prompts | 8 → 8 | 13 → 13 |
| Enriched with vectors, 30 person descriptions | 20 → 22 | 23 → 27 |
| Compact, 30 person descriptions | 13 → 13 | 19 → 19 |

These are small, AI-authored diagnostics used during development. The person descriptions include both *jewellery* and *jewelry*. A valid synonym can be absent from the answer list. Of 252 previews returned for the first 60 prompts, 251 opened to the same part of speech with enriched data and vectors. That does not establish whether each opened to the intended sense.

On one local ARM64 run of all 120 descriptions in order with vectors and five results requested, median engine time rose from 1.0 to 1.8 ms and the 95th percentile rose from 8.1 to 9.7 ms. The slowest query took 108 ms. These measurements exclude startup and display time.

#### Extended definition coverage

The extra index uses about 44 MiB and covers 344,474 definitions for 306,499 headwords. Run `PYTHONPATH=engine python3 -m builders.extended_audit` to sample every 401st row with four to nine content words, excluding clues containing the answer as a content word. In literal mode, the target ranked first for 334 of 340 full definitions and 308 of 340 shortened clues. It appeared in the top five for 338 full definitions and 313 shortened clues. The shortened clues omit the first content word and function words. These clues derive from the indexed text, so the check measures retrieval coverage.

### British and American readings

For a contextual lookup in the enriched dictionary, LexCore can also score the same sentence with the other spelling. Both entries must link back to each other, select the same grammatical category and list exactly the same definitions in that category. The engine averages the scores for matching definitions. Each spelling keeps its own IDs, examples and audio. A repeated headword, a sentence using both spellings or a selected definition bypasses the comparison.

Run `PYTHONPATH=engine python3 -m builders.paired_audit` for a paired check. It selects one short example per eligible shared meaning when at least two meanings share the same part of speech. It swaps the target spelling, keeps the surrounding words fixed and removes both versions from example scoring. The source labels and surrounding sentences come from the dictionary. The two variants test spelling consistency and do not represent independently collected British and American prose.

| 421 paired examples | UK correct | US correct | Both correct | Same prediction |
|---|---:|---:|---:|---:|
| Separate scores with vectors | 225 | 222 | 199 | 350 |
| Combined scores with vectors | 226 | 226 | 223 | 411 |
| Separate scores with sense model | 293 | 291 | 271 | 374 |
| Combined scores with sense model | 288 | 287 | 284 | 413 |
| Separate scores without vectors | 201 | 184 | 160 | 326 |
| Combined scores without vectors | 196 | 195 | 192 | 407 |

With the sense model, averaging improved the number of pairs with both answers correct but lost five individual UK answers and four US answers compared with scoring each spelling separately. Agreement includes shared errors. Without vectors, UK accuracy fell on this sample. With vectors, the general context check moved from 1,133 to 1,135 / 2,500 and the inflection check from 863 to 865 / 2,401. Reserved exact matches fell by one to 5,971 / 10,813. WiC agreement stayed at 854 / 1,400 (295 same and 559 different). A local timing sample of 14 regional queries repeated six times after warmup showed median lookup time rising from 7.8 to 13.8 ms. Ordinary lookups without a sentence skip the extra work.

In an earlier check of 65 spelling pairs (130 lookups), first readings with at least one example rose from 77 to 113. Those with three examples rose from 22 to 43. Five first readings previously gave a spelling pointer and now open with a definition. The opposite region’s label appeared on 26 first readings before the change and none afterwards. Both transcriptions were present for 130 of 130 lookups. On the broader study list, 2,630 of 2,637 first readings had UK IPA, 2,622 had US IPA and 2,617 had both.

The noun *offence* or *offense* has different stress for wrongdoing and scoring in sport. The enriched engine uses the selected meaning for IPA and offline synthesis and withholds the unlabelled recording for the sports readings. The stress contrast was checked against [Cambridge’s pronunciation guide](https://dictionary.cambridge.org/pronunciation/english/offence). No Cambridge audio is included.

Run `PYTHONPATH=engine python3 -m builders.regional_audit` with enriched data. These checks cover a fixed set of spelling pairs. They cannot establish equal quality across the whole dictionary. The first part of speech matched for 64 of those 65 pairs. The expanded sample appears under [study coverage](#study-coverage). *Cheque* and *check* retain distinct defaults.

The enriched engine also checks possible spelling pairs such as *optimisation* and *optimization* against explicit source references. It requires the same part of speech, skips competing entries and avoids transferring a spelling example across several possible meanings. The spelling pattern alone is insufficient. A paired spelling does not imply that it is exclusive to one country.

Run `PYTHONPATH=engine python3 -m builders.spelling_audit` to compare exact lookups with these links switched off and on. On 3,545 additional pairs (7,090 lookups), 3,544 first readings changed from spelling pointers to definitions. No previously substantive first gloss changed. Counts with an example rose from 1,390 to 2,342, with three examples from 300 to 509, and with both transcriptions from 390 to 803. No lookup lost coverage on those three checks. This counts availability on linked pairs only. It cannot assess every regional spelling or validate individual pronunciations.

An inherited meaning exposes `sourceSpelling` and, when a spelling label has been suppressed, `sourceTags`. Examples retain their original text and credits. Examples with the requested spelling come first when available. Practice prompts mask the spelling actually used. The engine can preserve local readings alongside an inherited definition, such as the regional cinema meaning of *theatre*.

### Separated expressions

#### Idioms and paragraph context

The enriched matcher checks dictionary templates for possessives, plurals and inflected verbs. For example, *changed our minds* can open *change one's mind*, and *bit off more than he could chew* can open *bite off more than one can chew*. In three-word verbs it accepts a dictionary-confirmed adverb ending in *-ly* on either side of the particle, as in *ran completely out of*. An object still needs a compatible separation label or transitivity evidence. The model can mark the complete three-word verb in the original text.

Local clues can rule out a link. Compare *turned down the quiet street* with *turned down the offer*, or *broke the ice with a hammer* with *broke the ice with a joke*. These are limited checks for paths, physical tools and locations. Unusual wording and missing dictionary entries can still lead to errors.

For a single sentence with a confirmed idiom or particle verb, LexCore can skip an extra neural comparison of the isolated verb head. The word groups still receive dictionary and syntax scores. An explicit part of speech or span keeps the independent word comparison available. This shortcut also stays off for multi-sentence contexts and ordinary verb links such as *attached to*.

The following development checks compare [b77b951](https://github.com/rohitdotonl/lexcore/commit/b77b951) with the updated matcher. Run `PYTHONPATH=engine python3 -m unittest discover -s tests -p test_phrases.py` with enriched data. The 60 sentences check the primary expression headword or the absence of a link. They were used to develop the rules and do not measure definition accuracy on unseen prose.

| Check | Before | After |
|---|---:|---:|
| Phrasal verbs linked correctly | 17/20 | 20/20 |
| Idioms linked correctly | 13/20 | 20/20 |
| Literal sentences with a false link | 12/20 | 0/20 |
| Total correct | 38/60 | 60/60 |

The same 60 lookups with the offline 150M model enabled took a warm median of 128 ms before and 68 ms after in one Linux x86-64 run. Hardware and load affect timings.

For paragraph checks, place each of *Please book a room near the station.*, *They deposited cash at the bank.* and *Our chef will lead the tour.* before, between or after blocks of 15 repetitions of *The rain stopped just before we reached the old town square.* Select *book*, *bank* or *lead* without a span. The syntax classifier and Ettin both ran in 9/9 cases, up from 0/9. The same intended readings led in both runs. Warm median latency was 75 ms with the updated engine. These examples check model activation and window selection.

#### Finding separated phrases in outside prose

Use the three English Universal Dependencies test files linked above. Run `PYTHONPATH=engine python3 -m builders.particle_audit EWT.conllu GUM.conllu PUD.conllu` with the enriched dictionary and vectors. Add `--senses` to include sentence scoring. The audit verifies the input digests and reports counts only. To reproduce the earlier results, point `PYTHONPATH` at the engine directory from [3427e50](https://github.com/rohitdotonl/lexcore/tree/3427e50) while running the current audit.

The check selects an alphabetic verb occurring once with exactly one annotated `compound:prt` dependent. It counts an exact match only when the primary expression equals the verb lemma followed by that particle. The rule is strict. For example, a longer expression starting with both words counts as a miss. Among controls without an attached particle, a particle-like word appears two to five tokens after the verb. A flag means LexCore found a separated candidate. It need not be the link shown to the reader or a genuine error.

The matcher now recognizes a capitalized name recorded in the dictionary before a result particle at a phrase boundary, as in *sets Harvey up as the next leader*. A transitive expression ending in *along* can also take a determiner and up to three nouns before the particle, as in *pass this web site address along to a friend*.

| External annotations, without sentence scoring | 3427e50 | Before | Current |
|---|---:|---:|---:|
| Adjacent or otherwise not separated | 181 / 209 | 181 / 209 | 181 / 209 |
| Separated, EWT | 10 / 20 | 12 / 20 | 14 / 20 |
| Separated, GUM | 5 / 19 | 10 / 19 | 10 / 19 |
| Separated, PUD | 1 / 6 | 2 / 6 | 4 / 6 |
| All exact links | 197 / 254 | 205 / 254 | 209 / 254 |
| Flagged controls | 8 / 981 | 10 / 981 | 10 / 981 |

Compared with 7e7f484, separated recall rose from 24/45 (53.3%) to 28/45 (62.2%). All 981 controls returned the same separated candidates as before. With `--senses`, separated recall was the same and total exact links rose from 206/254 to 210/254.

The two extra flags relative to 3427e50 involved *keep out* and *keep away*. Both received plausible links in an AI review, but remain flagged here. Fifteen misses in each run had a longer expression starting with the annotated pair. This measures expression recognition only. It does not evaluate the linked definition. The test files have been inspected in other experiments. The small separated subset and differences in annotation make this a regression check.

#### Older readings and expression previews

Previously a dated, archaic or obsolete first meaning could prevent the expression preview from appearing. With the optional sentence model, LexCore now compares that reading with the eligible alternatives for an adjacent two-word verb. The original stays first unless another reading leads by at least 12 points, the same margin used for base-reading previews. LexCore skips this extra check for explicit older language cues such as *thou*. Historical readings remain accessible.

Run `PYTHONPATH=engine python3 -m builders.older_phrase_audit` with enriched data and `--senses`. For each example whose expected phrase is the first expression candidate, remove the matching sentence before ranking. Keep only cases where the lexical leader carries an older label. Compare the first definition ID inside the phrase with the extra check disabled and enabled.

| Verb buckets | First candidates | Older leaders | Correct before | Correct after | Gains | Losses | Changed between wrong answers |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0–4 | 3,285 | 99 | 49 | 64 | 16 | 1 | 1 |
| 5–9 | 3,657 | 106 | 42 | 50 | 9 | 1 | 6 |

These are diagnostic results. Both halves were inspected while comparing margins. Examples can repeat a headword, and the counts concern ranking inside the entry, not whether the preview was displayed. They do not establish how often this helps on unfamiliar prose.

#### Returning to a phrase example

With the sentence model installed, a unique match to a complete example in the selected verb group can restore its original meaning. LexCore allows whitespace differences and omitted final sentence punctuation. It skips partial matches, duplicated examples and inflection pointers. For example, try *fit in* with “The doctor can fit you in at four”.

Run `PYTHONPATH=engine python3 -m builders.phrase_identity_audit` on the enriched sense profile. This deliberately keeps examples visible and requests the phrase directly. In 500 examples, 433 source readings came first without this check and 497 with it, with 64 gains and no losses. The three remaining misses may involve a different leading group or an unsupported expression span. This checks navigation consistency only. The separate linked-meaning evaluation below masks the examples before ranking.

#### Choosing a linked verb meaning

With the enriched dictionary and `--senses`, run `PYTHONPATH=engine python3 -m builders.phrase_sense_audit --half 1`. Compare the same reader with scoring for the entire expression disabled and enabled. Each lookup selects the verb as it appeared in a sentence. The result must link to the expected dictionary reading. Missing links count as misses.

| Phrases | Examples | Expected phrase found in both runs | Correct before | Correct after | Gains | Losses |
|---|---:|---:|---:|---:|---:|---:|
| Adjacent | 440 | 410 | 224 | 319 | 111 | 16 |
| Pronoun between words | 60 | 44 | 20 | 27 | 8 | 1 |
| **Total** | **500** | **454** | **244** | **346** | **119** | **17** |

The table compares phrase scoring off and on with the same updated expression matcher. That difference was +20.4 percentage points with a paired 95% interval of +16.23 to +25.26 points, resampling 276 distinct base verbs 2,000 times. All 454 links to the expected expression reopened the previewed reading by definition, including incorrect choices. On a local M2 with competing processes, the additional scoring step took a median 65 ms and p95 161 ms across 494 calls including quick exits.

For a comparison across revisions, the previous [3427e50](https://github.com/rohitdotonl/lexcore/tree/3427e50) scored 330 with phrase scoring on. The updated rules raised this to 346 on the same examples. All 16 additional correct readings came from the separated subset, up from 11 to 27. This sample has now been examined more than once.

The audit picks one dictionary example per expression with seed 49134. It masks matching sentences in both lookups. Headword buckets 0–4 were used for development and 5–9 for the comparison. This measures recovery of existing dictionary links. Source sentences can overlap training, similar definitions can both fit, and the sample favours expressions with several documented meanings. Evidence for separated forms is limited.

Run `PYTHONPATH=engine python3 -m builders.pronoun_audit` with enriched data for a separate check of transitive entries without explicit separation labels. In 234 source examples across 181 expressions, direct matches to the underlying verb phrase rose from 0 to 226. The eight other queries resolved to more specific entries including *hear me out*. Links from the verb rose from 0 to 221 and from the particle from 2 to 220. No matching phrase crossed a sentence break in 234 artificial controls. The audit selects examples that fit the rule and measures phrase recognition only. It cannot estimate precision on unrestricted prose or distinguish meanings of the same phrase.

Run `PYTHONPATH=engine python3 -m builders.phrase_audit` on enriched data. With local vectors, the new matcher linked the expected expression in 35 of 36 dictionary examples with intervening words, up from zero. The same 36 examples scored 29 exact readings in the earlier vector run, 33 with the previous sentence model rules and 25 when other transitive meanings could compete. All references in this particular sample carry an explicit separable label. Against 3427e50 there was one gain and nine losses. An AI review found eight of those losses compatible in meaning, for instance *pick up* in the sense of collecting a passenger. One was an actual error, reading *fit you in* as physical space when scheduling an appointment. These judgments do not change the exact totals. Each tested sentence was removed from example scoring. This is a small development sample drawn from the same dictionary and excludes cases the extraction rules cannot recognise.

A separate mechanical check inserted a pronoun into each of 106 indexed expressions labelled separable and selected each end in turn. All 212 checks returned the expected phrase and a compatible reading. This tests lookup mechanics only. Some generated combinations would be unnatural in conversation.

### Current and older language

After a successful sense comparison, LexCore can reconsider an archaic or obsolete first choice when the next definition has no low-priority label, is not an inflection and trails by less than 15 points. The optional [style classifier](builders/register.py) learns from 39,315 dictionary examples in the tested installation. A score below −2 favours contemporary usage. Only then do older readings lose 15 ranking points. Explicit markers such as *thou*, *hath* or a long *ſ* bypass the adjustment. Source meanings, IDs, bookmarks and word-only ordering stay intact.

| Regression check | [Previous](https://github.com/rohitdotonl/lexcore/tree/1e90233) | With style evidence |
|---|---:|---:|
| Reserved meanings | 7,394 / 10,786 | 7,408 / 10,786 |
| Study meanings | 1,581 / 2,500 | 1,586 / 2,500 |
| UK spelling | 308 / 439 | 309 / 439 |
| US spelling | 304 / 439 | 305 / 439 |
| Both spellings | 300 / 439 | 301 / 439 |
| Noun pilot | 43 / 55 | 44 / 55 |
| WiC test | 964 / 1,400 | 964 / 1,400 |
| WiC excluding pairs with exact style training overlaps | 928 / 1,348 | 928 / 1,348 |
| English MCL-WiC test | 752 / 1,000 | 752 / 1,000 |
| DWUG English balanced accuracy | 65.49% | 65.50% |

Of 52 changed reserved choices, 24 gained the reference and 10 lost it. Both missed in 18 cases. Nouns accounted for 11 gains and three losses. We inspected these tasks during development. The evidence supports a small improvement on dictionary examples. Independent pair results are essentially flat. Matching normalized text found 53 WiC sentences in 52 pairs also present in the dictionary training examples. Excluding them controls only for this specific overlap.

The deployed engine now selects twelve o’clock in *The school closes at noon.* It can still choose an obsolete reading in *I will meet you at noon.* A historical use of *deaf* describing a muted sound lost its intended meaning. On all DWUG English usage rows, the style check alone favoured contemporary language in 1,205 of 4,507 contexts dated 1810–1860 and 3,069 of 4,600 dated 1960–2009. Publication year is a proxy. Old writing can use a current sense and recent writing can quote an old one.

With the enriched installation and updated sense model, run the following alongside the existing placement and external checks. The period check uses the source context text and includes rows outside the human-rated pairs. No test data is needed to build the model.

```sh
PYTHONPATH=engine python3 -m builders.register_audit --bucket 0
PYTHONPATH=engine python3 -m builders.register_audit --bucket 1
PYTHONPATH=engine python3 -m builders.register_audit --periods dwug_en.zip
PYTHONPATH=engine python3 -m builders.register_audit --wic WiC_dataset.zip
```

### Blind noun reading pilot

Can the dictionary pick an acceptable definition in a sentence from outside its examples? The [pilot labels](builders/noun_pilot) use LexCore meaning IDs. One AI reviewer saw the target, sentence and shuffled definitions before seeing the predictions. The reviewer could select several answers, mark the noun meaning missing or mark the context unclear. These are development judgments. The original treebanks supply the text and grammatical categories only. Independent human review is still needed.

| Source | Scored / sampled | Default noun | Noun in context | Within first two nouns |
|---|---:|---:|---:|---:|
| EWT | 18 / 20 | 15 | 13 | 17 |
| GUM | 18 / 20 | 14 | 14 | 17 |
| PUD | 19 / 20 | 12 | 16 | 18 |
| Total | 55 / 60 | 41 | 43 | 52 |

At [fe35bc1](https://github.com/rohitdotonl/lexcore/tree/fe35bc1), adding context corrected seven first choices and lost five. Automatic category selection also scored 43/55. Exactly one answer was accepted on 40 items, of which the engine recovered 31. Fifteen allowed multiple answers. Four lacked a fitting noun option and one lacked sufficient context. A missing option can reflect a category mismatch, as with an attributive adjective. First-two coverage assumes the reader examines both definitions.

Use the three pinned English test files linked under grammatical categories above. Each file contributes a deterministic sample with one sentence per selected headword, 6–28 whitespace-separated words, a noun in base form and 2–6 readings without inflection entries. The sampler rejects normalized exact matches with examples under that noun. It does not detect paraphrases or pretraining overlap. The sample favours smaller entries and does not measure UK/US parity.

```sh
for split in EWT GUM PUD; do
  PYTHONPATH=engine python3 -m builders.noun_audit "$split.conllu" --answers "builders/noun_pilot/$split.json"
done
```

For a new local review, omit `--answers` and choose a new `--seed`. Read the packet before running predictions. Repeat the same command with `--choices` and a quoted space-separated list, one answer per item, using letters such as `A` or `BD`, `missing` or `unclear`. Save the resulting JSON and pass it to `--answers`. Use the same dictionary build for packet generation and recording. A different seed can draw overlapping words. Keep source sentences and packets local. The published files contain only sentence fingerprints, status and accepted IDs.

### Alternatives for older usage

On the noun pilot, *noon* and *discrimination* triggered obsolete definitions in contemporary contexts. A trial penalising obsolete readings changed 97 first choices across the fixed reserved examples. It corrected 34, lost 34 and missed the reference both ways in 29. We retained the original order.

Instead, when the first sense is obsolete, archaic or dated, the engine can offer the second meaning if it clears the usual filters and fits in 100 characters. Rare, historical or offensive alternatives remain excluded. Run both `builders.error_audit` buckets below with `--older` to count these offers. Of 184 offers, 81 retained the reference in first place and 49 surfaced it second. In 54 cases neither matched. This measures available API choices. A client may hide a preview, for example on a linked form. First-choice accuracy is unchanged.

### Close verb meanings

With the sense model and upgraded grammar file, the engine can reconsider the first two verb readings after sentence scoring. Both must have a single, opposing transitivity label and be less than 12 points apart. If the absolute object classifier score reaches 2 and favours the runner-up, readings with the conflicting label lose 12 points. The classifier uses surrounding words, grammatical hints and word endings. It adds 110,545 bytes to the local grammar file. Older verified files still work without this step.

| Fixed comparison | [Before](https://github.com/rohitdotonl/lexcore/tree/7c668f1) | With object evidence |
|---|---:|---:|
| Reserved example IDs | 7,376 / 10,786 | 7,394 / 10,786 |
| Study example IDs | 1,572 / 2,500 | 1,581 / 2,500 |
| UK spelling | 302 / 439 | 308 / 439 |
| US spelling | 298 / 439 | 304 / 439 |
| Both spellings correct | 294 / 439 | 300 / 439 |
| WiC test pairs | 966 / 1,400 | 964 / 1,400 |
| English MCL-WiC test pairs | 750 / 1,000 | 752 / 1,000 |
| DWUG English balanced accuracy | 65.47% | 65.49% |

Use both `builders.error_audit` buckets below and `PYTHONPATH=engine python3 -m builders.placement_regression` for the fixed dictionary checks. The external pair commands appear above. We examined the reserved examples during development and compared several score margins. These are regression results. External results are mixed. The evidence supports a narrow improvement on the dictionary tasks. A duration such as *eight hours* can look like a direct object, and quoted speech can hide one.

Run `PYTHONPATH=engine python3 -m builders.object_audit EWT.conllu GUM.conllu PUD.conllu` with the three pinned test files from the part-of-speech evaluation. Training and evaluation use ASCII alphabetic verbs and treebank token boundaries. Direct or indirect objects, passive subjects and passive auxiliaries count as positive. We omit verbs with only clausal evidence among these alternatives. The classifier matched 5,899 of 6,586 grammatical labels. At the deployed threshold it matched 1,601/1,671 EWT, 1,736/1,820 GUM and 1,206/1,258 PUD labels. This assesses a grammatical clue. Dictionary senses can admit multiple constructions.

### Where the reference meaning appears

With the enriched installation and optional models at [e91d447](https://github.com/rohitdotonl/lexcore/tree/e91d447), the first answer matched 7,376 of 10,786 fixed reserved examples. Run each bucket separately with the same installation.

```sh
PYTHONPATH=engine python3 -m builders.error_audit --bucket 0
PYTHONPATH=engine python3 -m builders.error_audit --bucket 1
```

| Location of the reference reading | Bucket 0 | Bucket 1 |
|---|---:|---:|
| First | 3,649 | 3,727 |
| Second with an alternative preview | 248 | 217 |
| Second or third without a matching preview | 774 | 807 |
| Fourth through eighth | 181 | 186 |
| Ninth or later | 150 | 106 |
| Different part of speech selected | 369 | 369 |
| Right category, reading absent from leading group | 0 | 3 |

Positions refer to the final ordering within the leading part of speech. Of 3,410 misses, 2,046 (60%) placed the reference second or third. The audit freezes pre-review example links and masks the test sentence during ranking. Some links are imperfect and several readings can fit a sentence. These counts describe the output and cannot isolate the cause of a mistake or establish independent accuracy.

### Comparing revisions on fixed inputs

Rebuilding the reserved set after changes to spelling or redirects can change which examples qualify. To compare revisions, freeze the word, sentence, reference ID, part of speech and initial prediction once. Replay that same file with the second engine. Keep it outside Git because it contains dictionary examples. From the repository root, with each engine's matching enriched data and sentence models installed, run the following commands. Set the four path variables to absolute paths. Use this checkout for the audit code in both runs.

```sh
work=$(mktemp -d)
DICTIONARY_DATA="$FIRST_DATA" PYTHONPATH="$FIRST_ENGINE:." python3 -m builders.replay_audit freeze "$work/cases.jsonl"
DICTIONARY_DATA="$SECOND_DATA" PYTHONPATH="$SECOND_ENGINE:." python3 -m builders.replay_audit compare "$work/cases.jsonl"
```

Each engine path points to the directory containing the lexcore package. The audit aborts on missing syntax weights or incomplete snapshots. Check that both engines use compatible sense IDs. Missing answers count as misses.

For this comparison, 80110a9 supplied the reference set and ran first, followed by 7c668f1. The table presents the older revision first, so gains here are losses in the reverse replay. Both used the same installed dictionary, vectors and sentence model. The syntax file SHA-256 prefixes were 4710c7ee for the older engine and a9f640ed for the newer one. Only the newer engine uses register weights.

| Reserved examples | Cases | 7c668f1 | 80110a9 | Fixed | Lost |
|---|---:|---:|---:|---:|---:|
| All | 10,831 | 7,371 | 7,442 | 84 | 13 |
| Bucket 0 | 5,390 | 3,648 | 3,683 | 42 | 7 |
| Bucket 1 | 5,441 | 3,723 | 3,759 | 42 | 6 |
| Single part of speech | 4,129 | 3,017 | 3,036 | 25 | 6 |
| Multiple parts of speech | 6,702 | 4,354 | 4,406 | 59 | 7 |

Exact first-choice agreement rose from 68.05% to 68.71%. Both buckets improved. The single-category subset gained 19 answers, leaving 1,093 misses where selecting the part of speech alone cannot help. These are repeatedly inspected internal examples with the test sentence masked. They measure agreement with source links and do not establish independent accuracy or an overall quality rating.

### Where sentence pairs disagree

With the enriched sentence model, run the existing WiC and English MCL-WiC commands with `--split test --breakdown`. Both sentences are masked in the examples. A close disagreement means the first reading for either sentence appears among the other sentence’s top three.

| Outcome | WiC | English MCL-WiC |
|---|---:|---:|
| Correctly matched | 407 | 336 |
| Correctly distinguished | 558 | 416 |
| Same meaning split across two IDs | 292 | 164 |
| Different meanings assigned one ID | 142 | 84 |
| Missing | 1 | 0 |
| Close among incorrect splits | 217 | 131 |
| Close among correct distinctions | 294 | 208 |

Treating every close disagreement as a match would recover 348 pairs and break 502. These are repeatedly inspected regression sets. They do not tell us which individual reading is right. Two definitions can overlap, or the engine can make a poor choice in one sentence.

### Priorities for the next evaluation cycle

First check whether the requested word, inflection or expression resolves, then whether a suitable definition exists, then whether it ranks first. Track plain lookups separately from sentence lookups. An absent sense needs dictionary work. A buried sense needs ranking work. A pair match alone cannot establish either. Keep the current fast model as the baseline. A replacement should improve direct reading selection on unseen headwords with acceptable latency and memory on the target device.

Review the two sentences independently with definitions in random order and predictions hidden. Allow multiple defensible answers, insufficient context and missing meanings. Count ranking errors separately from overlapping definitions. Include correctly distinguished pairs as controls. Keep AI pilots separate from independent evaluation and retain exact-ID scores. Test broad changes on development words first. Require gains on fresh headwords and check lost distinctions, British and American results and response time before adopting a new ranking strategy. Report narrow fixes separately.

1. Collect independent, rights-cleared test sentences, split by headword before tuning and report British and American results separately.
2. Measure wrong-sense explanations and lost qualifications on a blind sample alongside coverage. Review later meanings and common words beyond the study list.
3. Compare sense alignment, phrase recognition, ranking and confidence against the frozen baseline. Report top-five reverse search recall, exact sense accuracy, runtime and size separately.
4. Extend audits to register, collocations, synonym distinctions and example relevance. Keep everyday lookups offline and the installed data under 2 GB.

Every Monday at 04:27 UTC, the [upstream workflow](https://github.com/rohitdotonl/lexcore/actions/workflows/upstream.yml) checks all 14 source downloads, reports changed and unavailable files separately and builds the full profile only if every checksum matches. It then runs the tests and full benchmark. You can also start it from Actions or run `python3 -m builders.monitor` locally to check downloads alone. The weekly checks run on GitHub and never update local installations or accept new checksums automatically.

## Privacy

The optional grammar upgrade downloads a pinned English Web Treebank training file from GitHub during installation and learns the weights locally. It never trains on your searches or sends your sentences to GitHub.

LexCore opens its dictionary indexes read-only. It keeps no lookup history, bookmarks or analytics. A normal lookup, including a context sentence, runs on the machine. The worker communicates over standard input and output. A calling app can store results independently. For example, [Lemma maintains its own local library](https://github.com/rohitdotonl/lemma#privacy).

- Installation and updates contact GitHub. The full build also contacts Kaikki, en-word.net, Tatoeba, EnglishCue and GitHub’s raw file service. The base compact build needs en-word.net for its data. Optional models come from Hugging Face. The sense option also uses uv to fetch Python wheels from the configured package index (normally PyPI). Searches and context sentences remain on this device. Offline builds use your local files.
- Pronunciation lookups return available phonetic text and recording metadata. They do not download audio. The `--speak` option uses local speech synthesis.
- An application that explicitly calls the recording player can fetch an audio file from upload.wikimedia.org. The file name can identify the word. The cache is limited to 32 MiB in `$XDG_CACHE_HOME/dictionary/audio` or `~/.cache/dictionary/audio`.
- Commands typed into a terminal may be saved by your shell. To keep a sentence out of command arguments, pass it through the Python API or a worker’s standard input.

## Troubleshooting and tests

If the command is missing, check that you’re using the same Python installation that ran the installer. After a Python upgrade, run the install command again to refresh the user package. If the data path is wrong, check `DICTIONARY_DATA` and `XDG_DATA_HOME`. The installer targets the standard XDG location. A custom `DICTIONARY_DATA` value overrides that location at lookup time.

From a checkout with data installed, run `PYTHONPATH=engine python3 -m unittest discover -s tests` and `PYTHONPATH=engine python3 builders/smoke.py`. The latter samples 4,000 entries. See [maintenance notes](AGENTS.md) for more detail.

## Credits and reuse

Original software is dedicated under [CC0](LICENSE). Both profiles include data from the Open English Wordnet Community under CC BY 4.0 derived from Princeton WordNet. Keep the [data credits](PUBLIC-DATA.txt) and [upstream notices](LICENSING.md) with redistributed indexes. See the [complete source list](SOURCES.txt) before reusing enriched data. The combined database is built locally and has separate terms for its components.
