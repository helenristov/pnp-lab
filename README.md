# LockLab

[Open the interactive lab](https://boolean-lock-lab.helen-ristov.chatgpt.site/) · [Benchmarks](#2-solver-benchmark-results) · [Key insights](#3-breakthroughs-and-key-insights) · [19 papers](#4-research-papers-by-focus-area) · [Run the code](#6-code-to-reproduce-the-work) · [README archive](archive/)

## 1. Introduction to LockLab

**How many combinations can you rule out before you have to guess?** The [Boolean Lock Lab](https://boolean-lock-lab.helen-ristov.chatgpt.site/) turns 3-SAT into a puzzle with **12 dials, 4,096 possible combinations, 16 rules and one working key**. Try a combination, flip a dial and watch which rules change. Then follow the search step by step to see how a solver finds the key.

A dial is a Boolean variable. A rule is a clause containing three alternatives, called *literals*. At least one must hold. A key must pass every clause. Dials interact whenever they appear in the same rules.

$$
F(x)=\bigwedge_{j=1}^{m}(\ell_{j1}\lor\ell_{j2}\lor\ell_{j3}).
$$

For example, $x_1\lor\neg x_2\lor x_3$ fails only at `010` on those three dials. Whatever the other nine dials show, that one clause rejects $2^9=512$ combinations. Two clauses can reject some of the same combinations, so we cannot simply add up their counts.

Checking a proposed key takes at most $3m$ literal tests. Finding one requires choices that work across all the rules at once. The lab investigates whether the structure in those rules can make the search efficient, even when the right answer is **no key exists**.

> **Unified’s standout strength is recognizing and exploiting mathematical structure hidden across many clauses.** On 40 impossible parity locks, a single algebraic contradiction ruled out every key. Unified averaged **0.201 ms** on those locks. The fastest external solver on that group averaged **9.539 ms**.

[LockLab Unified](benchmarks/unified/) is the complete solver used in the comparison below. The later studies test additional ideas separately. **P versus NP remains open.**

<a name="benchmark-results"></a>

## 2. Solver benchmark results

### What the ten solvers answered correctly

**Unified ranked first by mean PAR-2 and answered all 2,160 locks correctly in each of five shuffled rounds.** LockLab Parity + Direct and all five external solvers also answered every lock correctly. The clearest difference was how long they took on particular mathematical structures.

| Unified metric | Result | How to read it |
| --- | ---: | --- |
| SAT precision | **100%** | All 1,095 reported keys per round passed every original clause. No false positives. |
| SAT recall | **100%** | All 1,095 solvable locks per round yielded a key. No false negatives. |
| Decision accuracy | **100%** | 1,095 SAT and 1,065 UNSAT answers per round agreed with checked reference results. |
| Coverage | **100%** | 10,800 completed calls across five rounds. Zero timeouts and zero unresolved answers. |
| Median / 90th percentile | **0.443 / 0.520 ms** | Distribution of per-lock median times. |
| Mean PAR-2 | **0.471 ms** | First of ten overall and third on the 2,120 locks outside the impossible parity group. |

[Per-round precision](experiments/combined/precision.csv) · [Reference certificates](benchmarks/data/certificates.jsonl.gz) · [All measured calls](benchmarks/unified/competition/results/runs.csv.gz) · [Offline scorecard](https://raw.githubusercontent.com/helenristov/pnp-lab/main/benchmarks/unified/competition/results/Lock-Lab-Scorecard.html)

### Where the test data came from

Of the **2,160 distinct formulas** in the ten-solver benchmark, **2,000 (92.6%)** came from [SATLIB’s public benchmark collection at the University of British Columbia](https://www.cs.ubc.ca/~hoos/SATLIB/benchm.html). We used both complete 50-variable sets of uniform random 3-SAT problems from the phase transition region. LockLab generated the other **160 (7.4%)** to test how solvers handle parity constraints.

| Source and dataset | Formulas | Variables | Clauses | SAT | UNSAT |
| --- | ---: | --- | --- | ---: | ---: |
| SATLIB [UF50-218](https://www.cs.ubc.ca/~hoos/SATLIB/Benchmarks/SAT/RND3SAT/uf50-218.tar.gz) | 1,000 | 50 | 218 | 1,000 | 0 |
| SATLIB [UUF50-218](https://www.cs.ubc.ca/~hoos/SATLIB/Benchmarks/SAT/RND3SAT/uuf50-218.tar.gz) | 1,000 | 50 | 218 | 0 | 1,000 |
| LockLab graph parity | 80 | 24, 36, 48, 60 | 64–160 | 40 | 40 |
| LockLab parity and random clauses | 80 | 24, 36, 48, 60 | 106–265 | 55 | 25 |
| **Total** | **2,160** | | | **1,095** | **1,065** |

The [importer and generator](benchmarks/cases.py) checks the SHA-256 hash of each SATLIB archive. With seed `502186014`, it creates 40 pairs of graph parity problems, each with one solvable and one impossible version. For the mixed set it adds random three-literal clauses to solvable parity systems.

All five rounds used the same small development inputs in shuffled order. **On SATLIB alone**, Unified ranked third by [mean PAR-2](benchmarks/unified/competition/results/summary.csv) at 0.480 ms, behind MiniSat at 0.268 ms and Glucose at 0.299 ms. The overall ranking below includes both custom sets.

[Archived formulas](benchmarks/data/inputs.jsonl.gz) · [Formula IDs, sizes and hashes](benchmarks/data/manifest.csv) · [SAT and UNSAT labels](benchmarks/data/labels.csv) · [Reference certificates](benchmarks/data/certificates.jsonl.gz)

### Comparison on the same inputs

Each method ran independently on one pinned CPU core with a one-second limit and a 1 GiB worker memory limit. **Lower times are better.** Mean PAR-2 counts each timeout or unresolved call as 2,000 ms. A lock counts as solved only when the method answered correctly in every round. No method returned a wrong answer.

| Rank | Solver | Solved | SAT | UNSAT | Unresolved | Timeouts | PAR-2 (ms) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **1** | **LockLab Unified** | **2,160** | **1,095** | **1,065** | **0** | **0** | **0.471** |
| 2 | Glucose 4.2.1 | 2,160 | 1,095 | 1,065 | 0 | 0 | 0.493 |
| 3 | MiniSat 2.2 | 2,160 | 1,095 | 1,065 | 0 | 0 | 0.686 |
| 4 | LockLab Parity + Direct | 2,160 | 1,095 | 1,065 | 0 | 0 | 1.114 |
| 5 | Kissat 4.0.4 | 2,160 | 1,095 | 1,065 | 0 | 0 | 2.062 |
| 6 | CaDiCaL 3.0.0 | 2,160 | 1,095 | 1,065 | 0 | 0 | 2.659 |
| 7 | CryptoMiniSat 5.18.1 | 2,160 | 1,095 | 1,065 | 0 | 0 | 6.831 |
| 8 | LockLab Parity + Repairs | 2,157 | 1,093 | 1,064 | 3 | 0 | 7.240 |
| 9 | LockLab Direct | 2,140 | 1,095 | 1,045 | 0 | 20 | 19.114 |
| 10 | LockLab Repairs | 2,077 | 1,053 | 1,024 | 83 | 0 | 80.853 |

Median and P90 use each fully solved lock’s median across five calls. The failure columns count distinct affected locks. Across all 108,000 calls, 430 returned no decision and 96 timed out. Timings include input conversion, preprocessing, solving and key extraction. Independent grading ran separately.

### Where Unified gained time

Times are in milliseconds. The two group columns show mean PAR-2. The last column counts per-lock median wins for Unified among locks both methods solved in every round.

| Solver | Median | P90 | 40 parity UNSAT | Other 2,120 | Unified faster |
| --- | ---: | ---: | ---: | ---: | ---: |
| **LockLab Unified** | **0.443** | **0.520** | **0.201** | **0.476** | **—** |
| Glucose 4.2.1 | 0.278 | 0.367 | 10.900 | 0.297 | 70 / 2,160 |
| MiniSat 2.2 | 0.248 | 0.320 | 22.923 | 0.266 | 45 / 2,160 |
| LockLab Parity + Direct | 1.047 | 1.250 | 0.286 | 1.130 | 2,160 / 2,160 |
| Kissat 4.0.4 | 1.726 | 3.160 | 9.539 | 1.921 | 1,968 / 2,160 |
| CaDiCaL 3.0.0 | 2.351 | 3.964 | 11.592 | 2.490 | 1,985 / 2,160 |
| CryptoMiniSat 5.18.1 | 9.636 | 12.184 | 25.881 | 6.472 | 1,725 / 2,160 |
| LockLab Parity + Repairs | 3.040 | 6.312 | 0.287 | 7.371 | 2,157 / 2,157 |
| LockLab Direct | 0.573 | 0.774 | 998.659 | 0.632 | 2,085 / 2,140 |
| LockLab Repairs | 2.645 | 5.969 | 2000.000 | 44.642 | 2,077 / 2,077 |

- **Parity contradictions.** When the equations are added modulo two, every dial cancels because it appears twice. The right-hand sides add to one, leaving $0=1$. On these 40 locks, the five external solvers took about **47–129 times as long** on average as Unified. The overall mean depends heavily on how often such inputs appear.
- **Against LockLab Parity + Direct.** Both had full coverage. Unified had the lower median on **all 2,160 locks** and reduced mean PAR-2 by **57.7%**.
- **Across individual locks.** Glucose had the lower per-lock median on **2,090 of 2,160** locks. MiniSat had the lowest overall median. Excluding the 40 impossible parity locks placed MiniSat first, Glucose second and Unified third by mean PAR-2.

[Ten-way protocol and family results](benchmarks/unified/competition/) · [All metrics by family](benchmarks/unified/competition/results/summary.csv) · [Paired wins and losses](benchmarks/unified/competition/results/paired.csv) · [Sensitivity to test mix](benchmarks/unified/competition/results/sensitivity.csv) · [Machine and versions](benchmarks/unified/competition/results/environment.json) · [Earlier nine-way run](benchmarks/#earlier-comparison)

### New experimental results from Notes 18 and 19

The newer search ranks a dial by tracing where its neighbors occur with the opposite sign. The original search uses weighted occurrence counts. Both propagate forced settings and have the same $n^2$ discovery-node cap per formula. LockLab generated two separate random 3-SAT samples for these experiments, each with about 4.26 clauses per variable. The [328 earlier formulas](experiments/overlapping/instances.py) reproduce the Note 17 trials. The [144 new formulas](experiments/overlapping/study.py) include 24 at each of 96, 128, 160, 192, 224 and 256 dials, for a total of 82 solvable and 62 impossible locks. Neither sample enters the ten-solver ranking. A **decision** needs one key or a proof that none exists. A **complete cover** must account for all possible keys, including branches where later checks may reject every setting.

| Task | Count rule | Signed rule | Additional completions | Total nodes, count → signed |
| --- | ---: | ---: | ---: | ---: |
| Complete cover, 328 earlier locks | 300 | **321** | +21 | 2,024,262 → 1,192,803 |
| Complete cover, 144 new locks | 84 | **128** | +44 | 3,760,396 → 2,244,800 |
| Decision, same 144 new locks | 110 | **141** | +31 | 2,635,641 → 1,236,467 |

On the new locks the signed decision search finished **97.9%** within budget, returning 81 keys and 60 checked refutations. A larger follow-up found one more key and proved two locks impossible. Those three stay outside the original score. The signed method retained every completion of the count rule on these panels and used **53.1% fewer decision nodes** on the new set.

A separate [larger diagnostic search](experiments/exception-choices/results/census.csv) classified all 328 earlier cases, including nine previously open locks that proved impossible.

**What helped?** Averaging away the neighbors’ signs while keeping the same three scoring passes completed 94 covers. Keeping the signs completed 128. On the 84 locks both the original and signed rules covered, median paired discovery speedups were 1.61× and 1.66× in two runs. Those times exclude proof replay and checking the remaining settings. The signed rule has **no head-to-head ranking against Unified or the external solvers**.

[Full counts](experiments/overlapping/results/summary.csv) · [By size](experiments/overlapping/results/by-size.csv) · [Matched control](experiments/overlapping/results/controls.csv) · [Timing protocol](experiments/overlapping/timing.py) · [Timing results](experiments/overlapping/results/paired-times.csv) · [Follow-up](experiments/overlapping/results/followup.csv)

## 3. Breakthroughs and key insights

### A. Mathematical structure

**Seven free dials account for all 50 keys.** In [one 128-dial lock](experiments/exception-choices/results/lock128.cnf), all 50 keys agree on 121 dials. Substituting those fixed values satisfies 541 of the 545 clauses. Four remaining rules divide the free dials into two groups of three and one independent dial.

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

### B. Solver improvements

| Finding | What worked | Where it fell short |
| --- | --- | --- |
| [Retain algebra across trials](benchmarks/unified/#timed-comparison) | On 100 constructed linked locks, Unified decided all 100 before the first trial. Restarting after a failed candidate cost 93,463 main splits. | On the 2,160 development locks, 8.7% fewer main splits came with 8,848 internal repair splits. Median time rose 9.8% in this separate feature study. |
| [Replace equivalent dials](benchmarks/unified/bound.md) | On a 69-dial construction, substitution reduced 228 clauses to 20 and 65,535 main splits to zero. | It still took 14 trials and six repair checks. This pass changed none of the 2,160 benchmark inputs. |
| [Reuse repeated subproblems](benchmarks/reuse/) | A pilot achieved an 11.02× median paired speed ratio on seven presentations of one impossible 89-dial construction. | It never switched on the 2,160 benchmark inputs and won only once on the solvable variants. |
| [Combine the recorded evidence](experiments/combined/) | Across Notes 14–17, capped methods together covered 2,074 distinct locks. Follow-ups increased coverage to 2,088. | These counts combine separate runs. Unified solved all [72 remaining locks](experiments/combined/remaining.csv). |
| [Use signs when choosing branches](experiments/overlapping/) | The search for the seven-dial cover fell from 1,939 to 869 nodes. Median discovery time fell from 7.15 to 5.12 ms over 31 paired runs. | Scoring cost more per node. Finding just one key in an earlier direct search took 221 nodes. |

#### Why focus on 41 locks?

The solver proved a safe first move on all [41 selected locks](experiments/proof-gaps/results/41-Lock-Keys.csv). Repairs alone finished 22. Trying pairs of settings found the remaining 19 keys. A safe first move can leave a difficult search ahead.

<a name="mathematical-results"></a>

### C. Establishing bounds for P = NP

Let $N$ denote the encoded input length and $r$ the number of independent binary choices left by a reduction. Suppose discovery takes polynomial time $p(N)$ and testing a choice, including recovering and checking a key, takes polynomial time $q(N)$. Then

$$
T(N)\le p(N)+2^r q(N).
$$

A fixed constant $c$ with the following guarantee for **every input** would suffice.

$$
r\le c\log_2N
\quad\Longrightarrow\quad
2^r\le N^c
\quad\Longrightarrow\quad
T(N)\le p(N)+N^c q(N).
$$

| Result | Exact scope |
| --- | --- |
| [Reading bound, Note 9](papers/Safe-Turn-Bounds.pdf#page=5) | For $n=5k+1$, the minimum worst-case reading count is $R(n)=2k=2(n-1)/5$ for the specified conditional flip on that family. |
| [Depth, Note 12](experiments/depth/proofs.md) | On the chain, the original proof depth is $k$ and the best split-and-propagate depth is $1+\lceil\log_2 k\rceil$. Other families require linear depth under these rules. |
| [Rank, Note 14](experiments/choices/PROOFS.md) | For the specified cover problem, the greedy rank is between the optimum $\kappa$ and $3\kappa$. A grid family forces linear rank. |
| [Cost of certification, Notes 17–19](experiments/overlapping/THEORY.md) | The proposed construction separates global recovery from certifying small substitutions by ordinary resolution. In Note 19 the substitution affects 1 through $\lfloor n/16\rfloor$ variables. The proof restriction matters. |
| [Logarithmic choices, Note 19](experiments/overlapping/THEORY.md) | On a promised family, degree counts identify a core. Linear algebra fixes it. Each implication cycle then needs one bit, leaving $k=\Theta(\log n)$ choices and a polynomial search. The degree gap and core uniqueness are assumptions about this family. |

**What remains open.** One short description of the keys is useful only if we can discover it efficiently. The procedure must preserve at least one key on every solvable input, reject every impossible input correctly and bound all intermediate work. [Note 18](experiments/exception-choices/THEORY.md) shows that even a known exception pattern can leave an NP-complete recovery problem. The next test is to hide the difference in how often core and non-core variables appear, which currently reveals the core in Note 19.

### Why 3-SAT is NP-complete

A proposed assignment can be checked in polynomial time, so 3-SAT is in NP. The Cook–Levin theorem reduces every problem in NP to SAT. Auxiliary variables convert SAT into 3-SAT with polynomial growth while preserving satisfiability. A deterministic polynomial-time procedure for general 3-SAT would therefore prove **P = NP**. Faster timings on a benchmark or a lower bound for one proof system do not settle that question. [Worked reduction](https://github.com/helenristov/pnp-lab/blob/48ae1fcb05aeca8dc579ecc6b17f02b893625eef/README.md#why-3-sat-is-np-complete)

<a name="research-papers"></a>

## 4. Research papers by focus area

These 19 notes are exploratory research drafts. The mathematical arguments in the later notes still need independent review. Each paper appears once under its main question. The study links lead to code, data and derivations.

### A. Mathematical structure

| Paper | Question and supporting work |
| --- | --- |
| [01 · All-ones orientation](papers/All-Ones-Orientation.pdf) | [Can relabeling the dials reveal a key?](experiments/algebraic/) |
| [02 · Algebraic lock](papers/Algebraic-Lock.pdf) | [What can low-degree polynomial equations recover?](experiments/algebraic/) |
| [04 · Safe groups](papers/Safe-Groups.pdf) | [Can a group satisfy every rule it touches?](experiments/safe-groups/) |
| [05 · Hidden links](papers/Hidden-Links.pdf) | [How can probes recover equalities across clauses?](experiments/hidden-links/) |
| [16 · Coordinated reductions](papers/LockLab-Coordinated-Reductions.pdf) | [When do joint substitutions expose small tables?](experiments/interfaces/) |
| **[18 · Many exceptions, few choices?](papers/LockLab-Exception-Choices.pdf)** | [Seven free dials, 50 keys and the cost of recovering a key from a pattern](experiments/exception-choices/) |
| **[19 · What parity leaves out](papers/LockLab-Overlapping.pdf)** | [Overlapping exceptions, identical equations with different keys and signed branching](experiments/overlapping/) |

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

### C. Bounds and proof complexity

| Paper | Question and supporting work |
| --- | --- |
| [09 · Safe-turn bounds](papers/Safe-Turn-Bounds.pdf) | [How many readings are necessary in the worst case?](experiments/safe-turns/) |
| [10 · Compact repairs](papers/Compact-Repairs.pdf) | [Can finding a short repair encode the original problem?](experiments/compact-repairs/) |
| [12 · How deep is a safe turn?](papers/Safe-Turn-Depth.pdf) | [How far must split-and-propagate proofs go?](experiments/depth/) |
| [14 · Logarithmic choices](papers/LockLab-Logarithmic-Choices.pdf) | [Can rank bound the decisions needed to reduce a formula to 2-SAT?](experiments/choices/) |
| [17 · A key before a safe turn](papers/LockLab-Safe-Moves.pdf) | [Can global recovery cost less than certifying a local change?](experiments/safe-moves/) |

[Note 18 mathematical appendix](experiments/exception-choices/THEORY.md) · [Note 19 mathematical appendix](experiments/overlapping/THEORY.md) · [Full synopsis](SYNOPSIS.md) · [Archived editions](archive/)

<a name="how-unified-works"></a>

## 5. How LockLab’s frontier solver works

**Unified is the complete reference solver.** It uses LockLab’s own [C++ engine](benchmarks/unified/locklab.cpp) and [Python interface](benchmarks/unified/locklab.py). The supported input has 1–128 variables and clauses of width at most three. Glucose and the other external solvers run independently as benchmarks.

1. **Read the rules together.** Four clauses can jointly forbid all four assignments of one parity, proving an XOR equation. Two clauses differing only in the sign of a padding literal can imply a shorter clause. Short clauses can then prove two dials agree or disagree.
2. **Feed deductions back into the search.** Gaussian elimination and unit propagation share assignments. A row $0=1$ ends the branch. A row with only one unknown fixes a dial, which can force more clauses.
3. **Try both values of a promising dial.** If a trial fails, its opposite is forced. A consequence shared by both branches holds before the split. The solver keeps any verified key found during a trial.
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

[Unified decision rules](benchmarks/unified/#decision-rules) · [Signed score equations](experiments/overlapping/THEORY.md) · [Independent tree checker](experiments/overlapping/check.cpp)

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

Note 18 checks all 128 settings of the seven free dials and finds 50 keys. Note 19 compares the 16-, 12- and zero-key cases. On the last one the decoder says `OPEN`. A separate checked proof establishes zero keys. Use `python -B demo.py` for all 19 examples.

**Check the benchmark and its ranking from saved calls.** These commands verify the answers, reproduce the tables and print the ranking with and without the 40 impossible parity locks.

```sh
python -B benchmarks/compare_unified.py
python -B benchmarks/unified/competition/sensitivity.py
python -B experiments/combined/check.py
```

**Run Unified and regenerate both recent studies.** Use Linux or WSL with a C++17 compiler supporting unsigned 128-bit integers. The trace should return `101101001`. The replay rebuilds the trees and compares 19 outputs for Note 18 and 27 for Note 19. One summary uses the two original timing inputs.

```sh
python -B benchmarks/unified/locklab.py benchmarks/unified/examples/mixed.cnf --trace
python -B experiments/check_frontier.py --full --jobs 4
```

**Measure all ten solvers on your machine.** Install the pinned packages in an isolated environment and choose fresh output directories. The first run checks the adapters on ten inputs. The second runs the full comparison. Timing varies by hardware.

```sh
python -m venv .venv
.venv/bin/python -m pip install -r benchmarks/requirements.txt
.venv/bin/python -B benchmarks/compare_unified.py --run benchmarks/smoke --smoke --repeats 1
.venv/bin/python -B benchmarks/compare_unified.py --run benchmarks/unified/competition/rerun
```

[Complete run guide](RUNNING.md) · [Rebuild Notes 18 and 19 separately](RUNNING.md#notes-18-and-19) · [Methods and datasets](experiments/) · [Benchmark protocol](benchmarks/unified/competition/#reproduce-the-results) · [Run the website locally](RUNNING.md#run-the-interactive-lab-locally)

<a name="research-references"></a>

## 7. Research references

The [19 studies](#4-research-papers-by-focus-area) report the lab’s experiments. The works below explain the mathematical methods, their origins and their limits.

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

<a name="historical-letters"></a>

## 8. Historical letters of interest

- **Alan Turing to Max Newman, circa 1940.** Turing wrote, [“I am rather puzzled why you draw this distinction between proof finders and proof checkers.”](https://www.cs.virginia.edu/~evans/ctbook/Computability.pdf#page=12) A machine can try candidate proofs in order of length and check each one. If a proof exists, the search eventually finds it. The same idea gives the Lock Lab a brute-force solver that may still check all 2ⁿ keys. Whether 3-SAT can always be solved in polynomial time remains open. See the [King’s College archive](https://turingarchive.kings.cam.ac.uk/correspondence-amtd/amt-d-2) and [*Letters on Logic to Max Newman* in Oxford’s edition](https://academic.oup.com/book/42030/chapter-abstract/355743787) (pp. 212 and 215).
- **John Nash to the NSA, 1955.** Nash conjectured that for sufficiently complex encryption systems the average work of recovering a key could grow exponentially with its length. Read the [declassified NSA scans](https://www.nsa.gov/serve-from-netstorage/Portals/70/documents/news-features/press-room/press-releases/2012/nash-exhibit/nash_letters1.pdf) or Mike Rosulek’s transcription of the [January letters](https://web.engr.oregonstate.edu/~rosulekm/pubs/nash.pdf#page=2), [conjecture](https://web.engr.oregonstate.edu/~rosulekm/pubs/nash.pdf#page=4), [February letter](https://web.engr.oregonstate.edu/~rosulekm/pubs/nash.pdf#page=5) and [NSA replies](https://web.engr.oregonstate.edu/~rosulekm/pubs/nash.pdf#page=8).
- **Kurt Gödel to John von Neumann, March 20, 1956.** Gödel asked how quickly an optimal machine could decide whether a formula has a proof of a given length. Read the [English translation at Carnegie Mellon](https://www.cs.cmu.edu/~sutner/CDM/resources/GoedelvonNeumann.pdf) or the [German text and translation at Charles University](https://www.karlin.mff.cuni.cz/~krajicek/goedel-letter.pdf).

These letters anticipate related questions about computational effort. For the modern formulation and the role of NP-completeness, see [Stephen Cook’s problem description](https://www.claymath.org/wp-content/uploads/2022/06/pvsnp.pdf) and the [Clay Mathematics Institute overview](https://www.claymath.org/millennium/p-vs-np/).
