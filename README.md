# LockLab

[Try the lock](https://boolean-lock-lab.helen-ristov.chatgpt.site/) · [Benchmarks](#benchmark-results) · [All 28 studies](#research-papers) · [Roadmap](#roadmap) · [Run the solver](#reproduce-the-work) · [Detailed report through Note 24](https://github.com/helenristov/pnp-lab/blob/5ab30117f965fb7ed64ac8ee98325c6339fe0642/README.md) · [Archive](archive/)

## 1. Introduction to LockLab

**How many combinations can you rule out before you have to guess?** The [interactive lab](https://boolean-lock-lab.helen-ristov.chatgpt.site/) gives you 12 on/off dials, 16 rules and one working key among 4,096 combinations. Try a key, then step through the solver’s decisions.

A dial is a Boolean variable. Each 3-SAT rule is a clause with three alternatives. For example, $x_1 \lor \neg x_2 \lor x_3$ fails only at `010` on those dials. That rules out $2^9=512$ keys at once. Different rules can reject the same keys, so their counts overlap.

Checking one key takes at most three tests per clause. Finding a key, or proving none exists, can take much longer. **LockLab’s strongest results come from recognizing structure that lets it skip search.** The benefit depends on the input, and P versus NP remains open.

> **[Read the comprehensive research review (PDF)](papers/LockLab-Cross-Check.pdf)**  
> The 19-page review evaluates **126 claims and interpretations across 28 completed studies** (Notes 1–25 and 28–30). It identifies restricted results, counterexamples and proofs awaiting outside review. [Notes 26 and 27 are pending](#roadmap).

<a name="benchmark-results"></a>

## 2. Solver benchmark results

### Recognizing equivalent dials · Notes 28–30

**The experimental rewrite recovered all 66 missed representations of 20 impossible locks.** It also slowed the broader benchmark by 24.4% without gaining a completion. [Unified-256-Adaptive](benchmarks/unified-256-adaptive/) remains the reference. The [equality rewrite](benchmarks/unified-256-rewrite/) is optional.

| Paired test in Note 30 | Adaptive | With rewrite | Mean elapsed time, Adaptive → rewrite |
|---|---:|---:|---:|
| All seven encodings of 160 locks | 1,054/1,120 | **1,120/1,120** | 21.26 → 1.77 ms |
| Fully concealed subset | 140/160 | **160/160** | 37.31 → 1.80 ms |
| Five placements on 20 impossible locks | 51/100 | **100/100** | 295.11 → 2.55 ms |
| Broader Note 28 benchmark | 1,773/1,776 | 1,773/1,776 | 6.18 → 7.69 ms |

Completion requires three correct calls within one CPU second each. Times include preprocessing and average the per-input median wall times **only where both versions finished**. The rows overlap. On the 140 shared fully concealed finishes, the rewrite reduced main search splits from 1,395,597 to zero. It was faster on 60 of those 140, with large gains on the expensive cases. These timings use a different metric from Note 25’s PAR-2.

[Note 28](papers/LockLab-28.md) switched off one feature at a time. Removing parity recognition cost 30 completions, pair testing cost 14 and weighted scoring cost one. These separate effects cannot be added. [Note 29](papers/LockLab-29.pdf) then varied how the same equations appeared. [Note 30](papers/LockLab-30.pdf) restored the visible relationships before running the same solver.

[Full packages and data](benchmarks/structure-recognition/) · [Paired comparisons](benchmarks/unified-256-rewrite/main-summary.csv) · [Broader benchmark](benchmarks/unified-256-rewrite/controls-summary.csv)

### Unified-256-Adaptive · Note 25

**[Unified-256-Adaptive](benchmarks/unified-256-adaptive/) completed 1,613 of 1,616 cases (99.81%).** It uses a fixed rule to decide whether to test pairs of dials before search. It recovered 14 cases without losing any that Unified-256 solved, and reduced the overall timeout-penalized cost by **60.0%**. It also completed more cases at lower cost than either machine-learning evaluation.

| Configuration | Completed | AIM | PAR-2 ms ↓ |
|---|---:|---:|---:|
| Unified-256 | 1,599 | 57/72 | 26.57 |
| **Unified-256-Adaptive** | **1,613** | **71/72** | **10.62** |
| Adaptive-ML · held-out family | 1,605 | 63/72 | 21.80 |
| Adaptive-ML · mixed folds | 1,612 | 70/72 | 11.64 |
| MiniSat 2.2 | 1,615 | 72/72 | **6.42** |
| Glucose 4.2 | **1,616** | 72/72 | 8.71 |

Each case required three correct runs with a one-second CPU limit per run. PAR-2 averages CPU time and charges two seconds per timeout. **All 14 gains came from AIM.** Excluding AIM, both LockLab versions completed 1,542/1,544 cases and Adaptive cost more (9.65 vs. 8.09 ms). Unified-256 remains the default.

[All nine configurations and test design](benchmarks/unified-256-adaptive/) · [Scores by dataset](benchmarks/unified-256-adaptive/scores.csv) · [Dataset guide](benchmarks/pair-testing/)

### Unified-256 on random 3-SAT

All four configurations correctly decided **999/999** [SATLIB UF/UUF formulas](benchmarks/unified-256/results/manifest.csv) in each of three rounds. The table shows mean CPU milliseconds per formula, using each formula’s median run. Both LockLab policies used the 256-variable engine.

| Variables | Cases | Original policy | unified-256 | MiniSat 2.2 | Glucose 4.2 | vs. MiniSat | vs. Glucose |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 150 | 200 | 18.44 | **11.07** | 11.99 | 23.08 | 1.08× | 2.09× |
| 175 | 200 | 53.09 | **28.84** | 38.09 | 85.35 | 1.32× | 2.96× |
| 200 | 199 | 161.90 | **73.16** | 137.05 | 312.17 | 1.87× | 4.27× |
| 225 | 200 | 459.01 | **186.99** | 555.22 | 1,016.29 | 2.97× | 5.43× |
| 250 | 200 | 1,458.54 | **503.45** | 2,202.77 | 2,781.78 | 4.38× | 5.53× |

At 250 variables Unified-256 was fastest on **155/200** cases and finished **182/200** within one second. It led all four configurations on every one of the 200 impossible cases at 225 and 250 variables. Its mean time still grew **45.5×** from 150 to 250 variables.

<details>
<summary>250-variable breakdown, verification and earlier Unified results</summary>

| 250-variable measure | Original policy | unified-256 | MiniSat 2.2 | Glucose 4.2 |
| --- | ---: | ---: | ---: | ---: |
| SAT mean, ms | 626.17 | **209.87** | 787.83 | 1,604.74 |
| UNSAT mean, ms | 2,290.90 | **797.04** | 3,617.70 | 3,958.82 |
| 95th percentile, ms | 3,438.82 | **1,191.18** | 6,745.25 | 5,904.72 |
| At most 1 second | 79 / 200 | **182 / 200** | 77 / 200 | 47 / 200 |
| Fastest of four | 20 / 200 | **155 / 200** | 20 / 200 | 5 / 200 |

The scaling study checked 6,000 keys and independently replayed 499 impossibility proofs. [Timings](benchmarks/unified-256/results/timings.csv) · [Proofs](benchmarks/unified-256/results/proofs.csv) · [Study and code](benchmarks/unified-256/)

In the [earlier ten-solver comparison](benchmarks/unified/competition/), original Unified decided 2,160/2,160 cases and ranked first by mean PAR-2, which charges twice the time limit for a timeout. Glucose was faster on 2,090 cases. On 40 impossible parity locks, Unified averaged **0.201 ms** versus Glucose’s **10.900 ms**. Removing those 40 put Unified third.

</details>

### Earlier pair experiments · Notes 23–24

A contradiction under two settings rules out every key containing that pair. On AIM, pair testing recovered **14 cases**. On 40 generated graphs it took **13.4×** as long as its matched control. Compare the pair variant with its control to isolate the effect of that test. These earlier variants used a different search policy from Unified-256-Adaptive.

| Cases completed in all three rounds | unified-256 | Pair control | Pair testing | MiniSat 2.2 | Glucose 4.2 |
|---|---:|---:|---:|---:|---:|
| Note 23 · AIM | 57/72 | 57/72 | **71/72** | 72/72 | 72/72 |
| Note 23 · Random 200, sparse random and generated graphs | 120/120 | 120/120 | 120/120 | 120/120 | 120/120 |
| **Note 23 · Total** | **177/192** | **177/192** | **191/192** | **192/192** | **192/192** |
| Note 24 · Flat graph coloring | 1,199/1,199 | 1,199/1,199 | 1,199/1,199 | 1,199/1,199 | 1,199/1,199 |
| Note 24 · DUBOIS and PRET | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 |
| Note 24 · Pigeonhole | 3/5 | 2/5 | 2/5 | 4/5 | 5/5 |
| Note 24 · McKay graphs | 200/200 | 200/200 | 200/200 | 200/200 | 200/200 |
| **Note 24 · Total** | **1,422/1,424** | **1,421/1,424** | **1,421/1,424** | **1,423/1,424** | **1,424/1,424** |

Each case required three correct runs with one CPU second per run. Every returned answer matched the reference. A timeout leaves the case unresolved. Separate ten-second AIM tests yielded **58/72** for Unified-256 and **71/72** for the pair variant.

<details>
<summary>Dataset sources, test design and timing trade-offs</summary>

- **Random and AIM.** Note 23 reused 40 SATLIB formulas with 200 variables and 860 clauses. LockLab’s 40 sparse formulas had 400 clauses and all were solvable. AIM includes single-key and impossible locks at that same size and density. The smaller AIM cases informed the pilot.
- **Graph coloring.** Adjacent regions must have different colors. We used 40 generated graphs, 1,199 SATLIB Flat formulas and 200 public McKay graphs. Pair testing settled all 166 impossible McKay graphs before ordinary search, yet mean time across all 200 rose from **0.706 to 0.872 ms**.
- **Other impossible locks.** DUBOIS supplies generated contradictions, PRET encodes two-coloring and PHOLE puts more pigeons than holes into separate holes. Unified-256 timed out on the two largest PHOLE cases.

[Dataset guide and timings](benchmarks/pair-testing/) · [All eight Note 23 configurations](benchmarks/pair-testing/23-scores.csv) · [Note 24 SATLIB](benchmarks/pair-testing/24-satlib-scores.csv) · [Note 24 graphs](benchmarks/pair-testing/24-graphs-scores.csv)

</details>

## 3. Breakthroughs and key insights

### A. Mathematical structure

Relabeling every dial to display 1 requires knowing which labels to reverse. That already encodes a key. A more useful shortcut is to prove two dials always agree or disagree, then represent both with one choice.

<a name="one-lock-three-reductions"></a>

| Constructed example | What the experiment established |
|---|---|
| [128 dials](experiments/exception-choices/) | All 50 keys agree on 121 dials. Seven dials distinguish the keys. |
| [209,952 dials](experiments/concealed/) | Even with matching occurrence counts, signed relationships exposed six independent choices and exactly 64 keys. |
| [2,187 dials](experiments/reductions/) | Recovering 27 groups left the answer open. Accounting for their connections on a ring gave exactly 648 keys. |
| [248,832 dials](experiments/screening/results/lift.txt) | The solver recovered 3,072 groups. Fixing 2,112 left 960 independently free. All $2^{960}$ completions of that partial key work. The total number of keys is unknown. |

### B. Solver improvements

- **Safe moves.** On [41 stalled cases](experiments/proof-gaps/) repairs solved 22 and pair trials finished 19. A [follow-up](experiments/one-dial/) certified a first move on all 130 earlier misses. One safe move can still leave a difficult search.
- **Signed choices.** On [144 new cases](experiments/overlapping/), using literal signs raised decisions within budget from 110 to 141 and complete covers from 84 to 128. Decision nodes fell 53.1%.
- **Screening equations.** On [120 fresh cases](experiments/screening/results/new.csv), checked keys rose from 92 to 120. The median largest local system fell from 288 groups to 12. A random walk also solved all 120.
- **Selection limits.** In Note 25 both Unified-256 settings timed out on `aim-200-1_6-no-3`, `hole9` and `hole10`. Switching between them could not recover those three cases. The next test is whether the AIM gains transfer to unfamiliar sparse UNSAT datasets.

<details>
<summary>Additional results from repair, reuse and screening experiments</summary>

| Finding | What worked | Where it fell short |
| --- | --- | --- |
| [Extend Unified to 256 variables](benchmarks/unified-256/) | The new policy cut CPU time by 40.0% at 150 variables and 65.5% at 250 on random SATLIB inputs. | Mean time still grew 45.5× across those sizes. The two search changes were tested together. |
| [Retain algebra across trials](benchmarks/unified/#timed-comparison) | On 100 constructed linked locks, Unified decided all 100 before the first trial. Restarting after a failed candidate cost 93,463 main splits. | On the 2,160 development locks, 8.7% fewer main splits came with 8,848 internal repair splits. Median time rose 9.8% in this separate feature study. |
| [Replace equivalent dials](benchmarks/unified/bound.md) | On a 69-dial construction, substitution reduced 228 clauses to 20 and 65,535 main splits to zero. | It still took 14 trials and six repair checks. This pass changed none of the 2,160 benchmark inputs. |
| [Reuse repeated subproblems](benchmarks/reuse/) | A pilot achieved an 11.02× median paired speed ratio on seven presentations of one impossible 89-dial construction. | It never switched on the 2,160 benchmark inputs and won only once on the solvable variants. |
| [Combine the recorded evidence](experiments/combined/) | Across Notes 14–17, capped methods together covered 2,074 distinct locks. Follow-ups increased coverage to 2,088. | These counts combine separate runs. Unified solved all [72 remaining locks](experiments/combined/remaining.csv). |
| [Use signs when choosing branches](experiments/overlapping/) | The search for the seven-dial cover fell from 1,939 to 869 nodes. Median discovery time fell from 7.15 to 5.12 ms over 31 paired runs. | Scoring cost more per node. Finding just one key in an earlier direct search took 221 nodes. |
| [Recover signed groups](experiments/concealed/) | Two constructed families yielded groups even after individual occurrence counts stopped distinguishing dials. | All 144 random controls fell outside the detector’s filters. |
| [Solve the rules between groups](experiments/reductions/results/lifts.csv) | Across 12 full signed examples, the study checked nine keys and established three impossibilities. | A failed attempt to combine a restricted list of options can miss a valid key. |
| [Choose local equations first](experiments/screening/results/ablation.csv) | With the same later steps, the previous selection rule yielded 60 keys on the fresh 120 cases. The new rule yielded 120. | Randomly shuffling the scores yielded zero. These comparisons reuse the same cases and add no new test inputs. |

| Group problems in the [Note 22 comparison](experiments/screening/results/audit.txt) | Inputs | Note 21 | Note 22 | [Random walk](experiments/screening/results/walk.csv) |
| --- | ---: | ---: | ---: | ---: |
| [Earlier cases used in development](experiments/screening/results/prior.csv) | 120 | 89 | 120 | 120 |
| [Fresh seeds, same construction](experiments/screening/results/new.csv) | 120 | 92 | 120 | 120 |
| [Increasing fractions of changed rules](experiments/screening/results/density.csv) | 120 | 19 | 90 | 120 |
| [Earlier small random controls](experiments/screening/results/small.csv) | 144 | 0 | 17 | 144 |
| [Large random controls](experiments/screening/results/large.csv) | 30 | 0 | 0 | 30 |
| **Checked keys across these panels** | **534** | **200** | **347** | **534** |

All 534 screening inputs were solvable. At the highest tested change rate, $1/4$, Note 22 found 0/30 keys. [Detailed comparisons](https://github.com/helenristov/pnp-lab/blob/5ab30117f965fb7ed64ac8ee98325c6339fe0642/README.md#b-solver-improvements)

</details>

<a name="mathematical-results"></a>

### C. Establishing bounds for P = NP

For input length $N$, suppose polynomial-time preprocessing leaves $r$ Boolean choices and each remaining case takes polynomial time. Then

$$
T(N)\le p(N)+2^r v(N),\qquad r\le c\log_2 N\implies 2^r\le N^c.
$$

The missing step is a single correct, efficiently discoverable reduction with that guarantee for **every** input, including impossible locks. Free choices that can take either value without affecting a rule need no enumeration.

| Result | Exact scope |
| --- | --- |
| [Reading bound, Note 9](papers/Safe-Turn-Bounds.pdf#page=5) | For $n=5k+1$, the minimum worst-case reading count is $R(n)=2k=2(n-1)/5$ for the specified conditional flip on that family. |
| [Depth, Note 12](experiments/depth/proofs.md) | On the chain, the original proof depth is $k$ and the best split-and-propagate depth is $1+\lceil\log_2 k\rceil$. Other families require linear depth under these rules. |
| [Rank, Note 14](experiments/choices/PROOFS.md) | For the specified cover problem, the greedy rank is between the optimum $\kappa$ and $3\kappa$. A grid family forces linear rank. |
| [Cost of certification, Notes 17–19](experiments/overlapping/THEORY.md) | The proposed construction separates global recovery from certifying small substitutions by ordinary resolution. In Note 19 the substitution affects 1 through $\lfloor n/16\rfloor$ variables. The proof restriction matters. |
| [Logarithmic choices, Note 19](experiments/overlapping/THEORY.md) | On a promised family, degree counts identify a core. Linear algebra fixes it. Each implication cycle then needs one bit, leaving $k=\Theta(\log n)$ choices and a polynomial search. The degree gap and core uniqueness are assumptions about this family. |
| [Hidden groups, Note 20](experiments/concealed/THEORY.md) | One constructed family retains logarithmically many independent choices after the frequency clue disappears. With different links, the problem between groups can still encode NP-complete NAE-3-SAT. |
| [Independent groups, Note 22](experiments/screening/THEORY.md) | On the unedited family with $g=96h$ groups, the proposed sharp maximum number of groups we can leave independently free while fixing the rest is $D(F_h)=30h=5g/16$. Those free groups need no search. |

[Note 22’s counterexample](experiments/screening/THEORY.md#an-explicit-infinite-family-that-the-screen-misses) requires at least $g/3$ choices for that screen. This rules out a universal logarithmic bound for the screen. Notes 17–19 propose that finding a whole key by linear algebra can be polynomial even when certifying a small substitution requires an exponentially long resolution proof. This argument still needs independent review.

### Why 3-SAT is NP-complete

A key is checkable in polynomial time. Cook–Levin reduces every problem in NP to SAT, and auxiliary variables convert SAT to 3-SAT with polynomial growth while preserving satisfiability. A polynomial-time algorithm deciding every 3-SAT instance would prove **P = NP**. Benchmark wins and limits on specific proof rules leave the general question open.

<a name="research-papers"></a>

## 4. Research papers by focus area

The [cross-check report](papers/LockLab-Cross-Check.pdf) indexes **28 completed studies** on page 2. Pages 3–13 review the 22 mathematical papers. Pages 14–17 cover the six solver studies, with the latest findings on pages 16–17. Pages 18–19 summarize the mathematical conclusions and verification record. These exploratory studies have not received external peer review.

### A. Mathematical structure

| Paper | Question and supporting work |
| --- | --- |
| [01 · All-ones orientation](papers/All-Ones-Orientation.pdf) | [Can relabeling the dials reveal a key?](experiments/algebraic/) |
| [02 · Algebraic lock](papers/Algebraic-Lock.pdf) | [What can low-degree polynomial equations recover?](experiments/algebraic/) |
| [04 · Safe groups](papers/Safe-Groups.pdf) | [Can a group satisfy every rule it touches?](experiments/safe-groups/) |
| [05 · Hidden links](papers/Hidden-Links.pdf) | [How can probes recover equalities across clauses?](experiments/hidden-links/) |
| [16 · Coordinated reductions](papers/LockLab-Coordinated-Reductions.pdf) | [When do joint substitutions expose small tables?](experiments/interfaces/) |
| [18 · Many exceptions, few choices?](papers/LockLab-Exception-Choices.pdf) | [Seven unfixed dials, 50 keys and the cost of recovering a key from a pattern](experiments/exception-choices/) |
| [19 · What parity leaves out](papers/LockLab-Overlapping.pdf) | [Overlapping exceptions, identical equations with different keys and signed branching](experiments/overlapping/) |
| [20 · Finding hidden groups of dials](papers/LockLab-Concealed.pdf) | [How can we recover linked dials when all their occurrence counts match?](experiments/concealed/) |
| [21 · What survives between groups?](papers/LockLab-Reductions.pdf) | [Can we count keys on rings or combine local choices without trying every tuple?](experiments/reductions/) |
| [29 · Same lock, different clues](papers/LockLab-29.pdf) | [How does concealment change recognition when the solutions are preserved?](benchmarks/structure-recognition/LockLab-29.zip) |

### B. Solver improvements

| Paper | Question and supporting work |
| --- | --- |
| [03 · One safe dial](papers/One-Safe-Dial.pdf) | [Which trial assignments expose tractable structure?](experiments/safe-dial/) |
| [06 · Finding safe choices](papers/Branch-Repair.pdf) | [Can a solver certify that it can discard a branch?](experiments/branch-repair/) |
| [07 · Where the 41 locks stalled](papers/Examining-41-Locks.pdf) | [Why can one safe move leave work unfinished?](experiments/proof-gaps/) |
| [08 · One safe turn](papers/One-Safe-Turn.pdf) | [Can a repair depend on a few other dials?](experiments/conditional-repairs/) |
| [11 · The 130 missed repairs](papers/The-130-Missed-Repairs.pdf) | [Which proof strategies recover missed turns?](experiments/one-dial/) |
| [13 · LockLab Unified](papers/LockLab-Unified.pdf) | [How do algebra, proofs and complete search work together?](benchmarks/unified/) |
| [15 · Repeated subproblems](papers/LockLab-Repeated-Subproblems.pdf) | [When does recognizing a repeated problem repay its cost?](experiments/repetition/) |
| [22 · Which equations should wait?](papers/LockLab-Screening.pdf) | [How does selecting triples before elimination change the remaining work?](experiments/screening/) |
| [23 · When does pair testing pay?](benchmarks/pair-testing/Note-23.md) | [Which cases did the pair pass recover, and what did it cost?](benchmarks/pair-testing/23-scores.csv) |
| [24 · Automatic selection](benchmarks/pair-testing/Note-24.md) | [Do equal-size graphs benefit equally from pair testing?](benchmarks/pair-testing/24-graphs-scores.csv) |
| [25 · Unified-256-Adaptive](benchmarks/unified-256-adaptive/) | [How did rule-based selection compare with learned selection?](benchmarks/unified-256-adaptive/scores.csv) |
| [28 · Which mathematical findings help Adaptive?](papers/LockLab-28.md) | [Which features changed coverage, search effort or elapsed time?](benchmarks/structure-recognition/LockLab-28.zip) |
| [30 · Recognizing equivalent dials](papers/LockLab-30.pdf) | [When does an equality rewrite help, and what does the proof audit establish?](benchmarks/structure-recognition/LockLab-30.zip) |

### C. Bounds and proof complexity

| Paper | Question and supporting work |
| --- | --- |
| [09 · Safe-turn bounds](papers/Safe-Turn-Bounds.pdf) | [How many readings are necessary in the worst case?](experiments/safe-turns/) |
| [10 · Compact repairs](papers/Compact-Repairs.pdf) | [Can finding a short repair encode the original problem?](experiments/compact-repairs/) |
| [12 · How deep is a safe turn?](papers/Safe-Turn-Depth.pdf) | [How far must split-and-propagate proofs go?](experiments/depth/) |
| [14 · Logarithmic choices](papers/LockLab-Logarithmic-Choices.pdf) | [Can rank bound the decisions needed to reduce a formula to 2-SAT?](experiments/choices/) |
| [17 · A key before a safe turn](papers/LockLab-Safe-Moves.pdf) | [Can global recovery cost less than certifying a local change?](experiments/safe-moves/) |

[Proofs and downloads for Notes 20–22](https://github.com/helenristov/pnp-lab/blob/5ab30117f965fb7ed64ac8ee98325c6339fe0642/README.md#full-study-packages-and-proofs) · [Research synopsis](SYNOPSIS.md)

### What the new results establish

In Note 29 a copied dial must equal its original. Every key extends in exactly one way. The visible and concealed controls match in size and signed literal counts. In Note 30 the [adapter](benchmarks/unified-256-rewrite/adapter.py) uses an [earlier simplification](benchmarks/unified/bounds.py) to express equivalent dials with a shared representative. It expands the resulting key and checks the original clauses.

This explains the search cost on **this copy construction**. The binary equality clauses create four-cycles, violating the strict triple and girth assumptions in Notes 17–19. The benchmark neither proves nor refutes that proposed separation. The [internal proof review](papers/LockLab-30.pdf) is on pages 3–5.

<a name="roadmap"></a>

### Research roadmap

| Note | Status | What remains |
|---|---|---|
| 26 · Independent proof review | **Pending** | Obtain outside review of the constructions, probability bounds and resolution model in Notes 17–19. Note 30’s internal audit is a starting point. |
| 27 · Independent benchmarking | **Pending** | Freeze the solver settings, one-call budget and tolerable slowdown before testing unfamiliar sparse UNSAT and coloring families. Report each family separately. |
| 31 · Mathematical limitations | Proposed | Index counterexamples by hypothesis and distinguish limits of a particular detector from general lower bounds. |

Notes 26 and 27 keep their original numbers. Pending and proposed work is excluded from the study count. A further open question is whether the recognition gains extend to encodings without explicit copy rules.

<a name="how-unified-works"></a>

## 5. How LockLab’s frontier solver works

[Unified-256](benchmarks/unified-256/) stores dial sets in [four 64-bit words](benchmarks/unified-256/bits.hpp), extending the original 128-variable limit to 256. Its [C++ engine](benchmarks/unified-256/locklab.cpp) accepts up to 100,000 clauses of width at most three.

1. Extract parity equations and shorter clauses implied by the rules.
2. Combine Gaussian elimination with forced assignments. A contradiction closes the branch.
3. Rank dials using literal signs. Try both values for up to ten candidates at the root and one below it per pass.
4. Keep a commitment when a repair proves that at least one key survives if a key exists.
5. Otherwise retain both branches. Check a key against every original clause or exhaust the alternatives. Worst-case search remains exponential.

**Unified-256-Adaptive** is an experimental configuration. It tests pairs at the root only when no equations remain in the extracted set and there are at most 2.5 current clauses per used variable. The ML experiments make an additional choice about enabling that option. The default executable and large constructed-family experiments remain separate. MiniSat and Glucose are independent comparison solvers.

<a name="reproduce-the-work"></a>

## 6. Code to reproduce the work

Use Python 3.12 on Linux or WSL. Running Unified-256 also requires a C++17 compiler with unsigned 128-bit support.

```sh
git clone https://github.com/helenristov/pnp-lab.git
cd pnp-lab
python -B benchmarks/pair-testing/check.py
python -B benchmarks/unified-256-adaptive/check.py
./benchmarks/unified-256/unified-256 benchmarks/unified-256/examples/cross256.cnf --trace
python -B benchmarks/unified-256/certify.py
```

The two checks recalculate scores from 25,968 recorded calls for Notes 23–24 and 43,632 for Note 25. The solver then runs one 256-dial example. The final command checks the 499 saved UNSAT proofs.

For Notes 28–30, follow the [package checks and reproduction instructions](benchmarks/structure-recognition/README.md). To compare both settings directly, use the [optional rewrite example](benchmarks/unified-256-rewrite/README.md). The reference solver requires no changes.

[Running guide](RUNNING.md) · [Fresh scaling benchmark](benchmarks/unified-256/) · [Earlier experiment commands](https://github.com/helenristov/pnp-lab/blob/5ab30117f965fb7ed64ac8ee98325c6339fe0642/README.md#6-code-to-reproduce-the-work)

<a name="research-references"></a>

## 7. Research references

- [UBC SATLIB](https://www.cs.ubc.ca/~hoos/SATLIB/benchm.html) supplies UF/UUF, AIM, Flat, DUBOIS, PRET and PHOLE. See [the dataset guide](benchmarks/pair-testing/) for sample sizes, encodings and exclusions.
- [Brendan McKay’s graph collection](https://users.cecs.anu.edu.au/~bdm/data/graphs.html) supplies the connected nine-vertex graphs in Note 24.
- Xu, Hutter, Hoos and Leyton-Brown, [SATzilla — Portfolio-based Algorithm Selection for SAT](https://new.aaai.org/Library/JAIR/Vol32/jair32-014.php).

<details>
<summary>Full bibliography by topic, from safe moves to proof complexity</summary>

### Safe choices and repairs

The first five entries follow the bibliography in [Note 06](papers/Branch-Repair.pdf#page=6). A useful starting point is the distinction between **what must hold** in every solution and **what can safely be imposed** while preserving a solution.

1. Gwynne and Kullmann, [Generalising unit-refutation completeness and SLUR via nested input resolution](https://arxiv.org/abs/1204.6529) (2013 preprint revision). Definition 4.3 gives the hierarchy behind unit propagation and failed-literal elimination, the two levels tested here.
2. Buss and Thapen, [DRAT and Propagation Redundancy Proofs Without New Variables](https://lmcs.episciences.org/7400) (2021). Definitions 1.12 and 1.13 formalize how a witness can justify adding a constraint without changing whether a solution exists.
3. Heule, Kiesl and Biere, [Encoding Redundancy for Satisfaction-Driven Clause Learning](https://fmv.jku.at/papers/HeuleKieslBiere-TACAS19.pdf) (2019). Explains how to search for evidence that a branch can be discarded and how to check a residual clause by assuming its negation.
4. Anders, Codel and Heule, [Simplify, Order, Break, Repeat](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.SAT.2026.4) (2026). Section 2.1 interprets a substitution as a repair for assignments violating a new constraint. Our level-2 test allows stronger contradiction checks than ordinary unit propagation.
5. Bonacina, Bonet, Kolokolova and Lauria, [Conditional Autarkies: Hard Formulas Made Easy](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.SAT.2026.8) (2026). Section 2.1 distinguishes ordinary and conditional autarkies. The direct-satisfaction comparison in Note 06 uses ordinary autarkies.
6. Bordeaux, Cadoli and Mancini, [A Unifying Framework for Structural Properties of CSPs: Definitions, Complexity, Tractability](https://www.microsoft.com/en-us/research/publication/a-unifying-framework-for-structural-properties-of-csps-definitions-complexity-tractability/) (2008). The definition of *fixability* explains the single-dial case where all other bits can stay unchanged.
7. Kullmann and Marques-Silva, [Computing maximal autarkies with few and simple oracle queries](https://arxiv.org/abs/1505.02371) (2015). Background for the partial assignments that satisfy every clause they touch in Notes 04 and 07.
8. Heule, Kiesl and Biere, [Short Proofs Without New Variables](https://www.cs.cmu.edu/~mheule/publications/spr.pdf). How a witness can justify an extra constraint while preserving satisfiability. Note 08 tests a particular family of conditional changes.

### Compact repairs and one-dial proofs

- Moser and Scheder, [A Full Derandomization of Schöning’s k-SAT Algorithm](https://page.math.tu-berlin.de/~felsner/SemWS17-18/k-sat-Moser-Scheder.pdf). Searching within a bounded distance of a given assignment.
- Ginsberg, Parkes and Roy, [Supermodels and Robustness](https://cdn.aaai.org/AAAI/1998/AAAI98-047.pdf). Repairing small changes to a satisfying assignment.
- Dubois and Dequen, [A backbone-search heuristic for efficient solving of hard 3-SAT formulae](https://ijcai.org/proceedings/2001/35). Literals shared by all solutions.
- Pollitt et al., [Revisiting Clause Vivification](https://www.cs.cmu.edu/~mheule/publications/PoS25-viv.pdf). Proving that some literals can be dropped from a clause.
- Heule and van Maaren, [March_dl](https://www.cs.utexas.edu/~marijn/publications/JSAT2_3_Heule.pdf). Heuristics for selecting a variable to split on.
- Illinois CS 473, [SAT self-reduction](https://courses.grainger.illinois.edu/cs473/sp2011/Lectures/24_notes.pdf#page=7). Recovering a satisfying assignment with repeated decision queries.

### Decision trees and information

- Buhrman and de Wolf, [Complexity Measures and Decision Tree Complexity](https://homepages.cwi.nl/~rdewolf/publ/other/tcs.pdf). How to count adaptive queries independently of the computation between them.
- Stanford EE276, [Entropy, Relative Entropy, and Mutual Information](https://web.stanford.edu/class/ee276/files/previous_notes/lecture_2.pdf). Background for the average information content of a flip pattern.
- Akshay et al., [What’s hard about Boolean Functional Synthesis](https://arxiv.org/abs/1804.05507). How to construct Boolean outputs that satisfy a relation on inputs.

### Probing, groups and hidden links

- Aspvall, Plass and Tarjan, [A Linear-Time Algorithm for Testing the Truth of Certain Quantified Boolean Formulas](https://mathweb.ucsd.edu/~sbuss/CourseWeb/Math268_2007WS/2SAT.pdf) (1979). The implication graph behind the short-clause test in Notes 01, 04 and 05.
- Williams, Gomes and Selman, [On the connections between backdoors, restarts, and heavy-tailedness in combinatorial search](https://www.cs.cornell.edu/gomes/papers/sat03.pdf) (2003). Why assigning a few variables can expose a much easier remainder.
- Dechter, [Bucket elimination: A unifying framework for reasoning](https://ics.uci.edu/~dechter/publications/r76A.pdf) (1999). Background for the exact table elimination in Note 03 and its dependence on width.
- Heule and van Maaren, [Effective Incorporation of Double Look-Ahead Procedures](https://www.cs.cmu.edu/~mheule/publications/doublelook.pdf) (2007) and [Look-Ahead Based SAT Solvers](https://www.cs.cmu.edu/~mheule/publications/p01c05_lah.pdf#page=22) (2009). Additional trial assignments and the use of autarkies in SAT search.
- Biere, Järvisalo and Kiesl, [Preprocessing in SAT Solving](https://fmv.jku.at/papers/BiereJarvisaloKiesl-SAT-Handbook-2021-Preprocessing-Chapter-Manuscript.pdf) (2021). Probing and substitution of equivalent literals, as used in Note 05.
- Soos and Bryant, [Proof Generation for CDCL Solvers Using Gauss-Jordan Elimination](https://arxiv.org/abs/2304.04292) (2023). Reasoning about XOR constraints in SAT solvers.
- Easley and Kleinberg, [Positive and Negative Relationships](https://courses.cit.cornell.edu/info204_2007sp/balance.pdf). Structural balance in signed graphs, useful for understanding the agreement and disagreement patterns in Note 04.

### Algebra and proof complexity

- Henshall, Schachte, Søndergaard and Whiting, [An Algorithm for Affine Approximation of Binary Decision Diagrams](https://cjtcs.cs.uchicago.edu/articles/CATS2009/8/contents.html) (2010). Extracting linear consequences of a Boolean function.
- Hall, [On Representatives of Subsets](https://londmathsoc.onlinelibrary.wiley.com/doi/10.1112/jlms/s1-10.37.26) (1935). The matching criterion behind the construction in Note 01.
- Ben-Sasson and Wigderson, [Short Proofs Are Narrow—Resolution Made Simple](https://people.inf.ethz.ch/emo/SatSem05/Papers/BensassonWidgerson01.pdf) (2001). How the width of clauses constrains resolution proofs.
- Clegg, Edmonds and Impagliazzo, [Using the Groebner Basis Algorithm to Find Proofs of Unsatisfiability](https://www.cse.yorku.ca/~jeff/research/proof_systems/grobner.pdf) (1996). Polynomial reasoning about unsatisfiable formulas, the background for Note 02.
- Alekhnovich and Razborov, [Lower Bounds for Polynomial Calculus: Nonbinomial Case](https://www.mathnet.ru/eng/tm403) (2003), and Razborov, [Propositional proof complexity](https://ems.press/books/standalone/262/5184) (2023). Why bounds on specific proof systems leave the general P versus NP question open.

### Graph structure and proof depth

- Itsykson, Riazanov and Smirnov, [Tight Bounds for Tseitin Formulas](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.SAT.2022.6) (2022). How the structure of a parity graph affects proof size in specific proof systems. Note 12 gives a separate argument for the lab’s split trees.
- Allender, Chen, Lou, Papakonstantinou and Tang, [Width-Parameterized SAT: Time-Space Tradeoffs](https://theoryofcomputing.org/articles/v010a012/v010a012.pdf) (2014). How decomposing a graph can help a SAT solver. The related [separator argument](experiments/depth/proofs.md#6-a-sufficient-condition-for-finding-shallow-proofs) bounds the depth for a restricted class of locks.

### Complexity, search and decision

- Har-Peled, [NP Completeness I, Theorem 1.3.2](https://courses.grainger.illinois.edu/cs573/fa2013/lec/lec/01_npc.pdf). The 3-SAT result used in the [specified-turn reduction](experiments/safe-turns/supplement.md).
- Cook, [The P versus NP Problem](https://www.claymath.org/wp-content/uploads/2022/06/pvsnp.pdf), and the [Clay Mathematics Institute overview](https://www.claymath.org/millennium/p-vs-np/). The formal problem statement and the role of NP-completeness.
- Trevisan, [Computational Complexity, §2.4](https://theory.stanford.edu/~trevisan/notes/complexitynotes01.pdf#page=14), and Aspnes, [Notes on Computational Complexity Theory, §5.3.1](https://cs.yale.edu/homes/aspnes/classes/468/notes.pdf#page=52). How to reduce SAT to 3-SAT and recover a key from a decision procedure.
- Impagliazzo and Paturi, [On the Complexity of k-SAT](https://cseweb.ucsd.edu/~paturi/myPapers/pubs/ImpagliazzoPaturi_2001_jcss.pdf) (2001), and [ETH for problems beyond 3-SAT](https://cseweb.ucsd.edu/~russell/FGCA/lecture16.pdf). The Exponential Time Hypothesis and what a faster exponential algorithm would establish.

### Rank, repeated work and proof limits

The mathematical appendices for [Note 14](experiments/choices/PROOFS.md), [Note 15](experiments/repetition/PROOFS.md), [Note 16](experiments/interfaces/PROOFS.md) and [Note 17](experiments/safe-moves/PROOFS.md) give the assumptions, arguments and full study bibliographies.

- Nishimura, Ragde and Szeider, [Detecting Backdoor Sets with Respect to Horn and Binary Clauses](https://ac.tuwien.ac.at/files/pub/nishimura-ragde-szeider-2004.pdf), and Meesum et al., [Rank Vertex Cover as a Natural Problem for Algebraic Compression](https://arxiv.org/abs/1705.02822). Related measures for reducing a search to a tractable residual problem.
- Van Bremen et al., [Symmetric Component Caching for Model Counting on Combinatorial Instances](https://www.cs.toronto.edu/~meel/Papers/aaai21-bdsrm.pdf). Matching equivalent subproblems before reusing results.
- Szeider, [Homomorphisms of Conjunctive Normal Forms](https://ac.tuwien.ac.at/files/pub/szeider-2003.pdf), and Gogate and Dechter, [A Complete Anytime Algorithm for Treewidth](https://arxiv.org/abs/1207.4109). Clause maps and bounds on elimination width.
- Eén and Biere, [Effective Preprocessing in SAT Through Variable and Clause Elimination](https://www.cs.toronto.edu/~fbacchus/csc2512/Readings/EenBiere-SAT05.pdf), and [CadiBack](https://drops.dagstuhl.de/storage/00lipics/lipics-vol271-sat2023/LIPIcs.SAT.2023.3/LIPIcs.SAT.2023.3.pdf). Variable elimination and identifying bits fixed in every model.
- Pudlák, Scheder and Talebanfard, [Tighter Hard Instances for PPSZ](https://drops.dagstuhl.de/storage/00lipics/lipics-vol080-icalp2017/LIPIcs.ICALP.2017.85/LIPIcs.ICALP.2017.85.pdf), and Heule, Kiesl and Biere, [Strong Extension-Free Proof Systems](https://pubmed.ncbi.nlm.nih.gov/32226181/). Related examples of limited reasoning and other ways to certify reductions.

### Exception patterns and signed branching

The [Note 18 derivations](experiments/exception-choices/THEORY.md) address the cost of describing and recovering keys. [Note 19](experiments/overlapping/THEORY.md) studies what a solver loses when it sees only the parity summary.

- Sayir, [Binary Linear Codes over the Erasure Channel](https://kc-sigproc-dev.eng.cam.ac.uk/wp-content/uploads/sites/14/2025/03/cod1.pdf), pp. 7–8. A known set of erased positions makes linear decoding possible.
- Moore and Robson, [Hard Tiling Problems with Simple Tiles](https://arxiv.org/abs/math/0003039) (2001). The monotone one-in-three problem used in the fixed-pattern reduction.
- Heule and van Maaren, [Look-Ahead Based SAT Solvers](https://www.cs.cmu.edu/~mheule/publications/p01c05-lah.pdf), second edition of the Handbook of Satisfiability (2021), Chapter 5. Complementary literal weights inform the signed branching experiment.
- Feldman, Perkins and Vempala, [On the Complexity of Random Satisfiability Problems with Planted Solutions](https://arxiv.org/abs/1311.4821) (2018 revision). Background for the planted distribution. Note 19 studies a restricted observation model and accepts any valid key.

### Hidden groups, NAE rules and screening

The full bibliographies are in the appendices for [Note 20](experiments/concealed/THEORY.md#references), [Note 21](experiments/reductions/THEORY.md#sources-and-prior-work) and [Note 22](experiments/screening/THEORY.md#sources).

- Darmann and Döcker, [On a simple hard variant of Not-All-Equal 3-Sat](https://doi.org/10.1016/j.tcs.2020.02.010), [Theorem 2 in the preprint](https://arxiv.org/abs/1908.04198). The restricted NP-complete problem used to test what can remain after grouping.
- Lagniez, Lonca and Marquis, [Improving Model Counting by Leveraging Definability](https://ijcai.org/proceedings/2016/112). Recovering variables from a smaller set of coordinates.
- Stanley, [Enumerative Combinatorics, volume 1](https://www.ms.uky.edu/~sohum/putnam/enu_comb_stanley.pdf), §4.7. Counting walks with transfer matrices.
- Gaspers and Szeider, [Backdoors to Satisfaction](https://arxiv.org/abs/1110.6387), and Dreier, Ordyniak and Szeider, [SAT backdoors — Depth beats size](https://doi.org/10.1016/j.jcss.2024.103520). How fixing a set of variables can expose a tractable problem.
- Radicchi et al., [Defining and identifying communities in networks](https://arxiv.org/abs/cond-mat/0309488). Counting triangles around edges, the idea behind the support score.
- Aspvall, Plass and Tarjan, [A linear-time algorithm for testing the truth of certain quantified Boolean formulas](https://doi.org/10.1016/0020-0190(79)90002-4). The implication graph used for 2-SAT.
- Kane and Watanabe, [A short implicant of CNFs with relatively many satisfying assignments](https://eccc.weizmann.ac.il/report/2013/176/). Partial assignments that guarantee a formula holds.
- Selman, Kautz and Cohen, [Noise strategies for improving local search](https://cdn.aaai.org/AAAI/1994/AAAI94-051.pdf). Background for the random-walk comparison.

</details>

<a name="historical-letters"></a>

## 8. Historical letters of interest

- **Alan Turing to Max Newman, circa 1940.** Turing wrote, [“I am rather puzzled why you draw this distinction between proof finders and proof checkers.”](https://www.cs.virginia.edu/~evans/ctbook/Computability.pdf#page=12) A machine can try candidate proofs in order of length and check each one. If a proof exists, the search eventually finds it. The same idea gives the Lock Lab a brute-force solver that may still check all 2ⁿ keys. Whether 3-SAT can always be solved in polynomial time remains open. See the [King’s College archive](https://turingarchive.kings.cam.ac.uk/correspondence-amtd/amt-d-2) and [*Letters on Logic to Max Newman* in Oxford’s edition](https://academic.oup.com/book/42030/chapter-abstract/355743787) (pp. 212 and 215).
- **John Nash to the NSA, 1955.** Nash conjectured that for sufficiently complex encryption systems the average work of recovering a key could grow exponentially with its length. Read the [declassified NSA scans](https://www.nsa.gov/serve-from-netstorage/Portals/70/documents/news-features/press-room/press-releases/2012/nash-exhibit/nash_letters1.pdf) or Mike Rosulek’s transcription of the [January letters](https://web.engr.oregonstate.edu/~rosulekm/pubs/nash.pdf#page=2), [conjecture](https://web.engr.oregonstate.edu/~rosulekm/pubs/nash.pdf#page=4), [February letter](https://web.engr.oregonstate.edu/~rosulekm/pubs/nash.pdf#page=5) and [NSA replies](https://web.engr.oregonstate.edu/~rosulekm/pubs/nash.pdf#page=8).
- **Kurt Gödel to John von Neumann, March 20, 1956.** Gödel asked how quickly an optimal machine could decide whether a formula has a proof of a given length. Read the [English translation at Carnegie Mellon](https://www.cs.cmu.edu/~sutner/CDM/resources/GoedelvonNeumann.pdf) or the [German text and translation at Charles University](https://www.karlin.mff.cuni.cz/~krajicek/goedel-letter.pdf).

These letters anticipate related questions about computational effort. For the modern formulation and the role of NP-completeness, see [Stephen Cook’s problem description](https://www.claymath.org/wp-content/uploads/2022/06/pvsnp.pdf) and the [Clay Mathematics Institute overview](https://www.claymath.org/millennium/p-vs-np/).
