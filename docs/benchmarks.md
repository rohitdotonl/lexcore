# Reader benchmarks and engineering trade-offs

[LexCore](../README.md) · [Fixed reader scorecard](reader-scorecard.md) · [Audit code](../builders/reader_audit.py)

The measurements below cover [376702e](https://github.com/rohitdotonl/lexcore/tree/376702ea09d57f5977ce8a1660077dc77e9229b1) with the local enriched dictionary, syntax, grammar, register weights, semantic vectors, Ettin 150M and ModernBERT 395M. The installed Python sources matched the checkout byte for byte. The machine ran Debian 13 on an Intel Xeon Platinum 8573C with a four-CPU quota, Python 3.13.5 and ONNX Runtime 1.32.0 CPU. Both inference workers ran.

This is a regression check. The fixed reader scorecard has a different 500-case context sample and requires fresh editorial review. Its historical 1B baseline and weights are unchanged. No new overall rating or learner retention estimate follows from this page.

## What a reader waits for

| Workload | Requests | Median | P95 | P99 |
| --- | ---: | ---: | ---: | ---: |
| Word only | 1,000 | 1.93 ms | 4.83 ms | 7.75 ms |
| Sentence with the matching example masked | 1,000 | 133.65 ms | 459.94 ms | 777.78 ms |

P95 is the 950th fastest response in each set of 1,000. About one in twenty took longer. P99 uses the 990th. These timings include Python lookup and any model work. The contextual measurement also includes masking and checking the returned ID. They exclude the desktop, selection probe, rendering and process launch.

One persistent reader handled example lookups and reverse searches before the two timed passes. It processed the same ordered headwords once without sentences and once with them. The first contextual call on that new reader (*bank* in “We sat on the river bank.”) took **2.09 seconds**. A later warm-up call (*beam* in the sunlight sentence) took **4.80 seconds**. These are individual observations during model warm-up. The OS file cache was uncontrolled. Other work, including coverage and search audits, ran during portions of the session. Avoid treating these numbers as service guarantees or a controlled comparison with other machines.

## Which meaning came first?

**761 of 1,000** first readings matched the reference sense ID. The other 239 failed that exact test. [Masking](../builders/context_audit.py) removes case-insensitive copies of the test sentence from candidate examples before ranking. [Prediction](../builders/replay_audit.py) checks the first sense of the first group. A missing result counts as a miss. Another plausible reading can still fail.

The frozen panel contains one citation per distinct headword. Of the 1,000 citations, 982 came from Wiktionary, 17 from Simple English and one from Tatoeba. The references include 668 nouns, 253 adjectives, 69 verbs and 10 adverbs. The sample favours uncommon vocabulary and comes from the dictionary itself. It was used previously to compare fallbacks. It cannot establish performance on unseen books, independent human labels or everyday conversation.

The local panel SHA-256 is `831bc51be4ec67630bac3ba71cba684cdfe1f4ad6f2a8e221720e4bd808374cd`. The citations stay outside Git. The digest identifies the exact input for maintainers who hold it. Public checkouts can build another sample using the [replay procedure](#comparing-revisions-on-fixed-inputs), with different counts.

### Why the fallback changed

The earlier paired experiment used [d8021f1](https://github.com/rohitdotonl/lexcore/tree/d8021f1), experimental native workers and the same panel. These figures were recalculated from the archived per-headword results. The retired model was not rerun for this documentation update.

| Warm paired trial | 150M + 1B | 150M + 395M |
| --- | ---: | ---: |
| First sense correct | 776 | 761 |
| P95 | 1,997 ms | 536 ms |

The smaller fallback gained 38 first choices and lost 53. The project accepted a net loss of 15 correct answers in this sample in exchange for lower tail latency and a smaller model. The paired trial used a different inference stack from the current Python run. Compare columns within that trial only.

## Search, pronunciation and study

| Check | Observed | Scope |
| --- | ---: | --- |
| [Reverse prompts](../builders/reverse_audit.py) | 99/120 first, 115/120 top five | Three fixed sets of 60, 30 and 30 descriptions |
| Spelling recovery | 198/200 top three | Alternating middle deletion and transposition on selected study words, seed 805 |
| Regional spelling and IPA | 76/76 | Fixed expected results |
| Pronunciation patterns | 20/20 | Programmatic checks, no listening test |
| [Study list](../builders/coverage.py) | 2,637/2,637 | First reading had an explanation, three distinct examples and UK and US transcriptions |
| Sentence and definition questions | 2,637/2,637 each | Sentence answers restore the source sentence and include provenance |
| Grammar notes / synonym comparisons | 1,226 / 637 words | Availability on that same list |

Of the 2,637 first explanations, 2,504 were labelled AI-written, 118 came from Simple English and 15 used rules. For 1,471 first readings, at least one of the displayed examples was labelled AI-written. Counts cannot assess factual accuracy, naturalness, teaching value or retention.

These audit commands require the enriched profile with `--fallback`. Run them from the repository root. Record the profile, interpreter and data revision with the output.

```sh
export PYTHONPATH=engine
/usr/bin/python3 -m builders.reader_audit coverage
/usr/bin/python3 -m builders.reader_audit search
/usr/bin/python3 -m builders.reader_audit sounds
```

## Storage and memory

| Active component | Apparent bytes |
| --- | ---: |
| Dictionary directory including indexes and model files | 1,493,353,653 |
| Dedicated inference packages | 165,286,196 |
| Python engine, compatibility package and two launchers | 1,155,206 |
| **Total** | **1,659,795,055** |

The active installation was **340,204,945 bytes below** the 2 GB ceiling. This is a format 2 lexicon with a local clusters index. Fresh format 3 builds and machines with several installations will have different totals. The count excludes the shared system Python, unrelated interpreter installations, build inputs, optional audio tools and cache, backups and client applications. The recording cache has a separate 32 MiB cap.

One Linux resident memory snapshot during replay showed 123,716 KiB for the reader and 311,004 and 589,984 KiB for its two workers. Summed RSS can count shared pages twice. This snapshot cannot establish peak or minimum RAM.

For the default Linux paths, use GNU du with apparent sizes. Adjust the paths for custom installations.

```sh
site=$(/usr/bin/python3 -m site --user-site)
du -sbc "${DICTIONARY_DATA:-${XDG_DATA_HOME:-$HOME/.local/share}/dictionary}" \
  "$site/lexcore" "$site/dictionary" "$site/_lexcore_ettin" \
  "$HOME/.local/bin/lexcore" "$HOME/.local/bin/dictionary"
```

The measured lexicon SHA-256 starts with `d6428fc4c11d1b1b` and metadata with `fb981f72e29ac03a`. The release manifest in the dictionary directory carries the full digests.

## Comparing revisions on fixed inputs

For a new comparison, set `SNAPSHOT` to a new file path outside Git and run the following from the checkout against one enriched dictionary, then switch to the other revision and its matching data for the second command. Use the same local snapshot path, compatible IDs and the same model profile. Keep the snapshot outside Git. Regenerating it after a change can silently alter the sample.

```sh
PYTHONPATH=engine /usr/bin/python3 -m builders.replay_audit freeze "$SNAPSHOT"
PYTHONPATH=engine /usr/bin/python3 -m builders.replay_audit compare "$SNAPSHOT"
```

These commands create a separate replay population. The [reader scorecard](reader-scorecard.md) requires its original 10,831-case snapshot from 80110a9 and validates the digest of its 500 sampled cases.

### Grammatical categories in sentences

The scorecard uses three pinned Universal Dependencies English test splits. Keep the original filenames in a separate directory.

- [English Web Treebank](https://raw.githubusercontent.com/UniversalDependencies/UD_English-EWT/491be069d36e378f67c29f183699eea88308ea42/en_ewt-ud-test.conllu)
- [GUM](https://raw.githubusercontent.com/UniversalDependencies/UD_English-GUM/8e168382a25686ca6253deb7c4ef839494ddb154/en_gum-ud-test.conllu)
- [PUD](https://raw.githubusercontent.com/UniversalDependencies/UD_English-PUD/a697bab43d4111073356de0df5802488bca3de7e/en_pud-ud-test.conllu)

## Historical record

The [experiment decisions](experiment-decisions.md) explain which ranking and runtime designs were rejected or deferred, how they were tested and what could justify another trial.

The [previous README at 376702e](https://github.com/rohitdotonl/lexcore/blob/376702ea09d57f5977ce8a1660077dc77e9229b1/README.md#quality-checks) preserves the detailed experiment log, rejected ranking approaches, external datasets, editorial reviews and older profiles. Those results belong to their respective revisions and protocols. Use the [current build guide](../builders/README.md) for installation.
