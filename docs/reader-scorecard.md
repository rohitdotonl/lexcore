# Reader and vocabulary learner scorecard

The first baseline is **8.2/10** for [b77b951](https://github.com/rohitdotonl/lexcore/tree/b77b951) with enriched English data, syntax, vectors, clusters and the optional 1B fallback. This is a provisional engineering index. Earlier informal ratings have no comparable baseline. A different profile needs its own run.

The ten weights are fixed. Within a category, average the listed fractions equally and multiply by ten. Multiply each unrounded category result by its weight and sum. Round only for display. The pass rules below are initial design choices made during the baseline review. Keep them fixed for comparisons. The [calculation and individual review exceptions](../builders/reader_score.py) are public. The review was by AI, without independent human validation.

| Category | Weight | Score / 10 | Equally weighted checks |
|---|---:|---:|---|
| Definition clarity and accuracy | 20% | 8.8 | Specific enough to identify the meaning 47/50, accessible wording 41/50 |
| Contextual meaning selection | 20% | 7.6 | First sense matches the masked example link 381/500 |
| Vocabulary coverage | 10% | 9.9 | Exact spelling and category present for 7,940/8,078 distinct pairs and 26,323/26,605 occurrences |
| Example quality | 10% | 5.7 | Useful first sentence 30/50, three distinct examples 1,438/2,637 |
| Everyday meaning first | 10% | 8.5 | Plausible everyday default 44/50, first category matches observed use 15,788/19,227 ambiguous occurrences |
| Learning and retention support | 10% | 8.0 | Sentence questions 2,637/2,637, definition questions 2,630/2,637, simpler explanations 1,437/2,637, informative blanks 16/25 |
| Synonyms, distinctions and usage | 8% | 8.3 | Useful related term or usage guidance 33/50, correct basic contrasts 20/20 |
| Pronunciation and regions | 5% | 9.8 | UK IPA 49/50, US IPA 48/50, regional spelling plus IPA 76/76, sound patterns 20/20 |
| Search and spelling | 4% | 9.1 | Reverse search first 98/120 and top five 115/120, spelling top three 192/200 |
| Speed and resources | 3% | 5.2 | Plain under 100 ms 299/300, contextual under 500 ms 56/100, within 2 GB 0/1 |

## What the checks mean

The review panel has 25 study words and 25 other English lemmas. Start a Python 3.14 random generator with seed 691044. Sample from the sorted study list, then from sorted unique ASCII alphabetic lemmas longer than two letters in the three test files below, excluding study words. Keep the resulting [50 words](../builders/reader_score.py) fixed across revisions. Review the first reading for a plain lookup, including any simpler explanation. Each check is binary. A missing item fails the relevant check.

- **Definitions** need to distinguish the meaning without a circular reference, excessive breadth or a missing essential qualification. Score accessibility separately. Prefer a direct explanation that a learner can understand without another lookup. These are judgments of apparent adequacy, with no independent fact check of the complete dictionary.
- **Examples** need a natural, self-contained sentence that helps a learner infer the selected meaning and matches the usage label. For example, the first *reopen* sentence uses an intransitive construction under a transitive reading. A fragment or a missing example fails. The second check measures variety on the study list. A historical mechanical readability check in the [experiment log](benchmarks.md#historical-record) only inspects form.
- **Everyday priority** accepts a common current reading when several are plausible. *Hollow* opening on a valley and *substantial* opening on physical existence were marked down. The separate category check hides the sentence and counts only exact lookups with at least two supported grammatical categories. A category match alone cannot establish sense accuracy.
- **Learning** asks whether learners can practice in both directions and get a simpler explanation. For the first 25 words, a blank needs enough relevant surrounding information to suggest the intended response. “____ constantly gets in the way” gives little guidance. No delayed recall or real learner retention was measured.
- **Relations** require at least one helpful synonym, antonym, distinction or usage cue consistent with the reading. Review 20 confusion notes drawn with seed 410 for a correct, intelligible basic contrast. This checks the sampled notes and says little about missing pairs.
- **Context** uses the same 500 reserved internal examples as the preceding engine review, sampled with seed 84539. The test sentence is removed from ranking evidence. A single reference ID can reject another valid interpretation. The dictionary and these examples have informed development.
- **Coverage** uses eligible, unambiguous-in-position ASCII tokens in the pinned English treebanks. It tests presence of the observed part of speech. It does not measure full English coverage. **Pronunciation** checks transcription availability and selected expected patterns, with no listening test.
- **Search** combines three fixed reverse prompt sets with synthetic errors. For 200 study words sampled with seed 805, alternate a middle transposition and a deletion. Check the resolved key followed by suggestions. Real typing errors can be harder.
- **Resources** use one warm Linux ARM64 run. Median lookup times were 7.0 ms plain and 420.1 ms contextual. CPU load affects timing. The local data directory and dedicated inference runtime alone totalled 2,013,881,575 apparent bytes, already above the 2,000,000,000-byte ceiling. Include engine code and launchers too when checking a complete installation. This setup fails the size goal regardless of its aggregate score.

## Reproduction

Run `python3 -m builders.reader_score` from the checkout to recompute the **stored baseline** without a dictionary installation. For a fresh assessment, collect measurements separately, rerate the review items and retain a new dated set of counts. Never carry editorial marks forward automatically. Use a second reviewer blinded to revision and fresh words before making strong quality claims. Small decimal differences can reflect judgment or timing noise.

For new live checks use the enriched profile with `--fallback` (150M plus 395M). Record the model profile with every result. The original baseline used the retired 1B fallback and requires the historical revision to reproduce. Use Python 3.14 and the three [pinned UD test files](benchmarks.md#grammatical-categories-in-sentences), named `en_ewt-ud-test.conllu`, `en_gum-ud-test.conllu` and `en_pud-ud-test.conllu` in an otherwise empty directory. Set UD to that directory and SNAPSHOT to the local [fixed example snapshot](benchmarks.md#comparing-revisions-on-fixed-inputs) frozen with 80110a9. Keep source sentences and snapshots outside Git. The audit checks the sampled input digest before scoring. Timings use seeds 405 and 406.

```sh
export PYTHONPATH=engine
python3 -m builders.reader_audit review
python3 -m builders.reader_audit context --snapshot "$SNAPSHOT"
python3 -m builders.reader_audit vocabulary --ud "$UD"
python3 -m builders.reader_audit coverage
python3 -m builders.reader_audit search
python3 -m builders.reader_audit sounds
python3 -m builders.reader_audit timing --ud "$UD"
du -sb "${DICTIONARY_DATA:-${XDG_DATA_HOME:-$HOME/.local/share}/dictionary}" "$(python3 -m site --user-site)/_lexcore_ettin"
```
