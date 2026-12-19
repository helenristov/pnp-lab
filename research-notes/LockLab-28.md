# LockLab 28 · Which mathematical findings help Unified-256-Adaptive?

**16 December 2026 · Experimental solver evaluation · Internal research note**

**Parity recognition made the biggest difference to coverage.** Adaptive finished 1,773 of 1,776 formulas. Removing three-variable parity recognition cost 30 completions, removing pair testing cost 14 and removing weighted scoring cost one. No single removal recovered any of Adaptive’s three misses. The strongest runtime trade-off was pair testing. It helped on AIM while slowing down some graph problems substantially.

These are separate comparisons against one fixed solver. Adding the differences together would assume the techniques act independently. This study measures marginal effects under a time budget. It makes no worst-case complexity claim.

## 1. What changed when each feature was removed?

Each row switches off one feature in the Note 25 configuration. A completion requires three correct decisions in three shuffled rounds, each within one CPU second. Columns on the right cover only the 1,728 formulas every variant completed. Splits count main search branches once per formula. Time is the mean of per-formula median elapsed time in a separate replay.

| Configuration | Solved / 1,776 | Lost vs Adaptive | Timeout calls | Common splits | Common ms |
|---|---:|---:|---:|---:|---:|
| **Adaptive** | **1,773** | — | 9 | 66,548 | 4.339 |
| Without triple parity extraction | 1,743 | 30 | 99 | 745,522 | 5.161 |
| Without root pair testing | 1,759 | 14 | 51 | 75,918 | 3.198 |
| Without weighted signed scoring | 1,772 | 1 | 12 | 145,093 | 5.668 |
| Without signed links | 1,773 | 0 | 9 | 66,548 | 4.332 |
| Without root repairs | 1,773 | 0 | 9 | 66,993 | 4.286 |
| Without derived binary clauses | 1,773 | 0 | 9 | 67,233 | 4.415 |

Adaptive returned 1,454 SAT and 319 UNSAT decisions per round. All 37,098 returned decisions across the seven variants agreed with reference labels. We rechecked all 30,531 returned keys against the original clauses. UNSAT decisions were compared with archived labels. We did not generate new refutations. The other 198 calls timed out. All three rounds agreed on completion and split counts.

On the original 1,616 cases Adaptive reproduced Note 25’s 1,613 completions. The unresolved cases were `aim-200-1_6-no-3`, `hole9` and `hole10`. All variants missed them. A better selector restricted to the recorded outcomes cannot close that gap.

## 2. Where the effects came from

**Parity · Notes 2, 12 and 13.** A parity equation specifies whether an odd or even number of selected dials are on. Combining these equations can expose a contradiction before branching. Adaptive closed 80 constructed parity cases, 12 DUBOIS and eight PRET inputs during initial algebra. Disabling triple extraction lost ten, twelve and eight respectively, all UNSAT. On the 70 shared parity finishes, removing extraction increased main splits from zero to 678,918. On the 80 mixed formulas both versions completed all cases. The large benefit was concentrated in problems where parity was decisive.

**Pair testing · Notes 5 and 23–25.** The fixed pass raised AIM completion from 57 to 71 of 72. It recovered 13 UNSAT and one SAT. Among the 57 AIM cases every configuration finished, Adaptive was faster on only 19, yet cut the mean from 5.72 to 1.57 ms. Large wins on a minority drove that average. On the 40 generated coloring cases both solved all 40. Testing pairs reduced splits from 738 to 542 but raised mean time from 3.21 to 56.91 ms. Adaptive was slower on 29 of 40. These are generated graphs, separate from the Flat and McKay panels.

**Weighted scoring · adapted from Note 19.** With reduced probing held fixed, scoring saved `hole8` and reduced splits from 114,359 to 42,166 on the 40 random 200-variable SATLIB formulas. Time fell from 119.22 to 62.65 ms, with gains on 33 of 40. This evaluates the implemented ranking heuristic, not the full theory of Note 19.

**Repairs · Notes 6–12.** Disabling root repairs added just 445 splits on the common set, with no change in coverage. On the 40 sparse random formulas removing repairs was faster on all 40 in the replay, dropping the mean from 15.04 to 12.52 ms. This is a reason to measure repair cost on a new panel before changing the default. It does not invalidate repair certificates.

**Signed links and binary clauses · Notes 3–5 and 13.** A signed link says two dials must agree or disagree. Removing links left total main-panel splits unchanged. Removing derived binary clauses added 685. A separate diagnostic below shows that both can affect whether algebra suffices.

## 3. What the main panel would have missed

### A. One hundred paired controls from Note 13

After seeing the small link effect, we replayed the archived bridge generator on 50 compatible and 50 incompatible locks. All seven settings finished all 100. The figures below are totals for one round. These selected examples demonstrate behavior under known structure and are excluded from the primary rankings.

| Configuration | Settled by initial algebra | Probes | Main splits |
|---|---:|---:|---:|
| Adaptive | 100 | 0 | 0 |
| Without signed links | 26 | 124 | 0 |
| Without derived binary clauses | 26 | 1,815 | 0 |
| Without triple parity extraction | 0 | 274,717 | 60,858 |

Links can eliminate the need to probe even where they do not change the final answer or branch count. This is evidence of a mechanism on constructed examples, not a general timing win.

### B. Reduced group problems from Notes 21 and 22

We ran the existing methods separately on identical group-level constraints. Each triple must contain both Boolean values. Adaptive received the equivalent pair of clauses that exclude all-zero and all-one triples. The other methods received the original triples. Only nine of the twelve archived lifted examples had at most 256 groups. All 144 small controls fit. Each method ran three times, and we checked returned keys. OPEN means a sufficient method declined to decide.

| Already reduced input | Adaptive | Note 21 | Note 22 |
|---|---:|---:|---:|
| 144 small satisfiable controls | 144 | 0 | 17 |
| 9 structured examples, including 3 UNSAT | 9 | 9 | 4 |
| **Total decided** | **153** | **9** | **21** |

Adaptive left no additional completion for these methods to recover. This comparison starts after group discovery and excludes the large cases where reduction might be most valuable. The specialist methods may return OPEN and Note 22 only seeks witnesses. They ran to return without a matched timeout. No speed ranking follows. We did not integrate a group detector into Adaptive or measure discovery on the full lifted inputs. Notes 14–18 and 20–22 are not independently switchable components of this solver. The study does not estimate a separate contribution for every paper.

## 4. Measurement record

- **Inputs.** All 1,616 archived Note 25 cases plus the 80 parity and 80 mixed controls from the earlier Unified benchmark. The main mix is dominated by 1,199 Flat cases. Family composition affects every pooled ranking. The additional 100 bridge and 153 group problems are separate diagnostics. No unseen-data claim is warranted.
- **Implementation.** Linux, Python 3.12.16, g++ 14.2, C++17, -O3, native CPU, AMD EPYC 9V74. Seven pinned workers used fixed pseudorandom orders. Each main call used a fresh fork, a profiling timer and a CPU-time check around the in-memory solver API. Compilation, loading, fork setup and independent witness rechecking were outside the solver clock. The wrapper’s built-in validation was inside. Exact switches are in study.py. Removing a feature may also change downstream eligibility for other features.
- **Timing correction.** The process clock recorded zero for 15,562 short decisions. Do not interpret zero as instantaneous or use the exploratory CPU PAR-2 column for fine rankings. We therefore timed the 1,728 common finishes again with a monotonic wall clock. The 36,288 batches cover three rounds and seven variants. Each batch averaged three fresh API calls, or one on the slower Color, UF, Sparse and PHOLE panels. Each formula contributes the median of three batches. These elapsed times exclude 48 cases, including all recovered cases. They answer a different question from coverage. Concurrent load, repeated inputs and short durations limit precision. Tiny differences are inconclusive.
- **Validity.** This is a retrospective comparison on familiar workloads. We did not optimize a new configuration, rerun external competitors or change the published solver. The study is independent of any proposed proof of P versus NP.

## 5. Recommendation

Keep parity extraction, signed scoring and the current reference build. Preserve pair testing as a measured strength on AIM. Before changing its default, freeze a comparison on unfamiliar sparse UNSAT and coloring families and specify a tolerable slowdown in advance. Report completion and elapsed time separately. The next high-value test for group recognition needs original large inputs and must include the cost of recognition, reconstruction and failed attempts.

## Sources and replication

[Study index and bibliography](https://github.com/helenristov/pnp-lab/tree/64ffac09863c51b5be7b84e36e71dd2fcc0c9ba2) · [Unified controls](https://github.com/helenristov/pnp-lab/tree/64ffac09863c51b5be7b84e36e71dd2fcc0c9ba2/benchmarks/unified) · [Note 21](https://github.com/helenristov/pnp-lab/tree/64ffac09863c51b5be7b84e36e71dd2fcc0c9ba2/experiments/reductions) · [Note 22](https://github.com/helenristov/pnp-lab/tree/64ffac09863c51b5be7b84e36e71dd2fcc0c9ba2/experiments/screening) · [Note 25](https://github.com/helenristov/pnp-lab/tree/64ffac09863c51b5be7b84e36e71dd2fcc0c9ba2/benchmarks/unified-256-adaptive)

The accompanying archive contains the study inputs, source, raw trials, witness strings and check script. See README.md for replication.
