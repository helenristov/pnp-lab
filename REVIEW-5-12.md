# Verification review · Issues 5–12

30 December 2026 · Linux, CPython 3.12.16 with assertions enabled

The reported baseline was [59d2d69](https://github.com/helenristov/pnp-lab/commit/59d2d69980ced4243f3cd9e6e82caacbe59c5b28). Only the root README changed between that commit and the review base, b48afa9. Replays used separate working directories to preserve historical evidence.

**No recorded benchmark verdict changed.** The checker accepted an invalid certificate on a constructed input. This is a real soundness defect in that version of the checker. The replay found no example of this defect among the published Frontier decisions. Paper 11 needs corrections to its claims about damaged proofs, test scope and line statistics. The tests below do not prove universal soundness or implementation correctness.

## Findings and changes

| Issue | Reproduction | Correction and impact |
|---|---|---|
| [5](https://github.com/helenristov/pnp-lab/issues/5) | For the unit clause x, the old checker accepted key 1 and a contradictory certificate using a repeated variable. It also accepted a nonbinary key for a negative clause and lost checks under optimized Python. | Reject repeated or out-of-range variable IDs, invalid RHS values, malformed literals and nonbinary keys. Refuse optimized Python. All 543 decided inputs passed again, including 72 XOR certificates with 2,640 equations. |
| [6](https://github.com/helenristov/pnp-lab/issues/6) | Compatibility mode accepted 53 damaged copies that dpr-trim explicitly rejected. Stripping deletions led to 52 acceptances in compatibility mode. The previous summary counted the reverse direction. | Correct the manuscript, implementation and summaries. The exception is uuf50-0381 literal-swap, line 16 of the stripped copy. A rejection by a particular checker does not settle semantic validity. |
| [7](https://github.com/helenristov/pnp-lab/issues/7) | Upper medians were presented as medians. Engine counters, PR lines and totals including deletions measure different things. The advertised per-kind option exited 2. | Use midpoint medians, distinguish the counters, document the actual source-proof sampling option and record the generated writer hash on future cross-checks. See below. |
| [8](https://github.com/helenristov/pnp-lab/issues/8) | The Note 05 comparison stopped the root verifier. The notes verifier failed on fast.py. Two SCC README hashes failed in the 51-entry manifest. | Repair the template, pin the archived fast.py hash and report current drift separately. Refresh manifests for changed files. All 19 studies, frozen archive checks and SCC hashes pass. The ZIP evidence is unchanged. |
| [9](https://github.com/helenristov/pnp-lab/issues/9) | Same-name tasks of different sizes received proof credit in a simulated UNSAT run. The old report could retain a conflicting UNSAT label beside checked SAT keys. | Require unique identities, matching dimensions and SHA-256 of the ordered input for a join. Abort on a checked SAT key contradicting saved UNSAT. The loader admits 130 of 132 non-archive CNFs. Both flagships skipped five long-clause pigeonhole records. |
| [10](https://github.com/helenristov/pnp-lab/issues/10) | Zero rounds and empty versions let empty logs pass. A bogus route passed in a 19,440-call round. Simulated exits 1, 2, −11 and 127 counted as rejections. One-round and single-CPU reports retained historical descriptions. | Require positive integer repetitions, expected methods, valid routes and exit 3 on each negative control. Generate descriptions from metadata. Both complete scorecards reproduce byte for byte. All 499 UNSAT trees and eight real negative controls pass. |
| [11](https://github.com/helenristov/pnp-lab/issues/11) | Marker drift at 29 of 29 positions at each of 375 and 1,280 pixels. Sparse clauses and sparse formulas passed validation. | Share n + 4 between label, curve and marker. Check holes. Chromium replay found zero mismatches at each width. This is a tutorial change. |
| [12](https://github.com/helenristov/pnp-lab/issues/12) | 53 current-branch PDF links to 22 moved targets in eight PDFs, stale root fragments and a 29-entry description of a 44-entry Paper 09 index. | Update annotations, references, anchors and counts, including S40A and S40B. The eight PDFs retain identical extracted text on every page. Check current targets with Poppler and PyMuPDF. Preserve commit-specific links and provide a [path map](research-notes/Path-map.md). |

## What was independently replayed

* All 2,855 Frontier results matched by unique group, family and name, with 323 SAT, 220 UNSAT and 2,312 UNKNOWN. The 543/14 structural coverage comparison remains 38.8×. Each new digest binds an input from this replay. The pre-review ledger lacked digests, so retrospective byte identity cannot be proven from that ledger alone.
* Across 5,710 flagship calls, Native-SCC returned 1,534 SAT and 1,308 UNSAT, Unified-SCC returned 1,402 SAT and 1,159 UNSAT. All 5,403 answers and 307 skips matched. The flagship runner checks SAT keys. The independent UNSAT reconciliation covers the 1,092 formerly unverified shared records, including all 63 supplemental proofs (26,905 RUP lines, also checked with drat-trim).
* The 2,842 flagship records, seven additional Frontier records and six separately checked supplemental records total 2,855. The final six comprised two checked keys and four checked refutations. Combined totals remain 1,539 SAT and 1,316 UNSAT. This is finite coverage.
* The separate nine- and ten-method benchmarks revalidated 97,200 and 108,000 calls. Both reproduced all result tables. The Frontier small-formula suite checked 4,994 decisions against brute force, declined 3,406 inputs and rejected 103 corruptions. All 28 certificate checks on the 14 worked examples passed.

## Paper 11 evidence

The default writer replay checked **3,583 of 3,583** undamaged refutations with both checkers. The 1,025 SATLIB and Mixed comparisons still have 1,008 shorter logged proofs by added lines (984 and 24). The variant and other research programs were outside this review.

* The 20 verified parity cases have middle added-line counts of 895 and 12,287, giving 6,591. The median node count is 4,351. Prior tables used upper medians of 12,287 and 8,191.
* Positive engine repair counters occur on 199 SATLIB and two Mixed inputs. Positive PR line counts occur on 454 and three. The 767 PR lines measure proof output, not committed repairs. Logging can emit a line before an attempt is discarded.
* The 5,000 random cases matched brute force. Six pigeonhole inputs used preset UNSAT labels. All 2,538 UNSAT proofs passed and all four attempted witness flips on the SAT branch were rejected.
* Replaying the 53 disputed and 98 timing-only records with [dpr-trim 2dff405](https://github.com/marijnheule/dpr-trim/tree/2dff40530dbc6ac78e52bfe917f872cb16780418) recovered 98 DERIVATION statuses. These do not certify a refutation. The archived 451/457 result concerns removal of the whole witness. This review did not replay every one of the 10,875 damaged copies.
* [a8d07a5](https://github.com/helenristov/pnp-lab/commit/a8d07a54d83bf8eca7226f5400ef238017662c8a) first records the historical CSV. That dates the record, but does not identify the exact build that generated it. Total proof lines including deletions were 390,940 archived and 391,178 replayed. Of 202 changed rows, 201 were benchmark rows. Across all 1,045 comparable inputs the line delta equals the recorded repair counter (237 in aggregate). The other change was php-3 (+1). This association does not establish why the historical writer differed. The current default generated C++ source SHA-256 is `2dfd017af4e8a589cd85de7e32b7f62cbec1283f69ce6a87d84a8a9874922a73`. Keep the historical CSV distinct from a fresh run.

**Follow-up to issue #7** · The [Paper 11 addendum](research-papers/11/REPRODUCIBILITY.md) reproduces every archived count in a controlled comparison and explains the 238-line difference. The historical build remains unidentified.

## Regression and replay commands

Run from the repository root with Python 3.12, Node, GNU coreutils, Poppler and a C++17 compiler. The two external proof tools are distinct.

```sh
python3 -B tests/test_review.py
node --test tests/*.mjs
python3 -B verify.py
python3 -B research-notes/check.py
python3 -B benchmarks/verify.py
python3 -B benchmarks/compare_unified.py
python3 -B benchmarks/unified-256/certify.py
python3 -B solvers/frontier/tests/test_frontier.py
python3 -BS solvers/frontier/worked-examples/verify.py
python3 -B solvers/frontier/consolidated/replay.py --drat-trim "$DRAT_TRIM"
python3 -B solvers/frontier/completion/replay.py --drat-trim "$DRAT_TRIM"
python3 -B research-notes/repair-proofs/test_proofs.py
python3 -B research-notes/repair-proofs/replay_disputes.py --dpr-trim "$DPR_TRIM"
```

Use absolute binary paths. Run the following writers only in a fresh disposable checkout of this revision because they replace result files. Compare from the untouched checkout.

```sh
(cd "$FRESH" && python3 -B research-notes/repair-proofs/crosscheck.py --workers 2 --dpr-trim "$DPR_TRIM")
(cd "$FRESH" && python3 -B solvers/frontier/run_flagships.py --workers 3)
python3 -B tests/replay_review.py --workers 4 \
  --crosscheck "$FRESH/research-notes/repair-proofs/crosscheck.csv" \
  --flagships "$FRESH/solvers/frontier/results/flagships.csv"
```
