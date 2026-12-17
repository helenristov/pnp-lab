# LockLab

[Open the interactive lab](https://boolean-lock-lab.helen-ristov.chatgpt.site/) · [unified-256](benchmarks/unified-256/) · [Benchmarks](#2-solver-benchmark-results) · [Key insights](#3-breakthroughs-and-key-insights) · [22 papers and 2 benchmark reports](#4-research-papers-by-focus-area) · [Run the code](#6-code-to-reproduce-the-work) · [README archive](archive/)

## 1. Introduction to LockLab

**How many combinations can you rule out before you have to guess?** The [Boolean Lock Lab](https://boolean-lock-lab.helen-ristov.chatgpt.site/) turns 3-SAT into a puzzle with **12 dials, 4,096 possible combinations, 16 rules and one working key**. Try a combination, flip a dial and watch which rules change. Then follow the search step by step to see how a solver finds the key.

A dial is a Boolean variable. A rule is a clause containing three alternatives, called *literals*. At least one must hold. A key must pass every clause. Dials interact whenever they appear in the same rules.

$$
F(x)=\bigwedge_{j=1}^{m}(\ell_{j1}\lor\ell_{j2}\lor\ell_{j3}).
$$

For example, $x_1\lor\neg x_2\lor x_3$ fails only at `010` on those three dials. Whatever the other nine dials show, that one clause rejects $2^9=512$ combinations. Two clauses can reject some of the same combinations, so we cannot simply add up their counts.

Checking a proposed key takes at most $3m$ literal tests. Finding one requires choices that work across all the rules at once. The lab investigates whether the structure in those rules can make the search efficient, even when the right answer is **no key exists**.

**[unified-256](benchmarks/unified-256/) is LockLab’s complete solver for up to 256 Boolean dials.** At 250 variables it averaged **503 ms** per formula, compared with **2,203 ms** for MiniSat and **2,782 ms** for Glucose. All four configurations correctly decided all 999 formulas in that random SATLIB study. [See the benchmark and its limits](#2-solver-benchmark-results).

The [original Unified solver](benchmarks/unified/) showed how recognizing mathematical structure can save work. On 40 impossible parity locks, a single algebraic contradiction ruled out every key. Unified averaged **0.201 ms** on those locks, while the fastest external solver averaged **9.539 ms**. The [earlier comparison](benchmarks/unified/competition/) measured a different set of inputs. The new random problems show a second way to save time through better choices during search. **P versus NP remains open.**

**What changed in Notes 20–22?** We learned how to recover hidden groups of dials in two constructed families, then solve some of the rules between those groups. On one lock with **248,832 dials**, we found a partial key that leaves **960 groups free**. Every one of the $2^{960}$ ways to finish that key works. Finding a single key therefore takes **no guesses among those 960 groups** once the partial key is known. The hard question is how to find such a starting point, or prove that no key exists, on an arbitrary input.

[See the worked example](#one-lock-three-reductions) · [Compare the experimental methods](#checked-keys-in-notes-2022) · [Read the limits of the bound](#mathematical-results)

<a name="benchmark-results"></a>

## 2. Solver benchmark results

[Random SATLIB scaling](#unified-256-on-150250-variables) · [Pair testing and structured problems](#when-does-trying-two-dials-together-help) · [Dataset sources and timing tables](benchmarks/pair-testing/)

### unified-256 on 150–250 variables

**On all 200 impossible locks at 225 and 250 variables, [unified-256](benchmarks/unified-256/) recorded the fastest median CPU time of the four configurations.** At 250 variables, it used **65.5% less CPU time** than the original Unified policy on the same wider engine. MiniSat used **4.38×** as much time as unified-256 and Glucose used **5.53×**.

[Solver and study](benchmarks/unified-256/) · [Download the interactive scorecard](https://raw.githubusercontent.com/helenristov/pnp-lab/main/benchmarks/unified-256/LockLab-Scaling.html) · [Run the solver](#run-unified-256) · [Raw timings and keys](benchmarks/unified-256/results/timings.csv) · [Proof index](benchmarks/unified-256/results/proofs.csv)

### How much time did each solver use?

Each cell under a solver is **mean CPU milliseconds per formula**. For each solver, we took the median of its three runs on each formula, then averaged those medians. Lower times are better. The two speedup columns divide the other solver’s time by unified-256’s time on the same cases.

| Variables | Cases | Original policy¹ | unified-256 | MiniSat 2.2 | Glucose 4.2 | vs. MiniSat | vs. Glucose |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 150 | 200 | 18.44 | **11.07** | 11.99 | 23.08 | 1.08× | 2.09× |
| 175 | 200 | 53.09 | **28.84** | 38.09 | 85.35 | 1.32× | 2.96× |
| 200 | 199 | 161.90 | **73.16** | 137.05 | 312.17 | 1.87× | 4.27× |
| 225 | 200 | 459.01 | **186.99** | 555.22 | 1,016.29 | 2.97× | 5.43× |
| 250 | 200 | 1,458.54 | **503.45** | 2,202.77 | 2,781.78 | 4.38× | 5.53× |

¹ The original Unified executable supports up to 128 variables. We ran its search policy on the new 256-variable engine so both versions used the same data structures. The columns measure the effect of changing search policy with capacity held fixed.

**How often did it win?** At 150 variables, unified-256 used less CPU time overall than MiniSat but won only **95 of 200** individual comparisons. At 250 it beat MiniSat on **175 of 200** and Glucose on **192 of 200**. The speed advantage grew across these sizes. The last increase against Glucose, from 225 to 250, was small enough to be consistent with a plateau.

| 250-variable measure | Original policy | unified-256 | MiniSat 2.2 | Glucose 4.2 |
| --- | ---: | ---: | ---: | ---: |
| SAT mean, ms | 626.17 | **209.87** | 787.83 | 1,604.74 |
| UNSAT mean, ms | 2,290.90 | **797.04** | 3,617.70 | 3,958.82 |
| 95th percentile, ms | 3,438.82 | **1,191.18** | 6,745.25 | 5,904.72 |
| At most 1 second | 79 / 200 | **182 / 200** | 77 / 200 | 47 / 200 |
| Fastest of four | 20 / 200 | **155 / 200** | 20 / 200 | 5 / 200 |

The one-second threshold was applied after the runs finished. No call was stopped by a timeout. The [scorecard data](benchmarks/unified-256/results/scores.csv) also cover elapsed time and other thresholds. The [paired comparisons](benchmarks/unified-256/results/comparisons.csv) and [changes by size](benchmarks/unified-256/results/trends.csv) give 95% bootstrap intervals from 10,000 paired resamples within size and SAT/UNSAT groups.

### How Unified grew from 128 to 256 variables

Think of the key as a row of switches. The original code could store at most 128 positions in one integer. [The new code](benchmarks/unified-256/bits.hpp) uses four 64-bit words per set of dials.

| Word | Dial numbers |
| ---: | --- |
| 0 | 1–64 |
| 1 | 65–128 |
| 2 | 129–192 |
| 3 | 193–256 |

For dial $i$, the word index is $\lfloor(i-1)/64\rfloor$ and the bit index is $(i-1)\bmod 64$. Dial 129 is the first bit of word 2. Dial 256 is the last bit of word 3.

The [Python interface](benchmarks/unified-256/locklab.py) packs each clause into two four-word masks. One marks which dials appear. The other records the settings that would make every literal false. The [C++ solver](benchmarks/unified-256/locklab.cpp) uses the same four-word representation for partial keys, known dials, parity equations and links between dials. A rule involving dials 1, 129 and 256 is evaluated as one clause. The lock stays connected across all four words.

The [boundary tests](benchmarks/unified-256/tests.py) exercise every width from 1 to 256. Both policies also reproduced the earlier answers, keys and recorded search counts on 2,400 smaller formulas, for [4,800 matching comparisons](benchmarks/unified-256/results/regression.txt).

### Why the new policy saved time

Wider storage made the larger tests possible. Two changes to the search policy reduced the work.

1. **Rank dials using both signs.** A two-pass score adapted from [Note 19](experiments/overlapping/) follows how the other literals in a clause appear with the opposite sign elsewhere. This helps pick a dial whose setting may force more decisions. The [ranking equations](benchmarks/unified-256/#ranking-rule) specify the rule.
2. **Spend fewer trials before branching.** Both policies probe up to ten dials at the root. Below the root, unified-256 probes one promising dial per pass instead of up to four. It still considers both values and keeps both branches available whenever neither has been ruled out.

At 250 variables, [trial assignments fell](benchmarks/unified-256/results/work.csv) from 42,249,142 to 8,593,513 (**79.7% fewer**) and main search nodes fell from 4,374,218 to 2,599,776 (**40.6% fewer**). Neither version extracted a parity equation or signed link from these 999 formulas. This study measures the two search changes together. Their individual contributions remain to be measured at these sizes.

### Where the test data came from

We used every formula in ten [SATLIB archives from the University of British Columbia](https://www.cs.ubc.ca/~hoos/SATLIB/benchm.html). These are [uniform random 3-SAT problems near the phase transition](https://www.cs.ubc.ca/~hoos/SATLIB/Benchmarks/SAT/RND3SAT/descr.html), with roughly 4.3 clauses per variable. UF contains locks with a key. UUF contains impossible locks.

| Variables | Clauses | UF · SAT | UUF · UNSAT |
| ---: | ---: | ---: | ---: |
| 150 | 645 | 100 | 100 |
| 175 | 753 | 100 | 100 |
| 200 | 860 | 100 | 99 |
| 225 | 960 | 100 | 100 |
| 250 | 1,065 | 100 | 100 |
| **Total** | | **500** | **499** |

The catalog lists 100 UUF200 formulas. The [downloaded archive](benchmarks/unified-256/archives/uuf200-860.tar.gz) contains only indices 01–99. We used all **999 distinct formulas** and preserved their clause and literal order. The [manifest](benchmarks/unified-256/results/manifest.csv) identifies each input and its hashes.

**Correctness.** All four configurations answered all 999 formulas correctly in each of three rounds, giving **11,988 completed calls**. We checked all 6,000 returned keys against the original clauses. In a separate untimed run, we generated a branching proof for each of the 499 UNSAT formulas. An [independent checker](benchmarks/unified-256/proof_check.cpp) replayed both choices at every split and verified all 5,497,208 conflict leaves. [Proof files](benchmarks/unified-256/results/unsat.zip) · [Verification log](benchmarks/unified-256/results/proofs.txt)

**Scope.** The four solvers ran in randomized order on the same pinned CPU core for each formula and round. Nine such groups could run in parallel on [one host](benchmarks/unified-256/results/system.json). Timings include input conversion, initialization, search and key extraction. They exclude file loading, compilation and independent verification. The solver’s own mean time grew **45.5×** from 150 to 250 variables. These results show a relative advantage on this family. They establish no polynomial worst-case bound for general 3-SAT.

[Earlier ten-solver comparison on 2,160 locks](benchmarks/unified/competition/) · [Previous benchmark report](https://github.com/helenristov/pnp-lab/blob/9b9df7edc9ac8ef5dff26697c79ca6541a21b6eb/README.md#2-solver-benchmark-results) · [Separate results from Notes 18–22](#new-experimental-results-from-notes-18-and-19)

### When does trying two dials together help?

If setting two dials together forces a contradiction, every key containing that pair fails. Checking pairs up front takes time. **On AIM, pair testing raised completion from 57/72 to 71/72. On 40 generated graph-coloring problems it took 13.4 times as long as the same solver without that extra test.** The experimental variant and its matched control share the same search policy. The published unified-256 uses a different policy and has no pair pass.

[Note 23 · Pair testing](benchmarks/pair-testing/Note-23.md) · [Note 24 · Automatic selection](benchmarks/pair-testing/Note-24.md) · [Dataset guide and CPU timings](benchmarks/pair-testing/)

| Cases completed in all three rounds | unified-256 | Pair control | Pair testing | MiniSat 2.2 | Glucose 4.2 |
|---|---:|---:|---:|---:|---:|
| Note 23 · AIM | 57/72 | 57/72 | **71/72** | 72/72 | 72/72 |
| Note 23 · Random 200, sparse random and generated graphs | 120/120 | 120/120 | 120/120 | 120/120 | 120/120 |
| Note 24 · Flat graph coloring | 1,199/1,199 | 1,199/1,199 | 1,199/1,199 | 1,199/1,199 | 1,199/1,199 |
| Note 24 · DUBOIS and PRET | 20/20 | 20/20 | 20/20 | 20/20 | 20/20 |
| Note 24 · Pigeonhole | 3/5 | 2/5 | 2/5 | 4/5 | 5/5 |
| Note 24 · McKay graphs | 200/200 | 200/200 | 200/200 | 200/200 | 200/200 |

**How to read the table.** Each call had one CPU second. Every returned answer agreed with the reference. A timeout leaves that run unresolved. An earlier ten-second AIM benchmark gave unified-256 **58/72**. In a separate ten-second follow-up the pair variant still completed **71/72**, missing `aim-200-1_6-no-3` in all three rounds. The smaller AIM instances informed the pilot, so the AIM comparison is retrospective.

**What the datasets test**

- **Random 3-SAT.** Each clause tests three dials. The 40 UF/UUF cases in Note 23 come from the earlier SATLIB sample with 860 clauses for 200 dials. LockLab also generated 40 sparse formulas with just 400 clauses for 200 dials. All 40 sparse formulas had a key.
- **AIM.** This SATLIB generator creates single-key and impossible locks separately. Even at the same 200 dials and 400 written clauses as our sparse sample, an AIM lock can have no key. The ratio of clauses to dials alone cannot tell us whether pair testing will pay off.
- **Graph coloring.** Give each region of a map one of three colors so neighboring regions differ. LockLab uses three Boolean dials per region. It tested 40 generated graphs and 200 graphs from Brendan McKay’s collection. The 1,199 Flat formulas came pre-encoded from SATLIB. The [worked example](benchmarks/pair-testing/#graph-coloring) explains the clauses.
- **Other impossible locks.** DUBOIS contains generated contradictions. PRET encodes impossible two-coloring problems. Pigeonhole asks whether more pigeons than holes can fit without sharing. Unified-256 timed out on the two largest pigeonhole cases.

**Why measure time as well as decisions?** Pair testing settled all 166 impossible McKay graphs before ordinary search. Across all 200 graphs, including the 34 solvable ones, average CPU time rose from **0.706 to 0.872 ms**. The next test is whether automatic selection saves time on unfamiliar problems after charging for the selection itself. Neither study establishes a general speed advantage or a polynomial bound.

## 3. Breakthroughs and key insights

### A. Mathematical structure

**From a single turn to a whole key.** [Notes 1–2](experiments/algebraic/) start with the idea of labeling each dial so that all ones opens the lock. If $m_i$ records whether to flip a label, the original key must satisfy $x_i=1\oplus m_i$. Choosing the right labels already requires finding a key. On two 12-dial examples with the same unique solution, looking at three dials at a time solved one and stalled on the other. Looking at four solved both.

[Note 3](experiments/safe-dial/), [Note 4](experiments/safe-groups/) and [Note 5](experiments/hidden-links/) ask what can be learned from a trial, a group or a chain of implications. If every solution makes $x_i$ and $x_j$ opposite, replacing $x_j$ by $1\oplus x_i$ removes a choice without losing any keys. The later work asks whether we can discover enough of these relationships to solve a whole lock.

**Sometimes it is easier to construct the entire key.** [Notes 14](experiments/choices/PROOFS.md), [15](experiments/repetition/PROOFS.md) and [16](experiments/interfaces/PROOFS.md) compare branching on independent bits, reusing tables and changing several groups together. A grid can force the first method to use linearly many bits while a small table still captures how a block meets its neighbors. [Note 17](experiments/safe-moves/PROOFS.md) proposes a family where linear algebra recovers the unique key in polynomial time, yet certifying even a small substitution in the specified resolution system requires exponential proof length. The restriction to that proof system is essential.

**Seven unfixed dials account for all 50 keys.** In [one 128-dial lock](experiments/exception-choices/results/lock128.cnf), all 50 keys agree on 121 dials. Substituting those values satisfies 541 of the 545 clauses. Four remaining rules divide the other dials into two constrained triples and one independent dial.

| Group | What the rules say | Valid settings |
| --- | --- | ---: |
| Dials 39, 49 and 66 | If 66 is 1, both neighbors must be 0. Otherwise they are free. | 4 + 1 |
| Dials 31, 76 and 98 | If 31 is 1, both neighbors must be 1. Otherwise they are free. | 4 + 1 |
| Dial 63 | Either setting works. | 2 |

$$
(4+1)(4+1)\cdot2=50\quad\text{working keys}.
$$

Each key has **210–222 parity exceptions**. The [clause counts](experiments/overlapping/results/example.json) separate 176 rows that are always exceptional from 81 whose parity varies with the seven dials. Of those 81, 77 depend on one dial and four depend on two.

An exception means an even number of true literals. A clause with two true literals passes, while a clause with zero fails. For row 196, once dial 11 is zero, `00` on dials 39 and 66 passes and `11` fails. Both produce the same exception bit.

**What parity loses.** Let $A$ record which variables occur in each clause, and let $b_j$ be one XOR the parity of its negations. Over the binary field the exception vector is

$$
e(x)=Ax\oplus b.
$$

Changing two signs in a clause preserves $A$ and $b$ but can change which assignments work. [Note 19](experiments/overlapping/THEORY.md) tests three versions of a 256-dial lock. Four choices control **792 varying exception rows** in the opening version.

| Version | What the signed clauses require | Valid keys |
| --- | --- | ---: |
| Original | Two long cycles and two short cycles can each take either setting. | **16** |
| One additional implication | The first long cycle being 1 forces the second to 1. | **12** |
| Contradictory pins | The first must be 1 and the second must be 0. | **0** |

Eight sets of variants gave these same counts at 256 dials. In the broader [constructed test](experiments/overlapping/results/stress.csv), a separate exhaustive checker verified 48 original locks, 48 with binding implications and 48 impossible versions. These are separate from the 144 random inputs in the search comparison. All three versions in a set had identical parity equations. A solver seeing only that summary cannot even distinguish solvable from impossible. The original signed clauses contain information it needs. The [draft proof](experiments/overlapping/THEORY.md) also gives an exponential lower bound on the size of candidate lists for algorithms limited to this summary. It places no such limit on solvers that read the full input.

[All 128 settings](experiments/exception-choices/results/lock128.csv) · [Row-by-row map](experiments/overlapping/results/example-map.csv) · [Cycle controls](experiments/overlapping/results/paired.csv) · [Binding and impossible variants](experiments/overlapping/results/stress.csv)

**Can we recover groups when counts hide them?** [Note 20](experiments/concealed/) removes the frequency clue in Note 19. A detector uses the signs of individual literals and a known 81-dial pattern to propose groups, then checks which dials must agree or disagree. In one [209,952-dial example](experiments/concealed/results/runs.csv), 5,598,720 clauses reduce to **six independent choices and 64 keys**. A different signing with the same parity summary leaves **64 independent choices**. Both results rely on constructed structure.

**Do the groups solve the lock?** One [2,187-dial input](experiments/concealed/results/residual.csv) reduced to 27 groups and still returned `OPEN`. [Note 21](experiments/reductions/) recovered a ring order and counted the ways to close it using 216 states. The result was **exactly 648 keys**. On a smaller ring, changing how the ends connect gave 0, 0 and 294 keys. The connections between groups can decide whether the lock opens.

<a name="one-lock-three-reductions"></a>

#### One lock, three reductions

Follow the same `weave-32` example from its [original signed clauses](experiments/reductions/results/lifts.csv) to a [partial key](experiments/screening/results/free-960.txt). A star means that either bit works, independently of every other star.

| Step | What remains | What we know |
| --- | --- | --- |
| Recover signed copies | 248,832 dials → 3,072 groups of 81 | Each dial follows its group bit or its complement. The 6,635,520 clauses reduce to 4,096 distinct NAE rules. |
| Solve between groups | 32 local systems, four settings each | Note 21 tested 128 local settings and 1,017 pairs, made 32 repairs and checked a full key. Finding the groups also took 113,232 local search nodes. A separate certificate accounts for at least $6^{32}$ keys. |
| Leave choices open | 2,112 fixed group values and 960 stars | Note 22 exhibits a partial key for which every rule already has both a 0 and a 1. In a rule like `(*, 1, 0)` the star can never spoil it. |

With the other groups held at their specified values, **every one of the $2^{960}$ completions works**. Each group’s 81 dials must move together with the indicated signs. The [check against the original lock](experiments/screening/results/lift.txt) found 3,317,760 clauses true by substitution alone and 3,317,760 more with a fixed true literal. These 2,112 chosen values need not be common to all keys.

Let $h$ be the number of 96-group rings. A [larger set of compatible choices](experiments/screening/THEORY.md) gives the stronger lower bound

$$
\#\mathrm{keys}\ \ge\ 2^{29h}3^{2h}=2^{928}3^{64}\qquad(h=32).
$$

The distinction matters. The 648 count on the ring is exact. Here we know how to generate many keys and have no exact total.

### B. Solver improvements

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

<a name="new-experimental-results-from-notes-18-and-19"></a>

#### Signed branching in Notes 18 and 19

The signed search ranks a dial by tracing where its neighbors occur with the opposite sign. The original search uses weighted occurrence counts. Both propagate forced settings and have the same $n^2$ discovery-node cap per formula. LockLab generated two separate random 3-SAT samples for these experiments, each with about 4.26 clauses per variable. The [328 earlier formulas](experiments/overlapping/instances.py) reproduce the Note 17 trials. The [144 new formulas](experiments/overlapping/study.py) include 24 at each of 96, 128, 160, 192, 224 and 256 dials, for a total of 82 solvable and 62 impossible locks. Neither sample enters the ten-solver ranking. A **decision** needs one key or a proof that none exists. A **complete cover** must account for all possible keys, including branches where later checks may reject every setting.

| Task | Count rule | Signed rule | Additional completions | Total nodes, count → signed |
| --- | ---: | ---: | ---: | ---: |
| Complete cover, 328 earlier locks | 300 | **321** | +21 | 2,024,262 → 1,192,803 |
| Complete cover, 144 new locks | 84 | **128** | +44 | 3,760,396 → 2,244,800 |
| Decision, same 144 new locks | 110 | **141** | +31 | 2,635,641 → 1,236,467 |

On the new locks the signed decision search finished **97.9%** within budget, returning 81 keys and 60 checked refutations. A larger follow-up found one more key and proved two locks impossible. Those three stay outside the original score. The signed method retained every completion of the count rule on these panels and used **53.1% fewer decision nodes** on the new set.

A separate [larger diagnostic search](experiments/exception-choices/results/census.csv) classified all 328 earlier cases, including nine previously open locks that proved impossible.

**What helped?** Averaging away the neighbors’ signs while keeping the same three scoring passes completed 94 covers. Keeping the signs completed 128. On the 84 locks both the original and signed rules covered, median paired discovery speedups were 1.61× and 1.66× in two runs. Those times exclude proof replay and checking the remaining settings. The signed rule has **no head-to-head ranking against Unified or the external solvers**.

[Full counts](experiments/overlapping/results/summary.csv) · [By size](experiments/overlapping/results/by-size.csv) · [Matched control](experiments/overlapping/results/controls.csv) · [Timing protocol](experiments/overlapping/timing.py) · [Timing results](experiments/overlapping/results/paired-times.csv) · [Follow-up](experiments/overlapping/results/followup.csv)

<a name="checked-keys-in-notes-2022"></a>

#### How often did the new methods find a key?

Notes 20–22 use **separate, synthetic tests**. Note 20 hides groups in signed 3-SAT formulas. Notes 21 and 22 also test the smaller problems that remain after grouping. Each rule on these groups requires **at least one 0 and at least one 1** among three values. This is the *not-all-equal* (NAE) condition.

On **120 fresh altered problems**, Note 22 found **120 checked keys**, up from **92** with Note 21. The median size of the largest system passed to local algebra fell from **288 groups to 12**. In the same test, a random walk also found all 120 keys.

| Group problems in the [Note 22 comparison](experiments/screening/results/audit.txt) | Inputs | Note 21 | Note 22 | [Random walk](experiments/screening/results/walk.csv) |
| --- | ---: | ---: | ---: | ---: |
| [Earlier cases used in development](experiments/screening/results/prior.csv) | 120 | 89 | 120 | 120 |
| [Fresh seeds, same construction](experiments/screening/results/new.csv) | 120 | 92 | 120 | 120 |
| [Increasing fractions of changed rules](experiments/screening/results/density.csv) | 120 | 19 | 90 | 120 |
| [Earlier small random controls](experiments/screening/results/small.csv) | 144 | 0 | 17 | 144 |
| [Large random controls](experiments/screening/results/large.csv) | 30 | 0 | 0 | 30 |
| **Checked keys across these panels** | **534** | **200** | **347** | **534** |

[LockLab generated the panels](experiments/screening/panels.py). The fresh cases use 768 or 3,072 groups with six levels of changes. The density experiment swaps equal-valued occurrences, preserving a known solution that the search never sees. **All 534 problems are solvable.** The table measures how often each method returned a valid key. It cannot assess rejection of impossible locks or rank running times. These cases are separate from both timed Unified comparisons.

**Where the improvement stopped.** At change rates of $1/32$, $1/16$ and $1/8$, Note 22 found all 30 keys at each rate. At $1/4$ it found **0 of 30**. Each of the six attempted reductions per input left too many disjoint triples for the configured search budget. [Disjoint triples certify this for all 180 attempts](experiments/screening/results/packing.csv). A better choice within the same cover budget cannot finish those reductions.

<a name="why-focus-on-41-locks"></a>

#### How far can one safe move take us?

[Notes 6–8](experiments/conditional-repairs/) separate three questions. Can a solver commit to one value, can it repair any solution that used the other value, and how much search remains? On [41 selected locks](experiments/proof-gaps/results/41-Lock-Keys.csv) the solver proved a safe first move every time. Repairs alone finished 22. Trying pairs of settings found the remaining 19 keys.

[Notes 9–12](experiments/one-dial/) ask how many other dials a repair must read and how to discover it. A revised search proved a turn on 130 earlier misses, then missed five eligible cases in a fresh sample. A second split choice recovered those five. [The follow-up](experiments/depth/) proved a turn on all 89 eligible cases in another 100 locks. These counts measure **one certified move**. Completing the lock can require more work.

<a name="mathematical-results"></a>

### C. Establishing bounds for P = NP

Let $N$ denote the encoded input length and $r$ the number of binary choices a correct reduction still needs to search. Suppose discovery takes polynomial time $p(N)$ and testing a choice, including recovering and checking a key, takes polynomial time $v(N)$. Then

$$
T(N)\le p(N)+2^r v(N).
$$

A fixed constant $c$ with the following guarantee for **every input** would suffice.

$$
r\le c\log_2N
\quad\Longrightarrow\quad
2^r\le N^c
\quad\Longrightarrow\quad
T(N)\le p(N)+N^c v(N).
$$

| Result | Exact scope |
| --- | --- |
| [Reading bound, Note 9](papers/Safe-Turn-Bounds.pdf#page=5) | For $n=5k+1$, the minimum worst-case reading count is $R(n)=2k=2(n-1)/5$ for the specified conditional flip on that family. |
| [Depth, Note 12](experiments/depth/proofs.md) | On the chain, the original proof depth is $k$ and the best split-and-propagate depth is $1+\lceil\log_2 k\rceil$. Other families require linear depth under these rules. |
| [Rank, Note 14](experiments/choices/PROOFS.md) | For the specified cover problem, the greedy rank is between the optimum $\kappa$ and $3\kappa$. A grid family forces linear rank. |
| [Cost of certification, Notes 17–19](experiments/overlapping/THEORY.md) | The proposed construction separates global recovery from certifying small substitutions by ordinary resolution. In Note 19 the substitution affects 1 through $\lfloor n/16\rfloor$ variables. The proof restriction matters. |
| [Logarithmic choices, Note 19](experiments/overlapping/THEORY.md) | On a promised family, degree counts identify a core. Linear algebra fixes it. Each implication cycle then needs one bit, leaving $k=\Theta(\log n)$ choices and a polynomial search. The degree gap and core uniqueness are assumptions about this family. |
| [Hidden groups, Note 20](experiments/concealed/THEORY.md) | One constructed family retains logarithmically many independent choices after the frequency clue disappears. With different links, the problem between groups can still encode NP-complete NAE-3-SAT. |
| [Independent groups, Note 22](experiments/screening/THEORY.md) | On the unedited family with $g=96h$ groups, the proposed sharp maximum number of groups we can leave independently free while fixing the rest is $D(F_h)=30h=5g/16$. Those free groups need no search. |

#### What must stay small through successive reductions?

**Combining lists of local choices.** In [Note 21](experiments/reductions/THEORY.md), let $a$ be the largest number of local bits enumerated, $b$ the largest list length and $\tau$ the fewest components whose removal leaves compatible binary partitions. The remaining tables either allow every pair or impose a consistent same-side or opposite-side rule. The proposed procedure identifies at most $3\tau$ components to try explicitly, giving

$$
T_{\mathrm{lists}}(N)\le \mathrm{poly}(N)\left(2^a+b^2+b^{3\tau}\right).
$$

This is polynomial when $a=O(\log N)$, $b$ is polynomial and $\tau\log_2\max(2,b)=O(\log N)$. It searches the **listed** choices. A proof that no listed choices fit may leave other keys unexamined.

**Screening before elimination.** In [Note 22](experiments/screening/THEORY.md), $d$ counts the most free coordinates over the three-element field tried in a local system after fixing a common shift. A *cover* is a set of variables meeting every remaining triple in one component. Let $q$ be the largest cover used. For one fixed substitution, without the implementation’s cutoff, the proposed bound is

$$
T_{\mathrm{restricted}}(N)\le \mathrm{poly}(N)\left(3^d+2^q\right).
$$

The terms add because the method fixes a local substitution before solving the remaining rules. For $k$ swaps of occurrences in the clean construction, with no row reused and with degree four and pair uniqueness preserved, at most $20k$ row selections change. Each local system has at most $\max(12,504k)$ groups. The draft argument gives $d=O(1+k)$ and either a conflict or $q=O(k)$ for the first, unrotated substitution. Thus $k=O(\log N)$ gives polynomial work **on that restriction**. A conflict can rule out that substitution alone.

**Where a universal bound breaks.** An [explicit solvable family](experiments/screening/THEORY.md#an-explicit-infinite-family-that-the-screen-misses) with $g=3L$ groups, $L\ge17$, gives every rule a score of zero. Any cover needs at least $L=g/3$ variables. The linear lower bound rules out a universal logarithmic cover for this screen. A different approach could still solve these inputs efficiently.

**What remains open.** Can we find a family of substitutions in polynomial time that keeps at least one key whenever a key exists, while bounding the total work across all substitutions? For an impossible lock, we must also show that the alternatives exhaust every possibility. [Note 18](experiments/exception-choices/THEORY.md) shows why merely predicting the parity exceptions is insufficient. Even a known pattern can leave an NP-complete recovery problem.

### Why 3-SAT is NP-complete

A proposed assignment can be checked in polynomial time, so 3-SAT is in NP. The Cook–Levin theorem reduces every problem in NP to SAT. Auxiliary variables convert SAT into 3-SAT with polynomial growth while preserving satisfiability. A deterministic polynomial-time procedure for general 3-SAT would therefore prove **P = NP**. Faster timings on a benchmark or a lower bound for one proof system do not settle that question. [Worked reduction](https://github.com/helenristov/pnp-lab/blob/48ae1fcb05aeca8dc579ecc6b17f02b893625eef/README.md#why-3-sat-is-np-complete)

<a name="research-papers"></a>

## 4. Research papers by focus area

Notes 1–22 are exploratory research drafts. Notes 23 and 24 report benchmark results. The mathematical arguments in the later notes still need independent review. Each paper appears once under its main question. The study links lead to code, data and derivations.

### A. Mathematical structure

| Paper | Question and supporting work |
| --- | --- |
| [01 · All-ones orientation](papers/All-Ones-Orientation.pdf) | [Can relabeling the dials reveal a key?](experiments/algebraic/) |
| [02 · Algebraic lock](papers/Algebraic-Lock.pdf) | [What can low-degree polynomial equations recover?](experiments/algebraic/) |
| [04 · Safe groups](papers/Safe-Groups.pdf) | [Can a group satisfy every rule it touches?](experiments/safe-groups/) |
| [05 · Hidden links](papers/Hidden-Links.pdf) | [How can probes recover equalities across clauses?](experiments/hidden-links/) |
| [16 · Coordinated reductions](papers/LockLab-Coordinated-Reductions.pdf) | [When do joint substitutions expose small tables?](experiments/interfaces/) |
| **[18 · Many exceptions, few choices?](papers/LockLab-Exception-Choices.pdf)** | [Seven unfixed dials, 50 keys and the cost of recovering a key from a pattern](experiments/exception-choices/) |
| **[19 · What parity leaves out](papers/LockLab-Overlapping.pdf)** | [Overlapping exceptions, identical equations with different keys and signed branching](experiments/overlapping/) |
| **[20 · Finding hidden groups of dials](papers/LockLab-Concealed.pdf)** | [How can we recover linked dials when all their occurrence counts match?](experiments/concealed/) |
| **[21 · What survives between groups?](papers/LockLab-Reductions.pdf)** | [Can we count keys on rings or combine local choices without trying every tuple?](experiments/reductions/) |

### B. Solver improvements

| Paper | Question and supporting work |
| --- | --- |
| [03 · One safe dial](papers/One-Safe-Dial.pdf) | [Which trial assignments expose tractable structure?](experiments/safe-dial/) |
| [06 · Finding safe choices](papers/Branch-Repair.pdf) | [Can a solver certify that it can discard a branch?](experiments/branch-repair/) |
| [07 · Where the 41 locks stalled](papers/Examining-41-Locks.pdf) | [Why can one safe move leave work unfinished?](experiments/proof-gaps/) |
| [08 · One safe turn](papers/One-Safe-Turn.pdf) | [Can a repair depend on a few other dials?](experiments/conditional-repairs/) |
| [11 · The 130 missed repairs](papers/The-130-Missed-Repairs.pdf) | [Which proof strategies recover missed turns?](experiments/one-dial/) |
| **[13 · LockLab Unified](papers/LockLab-Unified.pdf)** | [How do algebra, proofs and complete search work together?](benchmarks/unified/) |
| [15 · Repeated subproblems](papers/LockLab-Repeated-Subproblems.pdf) | [When does recognizing a repeated problem repay its cost?](experiments/repetition/) |
| **[22 · Which equations should wait?](papers/LockLab-Screening.pdf)** | [How does selecting triples before elimination change the remaining work?](experiments/screening/) |
| [23 · When does pair testing pay?](benchmarks/pair-testing/Note-23.md) | [Which cases did the pair pass recover, and what did it cost?](benchmarks/pair-testing/23-scores.csv) |
| [24 · Automatic selection](benchmarks/pair-testing/Note-24.md) | [Do equal-size graphs benefit equally from pair testing?](benchmarks/pair-testing/24-graphs-scores.csv) |

### C. Bounds and proof complexity

| Paper | Question and supporting work |
| --- | --- |
| [09 · Safe-turn bounds](papers/Safe-Turn-Bounds.pdf) | [How many readings are necessary in the worst case?](experiments/safe-turns/) |
| [10 · Compact repairs](papers/Compact-Repairs.pdf) | [Can finding a short repair encode the original problem?](experiments/compact-repairs/) |
| [12 · How deep is a safe turn?](papers/Safe-Turn-Depth.pdf) | [How far must split-and-propagate proofs go?](experiments/depth/) |
| [14 · Logarithmic choices](papers/LockLab-Logarithmic-Choices.pdf) | [Can rank bound the decisions needed to reduce a formula to 2-SAT?](experiments/choices/) |
| [17 · A key before a safe turn](papers/LockLab-Safe-Moves.pdf) | [Can global recovery cost less than certifying a local change?](experiments/safe-moves/) |

#### Full study packages and proofs

Each folder below contains the paper, source, inputs or generators, keys, proof files, raw logs, results and a checksum manifest. Use the Markdown proofs on GitHub. To use an offline index, save the HTML and open it in a browser. The Note 22 index lets you flip all 960 free groups.

| Study | Browse the files | Mathematical appendix | Offline index | Original ZIP |
| --- | --- | --- | --- | --- |
| 20 · Hidden groups | [Files](experiments/concealed/) | [Proofs](experiments/concealed/THEORY.md) | [HTML](experiments/concealed/Proofs.html) | [Part 1](downloads/LockLab-Concealed.zip.001) · [2](downloads/LockLab-Concealed.zip.002) · [3](downloads/LockLab-Concealed.zip.003) |
| 21 · Rules between groups | [Files](experiments/reductions/) | [Proofs](experiments/reductions/THEORY.md) | [HTML](experiments/reductions/LockLab-Reductions-Proofs.html) | [ZIP](downloads/LockLab-Reductions.zip) |
| 22 · Screening equations | [Files](experiments/screening/) | [Proofs](experiments/screening/THEORY.md) | [Interactive HTML](experiments/screening/LockLab-Screening-Proofs.html) | [ZIP](downloads/LockLab-Screening.zip) |

[Join the three parts of Note 20](#study-packages) · [Note 18 appendix](experiments/exception-choices/THEORY.md) · [Note 19 appendix](experiments/overlapping/THEORY.md) · [Research synopsis](SYNOPSIS.md) · [Archived editions](archive/)

<a name="how-unified-works"></a>

## 5. How LockLab’s frontier solver works

**[unified-256](benchmarks/unified-256/) runs LockLab’s own [C++ search engine](benchmarks/unified-256/locklab.cpp) through a [Python interface](benchmarks/unified-256/locklab.py).** It accepts 1–256 Boolean variables and up to 100,000 clauses, each with at most three distinct variable IDs. MiniSat and Glucose run independently for comparison. The [original 128-variable version](benchmarks/unified/) remains available for earlier studies.

1. **Read the rules together.** Four clauses can jointly forbid all four assignments of one parity, proving an XOR equation. Two clauses differing only in the sign of a padding literal can imply a shorter clause. Short clauses can then prove two dials agree or disagree.
2. **Feed deductions back into the search.** Gaussian elimination and unit propagation share assignments. A row $0=1$ ends the branch. A row with only one unknown fixes a dial, which can force more clauses.
3. **Choose a dial and try both values.** The [signed ranking rule](benchmarks/unified-256/#ranking-rule) changes the order of exploration. At the root the solver probes up to ten dials per pass. Below the root it probes one. If a trial fails, its opposite is forced. A consequence shared by both branches holds before the split. The solver keeps any verified key found during a trial.
4. **Prove safe commitments.** A target $t$ is safe if $\mathrm{SAT}(F)\Rightarrow\mathrm{SAT}(F\land t)$. A repair gives a way to transform a solution on the discarded side into one on the retained side. Unified caps speculative repair checks at 32 per problem.
5. **Finish the decision.** When a proposed repair cannot be justified, both branches remain available. Search continues until a key passes every original clause or every alternative has been ruled out. This fallback can take exponential time.

**A five-dial example.** The [impossible lock](benchmarks/unified/examples/impossible.cnf) implies

$$
x_1\oplus x_2\oplus x_3=0,\qquad
x_1\oplus x_2\oplus x_4=1.
$$

Adding modulo two cancels the shared dials, leaving $x_3\oplus x_4=1$. Dials 3 and 4 must differ. Other clauses force $x_3=x_5=x_4$. No key satisfies both conclusions. [Changing one link](benchmarks/unified/examples/possible.cnf) leaves four keys.

### What the experimental frontier adds

[Note 18’s frontier search](experiments/exception-choices/frontier.cpp) and [Note 19’s signed search](experiments/overlapping/branches.cpp) are separate implementations. Their cover mode keeps both sides of a split, closes contradictions and stops a surviving branch with at most $\lfloor\log_2N\rfloor$ free dials. A finished tree with at most $n^2$ nodes leaves at most $n^2N$ candidate settings across its pieces. If it exceeds the budget, the answer is `OPEN`.

Note 19 assigns a literal a starting weight of $1+8c_2+c_3$, where $c_2$ and $c_3$ count its open binary and ternary clauses. Two more passes follow neighbors’ opposite signs. The search chooses the dial with the largest product of its positive and negative scores. This only changes the order of search. The clauses and checked proofs determine which branches can close.

**Two uses of parity matter here.** Unified extracts equations logically implied by sets of clauses. The experimental shortcut asks whether all clauses can simultaneously have an odd number of true literals. A valid key can violate that stronger condition. Failure of that shortcut alone must leave the input open.

[unified-256 ranking rule](benchmarks/unified-256/#ranking-rule) · [Original Unified decision rules](benchmarks/unified/#decision-rules) · [Signed score equations](experiments/overlapping/THEORY.md) · [Independent tree checker](experiments/overlapping/check.cpp)

#### From signed clauses to a checked key in Notes 20–22

1. **Find copies and complements.** [Note 20](experiments/concealed/discover.py) checks candidate groups against the signed clauses. A proved relation $x_v=z_i\oplus\sigma_v$ replaces dial $v$ with group bit $z_i$ or its complement. A pair of complementary clauses on three groups requires both values to appear.
2. **Read the rules between groups.** [Note 21](experiments/reductions/method.py) checks for a ring it can count exactly. On other examples it assembles compatible choices from smaller systems. An exact count of zero on a verified ring proves `UNSAT`. Failing to find compatible choices in a partial list leaves the input `OPEN`.
3. **Select equations before elimination.** [Note 22](experiments/screening/screen.py) joins two groups when they share a triple. A pair earns one point if both groups also share a neighbor besides the third member. A triple joins the first local systems if at least two of its three pairs score. Every deferred rule stays in the problem.
4. **Keep one color flexible.** The procedure solves local equations modulo three and checks that each selected triple received three different colors. It makes two colors take opposite Boolean values, leaving the third flexible. A failed coloring sends those rows back to the remaining problem.
5. **Check the remaining triples.** The [completion routine](experiments/screening/residual.py) uses parity, removes rows with a private variable and tries matching. For a remaining component it tries assignments to a cover. With one value fixed in every triple, the leftover conditions have at most two literals each, so a 2-SAT algorithm can finish. The [screened solver](experiments/screening/solve.py) checks a key against every input rule and returns `SAT` or `OPEN`. It cannot establish `UNSAT`.

**What did the score detect?** On the fresh panel it deferred 4,925 of 5,000 changed rows (98.5%) and 65,950 unchanged rows. Only **6.95%** of deferred rows had actually changed. The score helps choose which equations to solve together. It would be a poor way to label individual equations as unreliable.

<a name="reproduce-the-work"></a>

## 6. Code to reproduce the work

Run these commands from a terminal with Python 3.12 and assertions enabled. The examples and saved-result checks use the standard library. No external solver packages are needed for them.

```sh
git clone https://github.com/helenristov/pnp-lab.git
cd pnp-lab
python -B demo.py 18
python -B demo.py 19
python -B verify.py
```

Note 18 checks all 128 settings of the seven unfixed dials and finds 50 keys. Note 19 compares the 16-, 12- and zero-key cases. On the last one the decoder says `OPEN`. A separate checked proof establishes zero keys. The root `demo.py` and `verify.py` cover Notes 1–19. Run `python -B demo.py` without a number for those 19 examples.

**Try Notes 20–22 with the Python standard library.** From the repository root, these commands check the small hidden-group construction, count the ring’s keys and verify the 960 free groups. The last two compare a repaired example with a solvable case the screen misses.

```sh
(cd experiments/concealed && python -B mini.py)
(cd experiments/reductions && python -B replay.py --quick && python -B method.py results/bridge/old-cycle-27.nae)
(cd experiments/screening && python -B replay.py --quick)
(cd experiments/screening && python -B solve.py results/earlier-miss.nae)
(cd experiments/screening && python -B solve.py results/no-support.nae)
```

Expect 4, 2, 2 and 0 keys for the four completed templates in Note 20, 648 on the ring, and then `SAT` and `OPEN` on the final two problems. To test the interactive proof page with Node.js, run `(cd experiments/screening && node test-demo.cjs)`.

<a name="run-unified-256"></a>

### Check the benchmark tables for Notes 23 and 24

From the repository root, recalculate the scores from [three rounds of CPU timings](benchmarks/pair-testing/). This standard-library check covers 25,968 calls. It checks the arithmetic without running the solvers.

```sh
python -B benchmarks/pair-testing/check.py
```

### Run unified-256

From the repository root on Linux or WSL, use Python 3.12 and a C++17 compiler with unsigned 128-bit arithmetic. The first command runs a 256-dial example that crosses all four words. The second replays the 499 saved UNSAT proofs. Both run independently of external SAT packages.

```sh
./benchmarks/unified-256/unified-256 benchmarks/unified-256/examples/cross256.cnf --trace
python -B benchmarks/unified-256/certify.py
```

**Check the saved results or time a fresh comparison.** The first three commands install the pinned dependencies in a virtual environment and verify the 11,988 saved calls. The final two run and summarize a fresh three-round comparison. Use a new output folder for each run.

```sh
python -m venv .venv
.venv/bin/python -m pip install -r benchmarks/unified-256/requirements.txt
.venv/bin/python -B benchmarks/unified-256/analyze.py
.venv/bin/python -B benchmarks/unified-256/run.py --out benchmarks/unified-256/rerun
.venv/bin/python -B benchmarks/unified-256/analyze.py --out benchmarks/unified-256/rerun
```

[Full protocol](benchmarks/unified-256/#6-run-it) · [Ten-formula smoke test and custom inputs](RUNNING.md#unified-256) · [Recorded environment](benchmarks/unified-256/results/system.json)

### Reproduce the earlier solver comparisons

**Check the original ten-solver benchmark and its ranking from saved calls.** These commands verify the answers, reproduce the tables and print the ranking with and without the 40 impossible parity locks.

```sh
python -B benchmarks/compare_unified.py
python -B benchmarks/unified/competition/sensitivity.py
python -B experiments/combined/check.py
```

**Run the original Unified and regenerate Notes 18 and 19.** Use Linux or WSL with a C++17 compiler supporting unsigned 128-bit integers. The trace should return `101101001`. The replay rebuilds the trees and compares 19 outputs for Note 18 and 27 for Note 19. One summary uses the two original timing inputs.

```sh
python -B benchmarks/unified/locklab.py benchmarks/unified/examples/mixed.cnf --trace
python -B experiments/check_frontier.py --full --jobs 4
```

<a name="replay-studies-20-22"></a>

**Regenerate Notes 20–22.** The full experiments use Python 3.12, NumPy 2.3.5 and a C++17 compiler with unsigned 128-bit support on Linux or WSL. The largest example has over 6.6 million clauses. Each replay works in temporary storage and compares results to the published files, decompressing gzip logs before comparison.

```sh
python -m venv .venv-studies
. .venv-studies/bin/activate
python -m pip install -r experiments/screening/requirements.txt
(cd experiments/concealed && sha256sum --quiet -c SHA256SUMS.txt)
(cd experiments/reductions && sha256sum --quiet -c SHA256SUMS.txt)
(cd experiments/screening && sha256sum --quiet -c SHA256SUMS.txt)
(cd experiments/concealed && python -B replay.py 2)
(cd experiments/reductions && python -B replay.py)
(cd experiments/screening && python -B replay.py)
deactivate
```

Expect **77, 63 and 26 matching outputs** respectively. Note 20 deliberately corrupts three certificates to check that its verifier rejects them. See [the run guide](RUNNING.md#notes-20-to-22) for smaller runs and output formats.

<a name="study-packages"></a>

**Optional ZIP downloads.** The repository already includes the extracted studies. The original Note 20 ZIP is stored in three parts. From the cloned repository, this command joins the parts in order and verifies all three ZIPs.

```sh
(cd downloads && cat LockLab-Concealed.zip.00[123] > LockLab-Concealed.zip && sha256sum -c LockLab-20-22.sha256)
```

The [ZIP checksums](downloads/LockLab-20-22.sha256) cover the reconstructed Note 20 file and the intact Note 21 and 22 downloads.

**Repeat the earlier ten-solver comparison on your machine.** Install the pinned packages in an isolated environment and choose fresh output directories. The first run checks the adapters on ten inputs. The second runs the full comparison. Timing varies by hardware.

```sh
python -m venv .venv
.venv/bin/python -m pip install -r benchmarks/requirements.txt
.venv/bin/python -B benchmarks/compare_unified.py --run benchmarks/smoke --smoke --repeats 1
.venv/bin/python -B benchmarks/compare_unified.py --run benchmarks/unified/competition/rerun
```

[Complete run guide](RUNNING.md) · [Rebuild Notes 18 and 19 separately](RUNNING.md#notes-18-and-19) · [Methods and datasets](experiments/) · [unified-256 protocol](benchmarks/unified-256/) · [Ten-solver protocol](benchmarks/unified/competition/#reproduce-the-results) · [Run the website locally](RUNNING.md#run-the-interactive-lab-locally)

<a name="research-references"></a>

## 7. Research references

The [22 research papers and two benchmark reports](#4-research-papers-by-focus-area) report the lab’s experiments. The works below explain the mathematical methods, their origins and their limits.

### Benchmark sources and algorithm selection

- [UBC SATLIB](https://www.cs.ubc.ca/~hoos/SATLIB/benchm.html) supplies UF/UUF, AIM, Flat, DUBOIS, PRET and PHOLE. See [the dataset guide](benchmarks/pair-testing/) for sample sizes, encodings and exclusions.
- [Brendan McKay’s graph collection](https://users.cecs.anu.edu.au/~bdm/data/graphs.html) supplies the connected nine-vertex graphs in Note 24.
- Xu, Hutter, Hoos and Leyton-Brown, [SATzilla — Portfolio-based Algorithm Selection for SAT](https://new.aaai.org/Library/JAIR/Vol32/jair32-014.php).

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

<a name="historical-letters"></a>

## 8. Historical letters of interest

- **Alan Turing to Max Newman, circa 1940.** Turing wrote, [“I am rather puzzled why you draw this distinction between proof finders and proof checkers.”](https://www.cs.virginia.edu/~evans/ctbook/Computability.pdf#page=12) A machine can try candidate proofs in order of length and check each one. If a proof exists, the search eventually finds it. The same idea gives the Lock Lab a brute-force solver that may still check all 2ⁿ keys. Whether 3-SAT can always be solved in polynomial time remains open. See the [King’s College archive](https://turingarchive.kings.cam.ac.uk/correspondence-amtd/amt-d-2) and [*Letters on Logic to Max Newman* in Oxford’s edition](https://academic.oup.com/book/42030/chapter-abstract/355743787) (pp. 212 and 215).
- **John Nash to the NSA, 1955.** Nash conjectured that for sufficiently complex encryption systems the average work of recovering a key could grow exponentially with its length. Read the [declassified NSA scans](https://www.nsa.gov/serve-from-netstorage/Portals/70/documents/news-features/press-room/press-releases/2012/nash-exhibit/nash_letters1.pdf) or Mike Rosulek’s transcription of the [January letters](https://web.engr.oregonstate.edu/~rosulekm/pubs/nash.pdf#page=2), [conjecture](https://web.engr.oregonstate.edu/~rosulekm/pubs/nash.pdf#page=4), [February letter](https://web.engr.oregonstate.edu/~rosulekm/pubs/nash.pdf#page=5) and [NSA replies](https://web.engr.oregonstate.edu/~rosulekm/pubs/nash.pdf#page=8).
- **Kurt Gödel to John von Neumann, March 20, 1956.** Gödel asked how quickly an optimal machine could decide whether a formula has a proof of a given length. Read the [English translation at Carnegie Mellon](https://www.cs.cmu.edu/~sutner/CDM/resources/GoedelvonNeumann.pdf) or the [German text and translation at Charles University](https://www.karlin.mff.cuni.cz/~krajicek/goedel-letter.pdf).

These letters anticipate related questions about computational effort. For the modern formulation and the role of NP-completeness, see [Stephen Cook’s problem description](https://www.claymath.org/wp-content/uploads/2022/06/pvsnp.pdf) and the [Clay Mathematics Institute overview](https://www.claymath.org/millennium/p-vs-np/).
