# Integrating LexCore

[Overview and installation](../README.md) · [Python interface](../engine/lexcore/__init__.py) · [CLI and worker](../engine/lexcore/__main__.py) · [JavaScript](../clients/lexcore.mjs)

## Choose a boundary

Use a Python reader inside a local application, one per thread. A desktop host in another language can keep a child process running with `lexcore serve`. Write one JSON object per line, flush, then read one reply per request in order. Closing standard input ends the worker. The worker has no HTTP server. It handles one request at a time, in order. Add a string or integer `requestId` to have it echoed in the reply, including error replies, so shared callers can match answers and drop outdated ones. A line that is not valid JSON has no ID to echo. The separate `id` field in a lookup identifies the word.

The version 1 worker accepts `lookup`, `suggest`, `analyze`, `synonyms`, `pronounce`, `reverse`, `study`, `status` and `suspend`. A failed request, including invalid UTF-8, returns an `error` and leaves the worker running. Omitted actions default to lookup. Use Python keyword names in JSON. Check `version` and `error` before consuming results. Invalid input can also produce `invalid`. A missing word can have useful suggestions.

```sh
lexcore suggest affe
lexcore analyze running
lexcore lookup bank --context 'We sat on the river bank.' --span 20:24 --limit 1 --fields definition,examples
lexcore synonyms affect --pos verb --limit 1
lexcore pronounce dictionary --region UK
lexcore reverse 'study of birds'
lexcore study collaboration
lexcore status
```

### Check what is working

Optional features fall back quietly so that a lookup still returns an answer. `reader.status()`, `lexcore status` and `{"action":"status"}` report the data profile and the state of each feature without starting inference.

| State | Meaning |
| --- | --- |
| `active` | In use. For `senses` and `fallback`, the worker process is running. |
| `ready` | Model files are present. They are verified and loaded on first use. |
| `missing`, `missing runtime` | Not installed, or the inference packages are absent. |
| `stale` | Present but rejected, usually because it belongs to different dictionary data. Run the installer again. |
| `retrying` | A worker crashed or timed out. Lookups use the remaining evidence until it restarts. |
| `failed` | Verification failed or the worker failed four times in a row. Reopen the reader after fixing the cause. |
| `off` | Disabled when the reader was opened. |

A worker that exits while idle restarts on the next uncached comparison. After a failed request the reader waits 30 seconds, then 2 and 10 minutes, before trying again. A success resets the count. Cached scores survive a restart.

## Render a lookup

| Field | Client decision |
| --- | --- |
| `query`, `key`, `word`, `match`, `confidence` | Retain the typed spelling separately from the resolved key. Confidence describes entry resolution. A high value does not establish the chosen meaning. |
| `expression` | Show a linked phrase alongside the single word. A phrase can carry its own ID, definition and usage labels. |
| `groups` | Check for an empty list. Display each grammatical group using its `pos` and optional `spelling`. Offset and limit apply independently to each group after ranking. |
| `senses` | Keep the reading ID alongside its source. Prefer `displayDefinition` when present and retain the underlying `definition`. A supporting `glossReading` can explain a term in place. |
| `parentDefinition`, `sections`, `clusterId` | Distinguish a broader source definition, a range of readings on the current page and a grouping of related meanings. Never use the cluster as the bookmark ID. |
| `alternativeId`, `formAlternativeId` | Resolve against returned sense IDs before showing a link. An inflected form may point into a different grammatical group. |
| `examples`, `exampleSources`, `explanation` | Preserve wording and attribution. Check the source per sentence and separately on the explanation. Label prewritten AI material. |
| `regions`, `usageLabels` | Use the selected sense’s regional pronunciations and usage restrictions. Check for a recording separately from IPA. |

A field projection keeps sense IDs and may omit the very fields a detail view needs. Request the full reading before opening a detailed card. Use `example_limit=0` to suppress examples. For reverse search check `available` and then `results`. A definition hit may be partial. Use its wording and part of speech to guide the next lookup.

## Preview, refine and save

```python
from lexcore import LexCore

with LexCore() as reader:
    sentence = "We sat on the river bank."
    options = dict(context=sentence, span=[20, 24])
    result = reader.lookup("bank", preview=True, **options)
    if result["refinementPending"]:
        result = reader.lookup("bank", **options)
    groups = result.get("groups", [])
    if groups and groups[0]["senses"]:
        group = groups[0]
        sense = group["senses"][0]
        spelling = group.get("spelling") or result["word"]
        card = reader.study(spelling, sense_id=sense["id"])["card"]
        if card:
            print(card["sense"]["definition"])
```

Preview defers uncached fallback inference. It can still run the primary model. No background task starts automatically. If the user moves on, discard the pending request. Otherwise repeat the full lookup on the same reader and check that the view still belongs to that request.

For a Python client that always completes the request, use `reader.lookup_progressively("bank", context=sentence, span=[20, 24], on_preview=print)`. It returns the ordinary final entry in one pass. The synchronous callback receives at most one provisional definition before an uncached fallback comparison for the selected entry. It can be skipped entirely, including on cache hits. The gloss uses evidence available at that point and can differ from both the full preview and the final entry. Keep the callback brief, avoid calling the reader from it and save only the final result.

A study card can contain `prompt` and `prompts` for sentence practice, `recall` for a definition clue, `grammar`, `patterns`, `alternatives` and `usageContrasts`. Check for missing values. A pattern observed in one example need not be a general rule. A bookmarked sense may disappear on a data update. If `card` is null, let the reader choose a replacement. The client owns history, storage and scheduling.

Python also exposes `study_words()`, `example_forms(result)`, `forms(query)` and `language_links(query, pos=None)`. Use an unprojected successful lookup for example forms.

### Idle inference

Each model keeps up to 256 recent prompt digests and score vectors in the reader. The score cache omits raw sentences. A different context, marked occurrence or candidate order can cause a miss.

Call `reader.suspend_inference(fallback_only=True)` between requests on the reader's own thread to release the larger model. Call `reader.suspend_inference()` to release both worker processes. Either call is safe when the relevant model is absent or already suspended. The reader retains its indexes and score caches. An uncached comparison starts the required worker on demand, which can take seconds. A complete contextual lookup can involve several comparisons.

A client in another language can send `{"action":"suspend"}` or `{"action":"suspend","fallback_only":true}` to the worker for the same effect. The reply contains only `version`, plus any `requestId`.

The application chooses when to suspend. Closing the reader clears both score caches. Close and reopen after changing dictionary or model files.

## Supply the exact occurrence

Pass a sentence of at most 4,096 Unicode code points. Use a zero-based, end-exclusive span within the supplied string. For the sentence above, characters 20 through 23 spell *bank*. If your host trims or normalises text, recompute the offsets.

The following ES module example runs from the repository root. The input offsets are UTF-16 units. The helper converts them into code points and returns a bounded context when possible.

```js
import {selectionRequest} from "./clients/lexcore.mjs"

const text = "We sat on the river bank."
const start = text.lastIndexOf("bank")
console.log(selectionRequest(text, start, start + 4))
```

For an application, supply an async function that sends one request and resolves to its versioned reply to `lexCore(request)`. Call `lookupSelection(document)` on an explicit action before focus changes. The helper can return null for unsupported or private selections. It excludes form controls and editable regions. Mark sensitive containers with `data-lexcore-private`. No automatic filter identifies all private prose.

The client’s `lookupProgressively` async iterator requests a final answer only when pending and iteration continues. Its `study` method returns the card directly. See the [worker integration tests](../tests/client.test.mjs) for a complete transport example. The separate [Chromium popup](../clients/chromium/README.md) keeps a native host open between lookups and has its own smaller response format.
