# LexCore experiment decisions

Start here before changing contextual ranking, model routing or the inference runtime. The enriched reader at [e723d2d](https://github.com/rohitdotonl/lexcore/tree/e723d2d) uses Ettin 150M with selective ModernBERT 395M fallback. **Keep this baseline for the next comparison.** The experiments below explain which designs have already been tested and what evidence could change the decision.

[Current benchmarks](benchmarks.md) · [Reader scorecard](reader-scorecard.md) · [Earlier experiment log](https://github.com/rohitdotonl/lexcore/blob/376702ea09d57f5977ce8a1660077dc77e9229b1/README.md#quality-checks)

## Before repeating an experiment

1. Find the closest trial below. Identify what changed in the data, objective, candidate selection or runtime and which errors that change could recover. Count how many misses the proposed code can actually reach before funding training.
2. Reserve fresh headword families and sources before fitting or choosing thresholds. Mask the tested example, check for duplicates and freeze the panel and acceptance criteria. Treat all scored panels here as regression data. Include frequent words, verbs and independent prose with human sense labels when making claims about everyday reading.
3. Run the current reader and candidate on identical inputs. Record exact first IDs, fixes, regressions, top-three coverage, missing IDs and paired uncertainty. Report reader-acceptable alternatives separately. Keep the fixed scorecard intact.
4. Alternate warmed readers on the same hardware. Measure whole lookups and the subset taking the new path. Report median and P95, cold starts separately, and installed bytes including dedicated dependencies. Keep ordinary lookup offline and the installation below 2,000,000,000 bytes.

The counts below are exact first-sense matches unless otherwise stated. Each comparison has its own control. Different samples, model bundles and execution stacks prevent comparing percentages across rows as a development trend.

## Reweighting and tie-breaking

| Tested design | Paired evidence | Decision and reason to revisit |
| --- | --- | --- |
| [Learned weights for existing clues](https://github.com/rohitdotonl/lexcore/blob/376702ea09d57f5977ce8a1660077dc77e9229b1/README.md#learning-the-weights-of-existing-clues) at 41f5879 | Five extra reserved matches, seven fewer study matches, losses on both UK and US checks. | Retain regional and study controls. A gain on reserved examples alone did not transfer. |
| Pairwise logistic reranker at 2b004fe, 22 coefficients trained on 4,200 headwords | With 150M + 1B, 233 → 234 on 300 unseen words (6 fixes, 5 losses). Frozen 500, 386 → 383 (5 fixes, 8 losses). Vector-only confirmation, 2,008 → 2,027 of 2,977, p = .183. | Removed. Reweighting five readings inside the selected category cannot recover the wrong category. Require new discriminating evidence and confirmation against the full cascade. |
| Phrase override, phases 12–16 | The small-model check lost one correct answer and gained none. | Keep the phrase as a candidate for model comparison. A direct override needs separate evidence on ambiguous phrases. |
| Adaptive same-category comparison, phases 31–41 | Validation pilot 223 → 222 of 300. Blind 2,365 → 2,369 of 3,000 (17 fixes, 13 losses, p = .585). Earlier 1,000-case regression 761 → 759. | Failed validation and blind accuracy criteria. Investigate confident mistakes before adding more tie-breakers. |

The adaptive comparison combined neighbouring words, grammatical frames, distinctive gloss terms, shared definition terms, adjacent sentences and a 64-dimensional contrastive encoder trained on 11,762 examples. The encoder alone fixed ten blind cases and broke eight. Distinctive gloss terms fixed four and broke seven. The training labels were checked for unique dictionary attachment. Independent semantic review remains open.

**Reachability mattered more than the number of features.** Of 635 blind misses, 316 were behind a closed confidence gate, 149 belonged to another part of speech, 12 exceeded the adjustment cap, two were outside the shortlist and three IDs were absent. At most 153 could be repaired under those rules. Even a perfect correction of those cases with zero losses reaches only 2,518/3,000 (83.93%). This ceiling applies to that specific comparison.

## Embeddings and model substitutions

These trials used [d8021f1](https://github.com/rohitdotonl/lexcore/tree/d8021f1) with the earlier 150M + 1B cascade as control.

| Trial | Evidence | Decision and reason to revisit |
| --- | --- | --- |
| Frozen MiniLM sentence-to-definition cosine search, phases 17–18 | On 240 words the control scored 184, the projected 128-dimensional index 84 and the 384-dimensional float index 91. A router requiring agreement with the syntax/vector leader and a cosine margin of at least 0.10 scored 178 (1 fix, 7 losses). | Reject the shortcut. Both indexes used the same quantised encoder. Restoring index precision and dimensions recovered little. A model trained on competing dictionary senses remains a distinct hypothesis. |
| Standalone specialist WSD models, phase 19 | On a separate 240 words the control scored 182. Ettin 1B INT8 scored 174 (15 fixes, 23 losses). ModernBERT 395M INT8 scored 172 (13 fixes, 23 losses). | Retain selective inference. These models replaced both stages. The 395M model has a different role as the current fallback. Reconsider a standalone model with evidence of transfer to LexCore sense IDs. |
| Restoring the retired 1B fallback, phase 27 | [Paired native trial](benchmarks.md#why-the-fallback-changed) on 1,000 words. The 1B path scored 776 against 761 for 395M, but P95 was 1,997 against 536 ms. | The project accepted an accuracy cost for size and speed. Require a fresh paired comparison including the runtime before proposing a reversal. |

## Joint grammatical and semantic selection

The existing [reader](../engine/lexcore/core.py) can already reconsider the grammatical category through [rescue_pos](../engine/lexcore/contextual.py). Phase 42 replaced initial within-category ranking and subsequent rescue on eligible inputs with one mixed prompt. It interleaved up to eight definitions across nouns, verbs, adjectives and adverbs, with a bounded syntax preference and lexical scores relative to each category leader.

On 1,700 previously unscored headwords at e723d2d, first choices fell from 1,348 to 1,347 (17 fixes, 18 losses, three wrong-to-wrong changes, p = 1.0). Both retained 1,673 top-three matches and identical sets of returned IDs. Ten category switches helped and ten hurt. Within-category changes fixed seven and broke eight.

| Warm lookup sample | Current median → joint | Current P95 → joint |
| --- | ---: | ---: |
| All 1,700 | 114.8 → 110.7 ms | 500.7 → 470.8 ms |
| 591 using the joint result | 124.3 → 131.7 ms | 466.6 → 435.5 ms |

**Keep the existing rescue path.** The staged change added only 2,581 bytes, but accuracy did not improve and the affected subset had a higher median. A useful follow-up would isolate category selection while preserving the original within-category order. Test that separately on fresh inputs before changing the noun preference.

## Latency and runtime

- **Native code, phases 20–24.** Rust sped up isolated retrieval and ranking. The hybrid full-lookup median fell 6.6% on 556 queries while form labels and prefix search slowed down. The native inference worker preserved tested outputs but compared four native threads against three Python-worker threads. Profile the current bundle and match thread settings before attributing gains to language choice or proposing a rewrite.
- **Retired 1B optimisations, phases 25–26.** INT8 substitution cut P95 but lost four net first choices on 240 words. Alternative INT4 arithmetic preserved first choices on 360 fresh words and cut P95 from 1,589 to 1,400 ms. It changed 127 payloads, including three lower-order swaps. Those measurements concern the former 1B graph. Verify numeric scores and full ordering when claiming output parity.
- **Narrower fallback threshold, phase 40.** On 300 development cases, calls fell from 144 to 128 and P95 from 585 to 552 ms. One fix and two losses left 227 correct against 228. The separate adaptive comparison raised median latency from 123 to 136 ms. Measure both costs and regressions before skipping inference.

## Evidence boundaries and maintenance

The 3,000-case blind panel and 1,700-case joint trial used masked dictionary examples. Only 30 and 26 targets respectively reached Zipf frequency four. Earlier grammar training excluded these target spellings. Pretraining exposure is unknown. A reference ID can be ambiguous. Independent human agreement on natural prose remains a priority before large training investments.

The joint panel used rows 301–2,000 of the earlier frozen validation set because rows 1–300 had already been scored. The SHA-256 prefixes for the 1,000 regression, 3,000 blind and 1,700 joint panels are respectively `831bc51be4ec`, `54d824496524` and `cd59e4d208fb`. These identify historical inputs for anyone holding the private archives. The repository does not distribute those panels.

When a new trial changes a decision, update its section here. Include the baseline revision, sample and exposure, paired gains and losses, resource trade-offs and the condition for another trial. Preserve earlier results when superseding them. Keep raw examples, weights and rejected implementations outside the shipping package.
