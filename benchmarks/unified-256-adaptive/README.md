# Note 25 · Unified-256-Adaptive

Benchmark report · 16 December 2026 · 1,616 distinct formulas · 43,632 timed calls

**Unified-256-Adaptive completed 1,613/1,616 cases (99.81%) and lowered PAR-2 by 60.0% versus Unified-256.** The name describes a deterministic rule evaluated before search. This experimental configuration enables pair testing at the root only when the extracted equation set is empty and the current clause count is at most 2.5 times the number of used variables. Adding the existing conditional pair pass to Unified-256 recovered 14 cases with no losses. A learned selector recovered six when the test family was withheld and 13 when similar problems were available in training. All gains came from AIM. Keep the published default unchanged pending a genuinely new benchmark.

## Completion and total cost

A case counts only if all three runs returned the correct answer within one CPU second each. PAR-2 averages CPU milliseconds across calls and charges 2,000 ms for a timeout. Lower is better.

| Policy | Solved / 1,616 | SAT / 1,359 | UNSAT / 257 | Timeout calls | PAR-2 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Unified-256 | 1599 | 1358 | 241 | 51 | 26.57 |
| Unified-256-Adaptive | 1613 | 1359 | 254 | 9 | 10.62 |
| Adaptive-ML · held-out family | 1605 | 1358 | 247 | 33 | 21.80 |
| Adaptive-ML · mixed folds | 1612 | 1359 | 253 | 12 | 11.64 |
| Original policy on 256-bit engine | 1599 | 1358 | 241 | 51 | 28.58 |
| Note 23 control | 1598 | 1358 | 240 | 54 | 29.98 |
| Note 23 pair variant | 1612 | 1359 | 253 | 12 | 13.13 |
| MiniSat 2.2 | 1615 | 1359 | 256 | 3 | 6.42 |
| Glucose 4.2 | 1616 | 1359 | 257 | 0 | 8.71 |

Of 43,632 calls, 36,681 returned verified keys, 6,726 returned UNSAT matching the reference and 225 timed out. There were no incorrect returned decisions. MiniSat had the lowest overall PAR-2 and Glucose completed every case. The Adaptive-ML rows evaluate one model design under two training protocols.

**How much room is there for automatic selection?** Even choosing the cheaper measured configuration separately for every case after seeing the results would reduce the pair rule’s PAR-2 from 10.62 to 8.85 ms with zero selection cost. Measured prediction and feature costs averaged 1.41 ms per completed automatic call in this forked Python harness. Both routes timed out on aim-200-1_6-no-3, hole9 and hole10. A choice between those observed outcomes cannot recover any of the three.

## Where the difference came from

Each entry below is the number completed in all three rounds. The two ML columns use the same off-the-shelf model and different training splits.

| Panel | Cases | Unified-256 | Adaptive | Held-out | Mixed | MiniSat | Glucose |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| AIM | 72 | 57 | 71 | 63 | 70 | 72 | 72 |
| UF | 40 | 40 | 40 | 40 | 40 | 40 | 40 |
| Sparse | 40 | 40 | 40 | 40 | 40 | 40 | 40 |
| Color | 40 | 40 | 40 | 40 | 40 | 40 | 40 |
| Flat | 1199 | 1199 | 1199 | 1199 | 1199 | 1199 | 1199 |
| McKay | 200 | 200 | 200 | 200 | 200 | 200 | 200 |
| PHOLE | 5 | 3 | 3 | 3 | 3 | 4 | 5 |
| DUBOIS | 12 | 12 | 12 | 12 | 12 | 12 | 12 |
| PRET | 8 | 8 | 8 | 8 | 8 | 8 | 8 |

**CPU cost by panel, PAR-2 in ms**

| Panel | Cases | Unified-256 | Adaptive | Held-out | Mixed | MiniSat | Glucose |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| AIM | 72 | 422.95 | 31.32 | 253.89 | 60.33 | 1.40 | 1.49 |
| UF | 40 | 68.76 | 68.63 | 69.60 | 68.55 | 142.50 | 281.13 |
| Sparse | 40 | 15.04 | 17.69 | 19.17 | 18.50 | 1.50 | 1.48 |
| Color | 40 | 5.24 | 62.79 | 64.97 | 6.21 | 1.44 | 1.51 |
| Flat | 1199 | 3.64 | 3.67 | 4.94 | 4.92 | 1.56 | 1.64 |
| McKay | 200 | 0.94 | 1.12 | 2.41 | 2.29 | 0.59 | 0.63 |
| PHOLE | 5 | 865.66 | 855.77 | 864.45 | 862.18 | 478.97 | 89.82 |
| DUBOIS | 12 | 1.76 | 1.71 | 2.98 | 3.08 | 1.61 | 1.48 |
| PRET | 8 | 2.16 | 2.10 | 3.40 | 3.77 | 6.39 | 5.25 |

**AIM drove the improvement.** On 200-variable AIM alone, the fixed rule reached 23/24 versus 15/24 for Unified-256. With all AIM history withheld, the selector disabled the option on all 16 low-density AIM-200 formulas, ending at 15/24. Mixed folds reached 22/24. Training on familiar inputs made the result look substantially better.

**Two locks looked identical to the selector.** Both aim-200-2_0-no-1 and aim-200-2_0-yes1-2 had 200 variables, 399 normalized clauses, density 1.995 and one binary clause. On the first, Unified-256 timed out three times and the pair rule finished in a median 7.97 ms. On the second, enabling it raised median CPU time from 5.76 to 8.47 ms. A deterministic choice using only these measurements must give both the same recommendation within one fitted model.

**Remove AIM and the ranking changes.** Unified-256 and its pair-enabled version each completed 1,542/1,544 cases. PAR-2 rose from 8.09 to 9.65 ms with the pair rule. On generated coloring problems it rose from 5.24 to 62.79 ms. The automatic model trained without coloring data enabled the option on all 40 generated graphs. The fixed rule retained Unified-256’s advantage on the 40 UF/UUF formulas, where its eligibility check skipped pair testing.

UF includes 20 solvable and 20 impossible random 200-variable SATLIB formulas. Sparse and Color are the 40 sparse random and 40 generated coloring cases from Note 23. McKay covers 200 small public graphs. Flat contains 1,199 satisfiable graph formulas. PHOLE contains five pigeonhole problems. DUBOIS and PRET contain 20 impossible instances. The full [dataset guide](https://github.com/helenristov/pnp-lab/tree/6e1f07d8a23b6548eef4338e06b93f6a5cdceada/benchmarks/pair-testing) gives the encodings and provenance.

## How the comparison works

1. **Fixed comparison.** Toggle the archived Note 23 pair pass on the same Unified-256 engine. Both retain signed scoring and reduced probing. The enabled version still checks the original eligibility conditions. Note 23’s older pair variant and control use a different policy and are separate rows.

2. **Automatic comparison.** A standard scikit-learn regression tree predicts the difference in archived Note 23/24 times between that older control and pair variant. Input measurements are variable count, clause count, density and fraction of two-literal clauses. The model sees no names, answers or results for its test formulas. A positive predicted saving selects the pair-enabled configuration. The selected solver makes the SAT decision.

3. **Test transfer.** In the primary test each model excludes one entire group from training. The five groups are AIM, random (UF and Sparse), coloring (Color, Flat and McKay), DUBOIS with PRET, and PHOLE. The second test uses five shuffled folds that allow related examples in training. These are out-of-fold evaluations on historical datasets, not a prospective trial on newly collected data.

4. **Count the costs.** The CPU limit includes feature extraction, prediction, conversion, initialization, search and key extraction. Training and compilation are excluded. Separate forked processes and the Python wrapper can dominate tiny cases. Each formula-round used shuffled solver order on one pinned core. Eight workers ran concurrently.

5. **Check every return.** Labels come from the earlier studies. All returned SAT keys were checked against both original and normalized clauses. UNSAT decisions were checked against the reference labels. A timeout gives no decision. The verifier also compared completed automatic calls with their selected fixed configuration for keys and search counters.

## What the evidence supports

Treat the fixed pair rule as a candidate for workloads like AIM. The two ML assessments did not beat it on overall completion or PAR-2. This is evidence about a particular model, timing harness and workload mix. The sample contains 1,199 Flat cases and only five PHOLE cases. The prior training costs also came from a different underlying search policy. No trial here establishes universal performance or a worst-case complexity bound.

The next evaluation should separate two objectives. For cost, verify any selection advantage on untouched sparse UNSAT families at 150–250 variables, including deployment overhead. For coverage, track the three shared misses separately. Their resolution requires more than choosing between these two recorded alternatives.

## Check the published results

[Scores](scores.csv) · [Three-round timings](times.csv) · [Dataset sources](../pair-testing/) · [Earlier experiments](../../research-notes/LockLab-Note-23.pdf)

From the repository root run `python -B benchmarks/unified-256-adaptive/check.py`. This standard-library check recomputes completions, timeouts and PAR-2 from 43,632 saved timings. It checks the arithmetic only. The public solver command still runs Unified-256.

Each timing cell lists three CPU times in microseconds separated by slashes. T means a timeout. The labels identify the verified reference answers. The 1,616 formulas come from the earlier studies and should not be counted as fresh instances.

| Data column | Configuration |
|---|---|
| improved | Unified-256 |
| matched | Unified-256-Adaptive |
| unseen / mixed | Adaptive-ML with a whole family withheld / five shuffled folds |
| baseline | Original policy on the 256-variable engine |
| bridge_single / pairs | Note 23 control / older pair variant |
| m22 / g42 | MiniSat 2.2 / Glucose 4.2 |

The main rows in scores.csv are disjoint by dataset. All, AIM200, WithoutAIM and WithoutFlat are summaries or subsets. The completed-only mean uses per-case medians. The enabled column counts assignments to the Adaptive configuration before its internal eligibility check. It does not count actual pair passes. The selection_ms column measures mean feature and prediction cost on completed calls.
