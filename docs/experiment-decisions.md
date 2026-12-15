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
- **Inference tuning, phase 43.** Quantised matrix multiplication accounted for roughly 50% and 58% of profiled operator time in the 150M and 395M models. Keep three threads and the existing graph optimisations. Neither four threads nor BASIC graph optimisation established a median or P95 win on the matched 240 cases. Recheck with different CPUs or kernels.
- **Reading sessions, phase 44.** Compared with d952794 and Lemma 564738d, the first 240 previously used masked regression headwords retained identical final payloads (181 correct, zero gains or losses). The initial meaning changed on refinement in 22 cases. Keep previews provisional and save only final results. Expanding each score cache from 64 to 256 entries helped a deliberate replay of the last 100 contexts, even after releasing both models. Distinct contexts still pay inference costs. Keeping both models warm across 65 seconds used about 881 MiB of proportional memory. Release the fallback after two idle minutes and both after five, or sooner under memory pressure. Revisit these defaults with natural reading gaps, real cache hit rates and low-memory devices.
- **Single-pass previews, phase 45.** Against the local phase 44 changes on d952794 and Lemma 564738d, two paired runs on the same 240 regression cases preserved all final payloads (181 correct, zero gains and losses). A synchronous gloss callback reduced first-response P95 from 274 to 211 ms and 293 to 231 ms. Preliminary meanings changed on completion in 25 cases versus 22. Instrumentation counted 283 versus 304 primary calls and 133 fallback calls each. Final P95 rose from 639 to 655 ms and 662 to 708 ms with paired intervals spanning zero. Keep previews optional. Verify final latency on larger device-specific samples before claiming a tail improvement.

### Inference scheduling and fusion, phases 46–51

Compare each trial with its own phase 45 control (local single-pass changes on d952794). The shared Xeon CPU had a four-core quota and no exposed GPU. Warm paired timings include Python lookup and worker communication. The 1,000 masked regression headwords scored 761 first and 958 top three. The 200 additional headwords scored 153 and 194. No reference ID was missing. Both panels preserved all final payload and preview hashes with bounded waiting and separately with native fusion. Each had zero gains and losses. The 200 previously unscored families came from the document, difficult, frequency and development partitions (50 each, SHA-256 prefix `88ccbb44e131`). Grammar fitting had seen 198 spellings.

- **Parallel work (46 and 49).** On 240 repeated regression cases, speculative fallback and reversed-pair work with native fusion and two threads per model preserved every result. Only 55 of 136 speculative calls were consumed. Final P95 fell from 662 to 613 ms, but its paired interval included zero and worker CPU rose 31%. Reconsider on independently available execution units with higher utilisation.
- **CPU scheduling (48).** Three threads with a 100 microsecond active wait reduced final P95 from 601 to 544 ms on 1,000 cases (paired bootstrap 95% delta −93 to −28 ms). On 200 it went from 547 to 565 ms and worker CPU rose 21%. Keep sleeping workers. Revisit only with consistent target-device gains and measured battery impact.
- **Graph and runtime (47, 48 and 50).** OpenVINO CPU and the built-in rotary fusion changed raw scores on fixed input probes. A custom C++ operator combined projection splitting, head layout and rotary arithmetic with floating-point contraction disabled. On 1,000 cases, final P95 fell from 1,009 to 881 ms (95% delta −233 to −14 ms) and worker CPU fell 12%. On 200, P95 went from 844 to 858 ms (−249 to +142 ms). Retain the original verified graphs. Revisit native fusion with portable builds, verified binaries and larger independent device trials. Substituting both graphs kept the estimate near 1.66 GB. Shipping a second copy exceeds the budget.
- **Distillation feasibility (51).** Among 11,762 training rows from 6,413 families, 3,469 had at least four candidates. On 200 sampled training families the fallback gained nine and lost seven correct first choices versus primary alone. Collect more ambiguous examples with adjudicated labels and hold out families before training a student. No student was trained.

### Packed quantised matrix multiplication, phase 52

Compared with the phase 50 native QKV prototype on the local phase 45 reader (d952794 base), packing signed weights in advance and using AVX-512 VNNI for 200 matrix products preserved 2,054 raw score streams, 1,200 previews or completed first responses and all final payloads. The same previously scored panels retained 761/1,000 and 153/200 first choices, 958 and 194 top-three hits, zero missing IDs and no gains or losses. Explicit classifier Gemm restored exact scores after the custom operator prevented the usual graph fusion.

Final median/P95 in milliseconds went from 190/830 to 164/745 on regression and 237/892 to 211/987 on the reserved panel. A subsequent reversed-order repeat on the latter went from 158/643 to 153/578. All three paired P95 intervals included zero. Regression worker CPU fell 15% and peak sampled worker PSS fell from 848 to 788 MiB. Replacing the previous graphs brought staged size to 1,662,087,427 bytes. Keep this host-specific build experimental. Require repeatable paired tail gains across devices before adding an ISA-specific distribution path.

## Evidence boundaries and maintenance

The 3,000-case blind panel and 1,700-case joint trial used masked dictionary examples. Only 30 and 26 targets respectively reached Zipf frequency four. Earlier grammar training excluded these target spellings. Pretraining exposure is unknown. A reference ID can be ambiguous. Independent human agreement on natural prose remains a priority before large training investments.

The joint panel used rows 301–2,000 of the earlier frozen validation set because rows 1–300 had already been scored. The SHA-256 prefixes for the 1,000 regression, 3,000 blind and 1,700 joint panels are respectively `831bc51be4ec`, `54d824496524` and `cd59e4d208fb`. These identify historical inputs for anyone holding the private archives. The repository does not distribute those panels.

When a new trial changes a decision, update its section here. Include the baseline revision, sample and exposure, paired gains and losses, resource trade-offs and the condition for another trial. Preserve earlier results when superseding them. Keep raw examples, weights and rejected implementations outside the shipping package.
