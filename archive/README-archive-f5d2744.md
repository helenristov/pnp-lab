# LockLab Unified

**How many choices can a solver eliminate before it has to guess?**

The [Boolean Lock Lab](https://boolean-lock-lab.helen-ristov.chatgpt.site/) is an interactive introduction to **P vs NP** through a 3-SAT puzzle. Each dial is a bit, each rule is a clause, and a working key satisfies every clause. The lock has **12 dials, 4,096 possible combinations and just one key** that satisfies all 16 rules.

Flip a dial to see which rules change. Checking a proposed key takes one pass through the rules. To see how a solver finds the key, compare brute force with the step-by-step search. Watch a single rule eliminate 512 combinations at once, then explore how the search space grows with each new dial.

**LockLab Unified** is an experimental 3-SAT solver that uses algebra and proofs of safe choices before it branches. The project studies two questions. How well does this solver work on measured inputs? Which mathematical rules could guarantee efficient decisions for every 3-SAT formula? **P vs NP remains open.** Unified can still require exponential search.

> **Unified’s standout strength is its ability to recognize and exploit mathematical structure hidden across many clauses.** In each of [40 impossible parity locks](#benchmark-results), one contradiction let Unified rule out every possible key at once.

**Unified answered all 2,160 locks correctly in each of five rounds.** LockLab Parity + Direct and all five external solvers matched that result.

[Try the lab](https://boolean-lock-lab.helen-ristov.chatgpt.site/) · [Run the code](#reproduce-the-work) · [17 papers by focus](#research-papers) · [Research synopsis](SYNOPSIS.md) · [References](#research-references) · [Historical letters](#historical-letters) · [README archive](archive/)

## Unified precision and accuracy

| Measure | Result in each round | What was checked |
| --- | ---: | --- |
| **SAT precision** | **100%** | All 1,095 reported keys passed every clause. Zero false positives. |
| **Decision accuracy** | **100%** | 1,095 solvable and 1,065 impossible formulas classified correctly. |
| **Coverage** | **100%** | 2,160 decisions, zero timeouts and zero unresolved cases. |
| **Mean PAR-2** | **0.471 ms** across five rounds | First of ten on the full suite. Third after removing 40 impossible parity cases. |

Here SAT is the positive class, so precision is $1{,}095/(1{,}095+0)$. The independent reference checks include 1,025 contradiction proofs and 40 parity contradictions. The five rounds repeat the **same 2,160 development inputs** in shuffled order. The 10,800 calls measure consistency on this suite. They do not establish a universal accuracy rate or a polynomial time bound.

[Precision by round](experiments/combined/precision.csv) · [Reference certificates](benchmarks/data/certificates.jsonl.gz) · [Ten-way benchmark](#benchmark-results) · [How Unified works](#how-unified-works)

## Choose a research path

| Research focus | Main question | Where to start |
| --- | --- | --- |
| **Mathematical formulation** | Can we bound all remaining work, including discovery and proof of impossibility? | [The logarithmic target](#how-many-independent-choices-remain) · [Rank and width](#mathematical-results) · [Limits of short proofs](experiments/safe-moves/PROOFS.md) |
| **Solver improvements** | Which ideas improve accuracy, coverage or speed on the same inputs? | [Unified](benchmarks/unified/) · [Head-to-head comparison](benchmarks/reuse/) · [Combined results](#combined-experiment-results) |
| **Both** | Can a useful mathematical structure also be found cheaply from the clauses? | [69-dial substitution](#the-potential-breakthrough) · [Repeated blocks](experiments/repetition/) · [The 128-dial experiment](#a-key-before-a-safe-turn) |

The four latest notes are experimental. Unified remains the complete reference solver within its supported input size. Its published implementation and timing results are unchanged.

## Combined experiment results

Notes 14–17 reuse the same benchmark. We matched each formula by ID, checked its input hash and counted each decision once. The methods can stop with `OPEN` or `OUTSIDE`. Both mean the procedure ran out of applicable rules. Neither proves impossibility.

| Method | Decided out of 2,160 | Unresolved | What it measures |
| --- | ---: | ---: | --- |
| [14 · Rank cover](experiments/choices/) | 102 | 2,058 | First pass fixing enough dials to leave 2-SAT |
| [15 · Repeated blocks](experiments/repetition/) | 2 | 2,158 | Blocks with at most two neighboring dials |
| [16 · Interface tables](experiments/interfaces/) | 81 | 2,079 | One greedy elimination order |
| [17 · Verified rewrites and tables](experiments/safe-moves/) | 2,065 | 95 | Short proofs followed by a capped table pass |
| [17 · Separate parity key test](experiments/safe-moves/odd.py) | 40 | 2,120 | Verified keys only, with up to two parity exceptions |
| **At least one capped pass** | **2,074** | **86** | Union of the five rows above |
| **Including follow-up searches** | **2,088** | **72** | Also allow the Note 14 rank search and Note 16 alternative orders |
| **[Unified](benchmarks/unified/)** | **2,160** | **0** | Complete search when simplifications stall |

**What combining the results adds.** The other capped passes covered nine of the 95 cases that Note 17’s rewrite pass missed. The follow-ups added 14 more distinct decisions. The [72 remaining cases](experiments/combined/remaining.csv) include 63 solvable and nine impossible locks. Unified classified all 72 correctly. The combined rows describe overlap among saved runs. They have no measured runtime as a single solver.

**What changed on new inputs.** On 280 new random formulas with 32–128 dials, Unified decided all 280. The Note 17 rewrite and table pass decided 88, including **zero of 160 at 80–128 dials**. Those 160 inputs show a limit of this configuration. They do not establish a sharp threshold at 80.

[Combined study and commands](experiments/combined/) · [All 2,160 rows](experiments/combined/cases.csv) · [Family breakdown](experiments/combined/coverage.csv) · [New inputs by size](experiments/safe-moves/data/sizes.csv)

### A key before a safe turn

One 128-dial lock has **50 working keys**. An independent search proved that **121 dials** have the same value in every key. Setting those values satisfies 541 of the 545 original clauses. The four remaining rules leave two independent triples with five settings each and one freely adjustable dial.

$$
5\cdot 5\cdot 2=50.
$$

Each dial can take a constant or a signed copy of another dial. That gives $128(2+2\cdot127)=32{,}768$ possible first replacements. Testing each against all 50 keys identified **15,637** safe replacements. Of these, 14,641 already held in every key and 996 changed at least one key while keeping every result valid. Starting from the clauses alone, the bounded proof test certified **zero**.

Try setting dial 31 to zero. All 50 starting keys still give valid outputs. Setting it to one breaks 30. This experiment used the full key set to measure what the short proof search missed. Discovering that set can itself take exponential work.

[Download the 128-dial demo](https://raw.githubusercontent.com/helenristov/pnp-lab/main/experiments/safe-moves/LockLab-121.html) · [Every replacement](experiments/safe-moves/data/moves.csv) · [Original formula](experiments/safe-moves/examples/lock128.cnf) · [Proof and witnesses](experiments/safe-moves/examples/lock128.json)

## Benchmark results

Five LockLab configurations and five external solvers ran independently on one CPU core. Each received the same 2,160 formulas in five shuffled rounds. In every round Unified returned **1,095 verified keys** and **1,065 correct impossibility decisions**, with zero wrong answers, timeouts or unresolved cases.

| Rank | Solver | All 2,160 | 40 impossible parity locks | Other 2,120 |
| ---: | --- | ---: | ---: | ---: |
| **1** | **LockLab Unified** | **0.471 ms** | **0.201 ms** | 0.476 ms |
| 2 | Glucose 4.2.1 | 0.493 ms | 10.900 ms | 0.297 ms |
| 3 | MiniSat 2.2 | 0.686 ms | 22.923 ms | **0.266 ms** |
| 4 | LockLab: Parity + Direct | 1.114 ms | 0.286 ms | 1.130 ms |

The table shows the top four by overall mean PAR-2. Lower is better. Each call contributes its elapsed time or a 2,000 ms penalty for a timeout or unresolved answer under the one-second limit. All four finished every call.

**Why did Unified have the lowest mean?** Glucose was faster on 2,090 of the 2,160 locks by median time per lock. In the 40 impossible parity locks, each dial appears twice in the equations. Adding them modulo two cancels every dial and leaves $0=1$. Unified recognized the contradiction directly. Its time savings on those 40 outweighed Glucose’s advantage across the rest. Using the rounded group means, Unified’s overall time per call was

$$
\frac{40(0.201)+2{,}120(0.476)}{2{,}160}
\approx 0.471\ \mathrm{ms}.
$$

The other 2,120 inputs included 2,000 random SATLIB formulas, 40 solvable parity locks and 80 mixed locks. These small inputs were known during development. The [full comparison](benchmarks/unified/competition/) reports all ten methods and breaks down the results by problem family.

[Download the offline scorecard](https://raw.githubusercontent.com/helenristov/pnp-lab/main/benchmarks/unified/competition/results/Lock-Lab-Scorecard.html) · [Raw timings](benchmarks/unified/competition/results/runs.csv.gz) · [Paired results](benchmarks/unified/competition/results/paired.csv) · [Machine and versions](benchmarks/unified/competition/results/environment.json) · [Earlier nine-way run](benchmarks/#earlier-comparison)

### What did the newer solver experiments change?

[Note 15’s comparison](benchmarks/reuse/) tested a pilot that tried the block method after 128 main splits. It switched on ten of 2,440 inputs. On seven presentations of one impossible 89-dial construction, the median paired speed ratio favored the pilot by **11.02×**. On the solvable variants, it won once. Across the 2,160 archived problems it never switched. This pilot used a separate timing protocol. The evidence supports keeping Unified as the default.

[Download the loop demo](https://raw.githubusercontent.com/helenristov/pnp-lab/main/experiments/repetition/LockLab-Loop.html) · [Pilot timings](benchmarks/reuse/results/per_case.csv) · [Check the logs](benchmarks/reuse/#reproduce)

## The potential breakthrough

The goal is a universal bound on the remaining work. This example shows the opportunity on one constructed family. The [later results](#mathematical-results) explain the limits.

**Knowing that four dials agree still leaves a choice between `0000` and `1111`. Can we prove that neither choice matters?**

Start with five Boolean dials. Require every triple to contain both a zero and a one. Among five bits, at least three must agree, so this lock is impossible. For each triple of dials $a,b,c$, the rule is

$$
(a\lor b\lor c)\land(\neg a\lor\neg b\lor\neg c).
$$

The first clause forbids three zeros. The second forbids three ones. Ten triples give 20 clauses.

Now add groups of four dials that must agree within each group. Even when redundant clauses connect the groups to the original five dials, the contradiction stays the same. With at least three groups, Unified’s branching rule revisits the contradiction for every combination of group settings.

In a separate experiment we replaced equal dials with a single representative. For example, if $b=c$, we can replace $c$ by $b$ in a clause that appears to connect the group to dial $z$.

$$
(b\lor\neg c\lor z)\big|_{c=b}
=b\lor\neg b\lor z\equiv 1.
$$

That clause passes for either value of $z$. On this family, every added clause disappears in the same way.

| Added groups | Dials | Original main search splits | After substitution |
| ---: | ---: | ---: | ---: |
| 3 | 17 | 7 | 0 |
| 8 | 37 | 255 | 0 |
| 12 | 53 | 4,095 | 0 |
| 16 | 69 | 65,535 | 0 |

Each split leaves two copies of the same remaining problem. Inside the resulting search tree, the number of splits with $j$ groups left obeys

$$
S(0)=0,\qquad S(j)=1+2S(j-1).
$$

For this branching policy on a full lock with $k\ge 3$ groups and $n=5+4k$ dials, that gives the exact count

$$
S(k)=2^k-1=2^{(n-5)/4}-1.
$$

At 69 dials, $k=16$ and $2^{16}-1=65{,}535$. Substitution shrank the connected example from **228 clauses to 20**. The solver still performed 14 trials and six repair checks after preprocessing. The extra pass changed **none of the 2,160 benchmark inputs** and ran separately from the timed comparison.

[Counting argument](benchmarks/unified/bound.md#why-the-count-doubles) · [All 34 cases](benchmarks/unified/results/stress.csv) · [Experiment code](benchmarks/unified/bounds.py) · [Download the interactive example](https://raw.githubusercontent.com/helenristov/pnp-lab/main/benchmarks/unified/LockLab-Unified.html)

### How many independent choices remain?

**The target is a bound on total work.** Suppose a deterministic algorithm takes time $p(N)$ to reduce an input of encoded length $N$ to $r$ free bits. It takes time $q(N)$ to test each setting and recover a key when valid. The reduction must preserve whether any key exists. If $p$ and $q$ are polynomials, the time bound is

$$
T(N)\le p(N)+2^r q(N).
$$

A logarithmic bound on $r$ would suffice. If the same constant $c$ worked for every input, we would have

$$
r\le c\log_2 N
\quad\Longrightarrow\quad
2^r\le N^c.
$$

Substituting into the time bound gives a polynomial.

$$
T(N)\le p(N)+N^c q(N).
$$

For example, with $N=1{,}024$ and $c=2$, the limit would be 20 free bits. That permits at most $2^{20}=1{,}048{,}576$ settings. Establishing a limit that holds on every input is the missing step.

**Independent pieces can be solved separately.** Suppose piece $i$ has $v_i$ active dials and consistent parity equations with coefficient matrix $A_i$. Each independent equation removes one free bit. Computing the rank over the binary field $\mathbb{F}_2$ gives the number of free bits $r_i$ and a bound on the total number of candidate checks.

$$
r_i=v_i-\mathrm{rank}_{\mathbb{F}_2}(A_i),
\qquad
\text{checks}\le \sum_i 2^{r_i}.
$$

Ten independent pieces with ten free bits each require at most $10\cdot 2^{10}=10{,}240$ local checks. Joint enumeration would allow $2^{100}$ combinations. The [conditional argument](benchmarks/unified/bound.md#the-bound-worth-extending) explains when a small set of shared dials can also separate a problem into manageable pieces.

### Mathematical results

The same logarithm appears in several studies, but it limits a different quantity each time. In each row $N$ is the encoded input length.

| Study | What the method bounds | Where the guarantee ends |
| --- | --- | --- |
| [14 · Independent choices](experiments/choices/PROOFS.md) | If $\kappa$ is the minimum rank of a set covering every triple under the extracted equations, the greedy choice satisfies $\kappa\le r\le 3\kappa$. | A grid construction forces linear rank for this form of reduction. |
| [15 · Repeated subproblems](experiments/repetition/PROOFS.md) | With at most two external neighbors, the optimal maximum private block size $\lambda$ gives a time bound $\mathrm{poly}(N)2^\lambda$. | Some locks require large blocks or more external neighbors. |
| [16 · Coordinated reductions](experiments/interfaces/PROOFS.md) | A table on $w$ surviving neighbors has $2^w$ entries. A verified rewrite reduced one 672-dial ring to 21 dials and width eight. | Under the specified strict rewrites and table cap, 2,068 archived inputs were excluded even after considering alternative orders. |
| [17 · Proof limits](experiments/safe-moves/PROOFS.md) | A draft construction has a unique key found by linear algebra, while certifying any first substitution of 1 through $\lfloor n/8\rfloor$ dials requires exponentially many ordinary resolution lines under the stated rules. | A separate impossible family obstructs substitutions of any size under those rules. Other proof systems remain possible. |

A second Note 17 test asks for an odd number of true literals in each clause. Over the binary field write $Ax=b\oplus e$, where $e$ records the parity exceptions. Every candidate is checked against the original clauses. The test recovered all 72 controlled keys with up to two altered rows and none of 24 with three. It found no keys on 280 new random formulas. Failure of this stronger condition leaves satisfiability undecided.

### What remains open

**Can the exceptions be described with few independent bits?** A solvable lock can require linearly many parity exceptions. They could still follow a short rule. Listing $k$ arbitrary exceptional positions among $m$ clauses can require $\lceil\log_2\binom{m}{k}\rceil$ bits. A logarithmic bound on the number of exceptions alone would therefore be insufficient to guarantee polynomial enumeration.

A universal result would require a polynomial-time way to discover and check a small representation, recover a valid key when one exists and reject every impossible instance. Another sufficient route would safely remove even one dial per round, with polynomial work per round and all intermediate sizes bounded by a polynomial in the original input. The experiments give no such guarantee. **P vs NP remains open.**

### Why 3-SAT is NP-complete

A proposed key can be checked in one pass through the clauses, placing 3-SAT in NP. The Cook–Levin theorem reduces every problem in NP to SAT. Auxiliary variables let us convert the clauses to triples with polynomial growth while preserving satisfiability. A deterministic polynomial-time algorithm for general 3-SAT would therefore prove **P = NP**. A limit on one search policy leaves other algorithms open. [Worked reduction](https://github.com/helenristov/pnp-lab/blob/48ae1fcb05aeca8dc579ecc6b17f02b893625eef/README.md#why-3-sat-is-np-complete)

## How Unified works

A lock with $m$ three-literal clauses opens when every clause is true. Each literal $\ell$ is a dial or its negation.

$$
F(x)=\bigwedge_{j=1}^{m}
(\ell_{j1}\lor\ell_{j2}\lor\ell_{j3}).
$$

For example, $x_1\lor\neg x_2\lor x_3$ fails only on `010` for those three dials. On a 12-dial lock that excludes $2^9=512$ of the $2^{12}=4{,}096$ keys. Checking a proposed key takes at most $3m$ literal tests. Finding one requires choices that work across all the clauses.

1. **Find relationships.** Extract parity equations and pairs of dials that always agree or disagree. Combine them using arithmetic modulo two.
2. **Keep what was learned.** If the first candidate fails an ordinary clause, keep the equations active. Propagate forced values and try both settings of selected dials.
3. **Prove a safe turn.** A setting is safe if at least one working key survives whenever a key exists. A repair proves this by showing how to transform a working key on the opposite side. Unified limits speculative repair checks to 32 calls per lock.
4. **Finish the search.** A failed repair proof leaves both settings available. Explore remaining alternatives until a key passes every original clause or all possibilities fail.

### How two clues rule out every key

The [five-dial example](benchmarks/unified/examples/impossible.cnf) contains two parity equations. The symbol $\oplus$ means addition modulo two.

$$
x_1\oplus x_2\oplus x_3=0,
\qquad
x_1\oplus x_2\oplus x_4=1.
$$

Adding them cancels the first two dials and gives $x_3\oplus x_4=1$, so dials 3 and 4 must differ. Other clauses imply $x_3=x_5=x_4$. Those requirements contradict each other. [Changing one link](benchmarks/unified/examples/possible.cnf) leaves exactly four working keys.

### What makes a turn safe?

For a target literal $t$, setting it true is safe if

$$
\mathrm{SAT}(F)\Rightarrow\mathrm{SAT}(F\land t).
$$

A one-dial repair gives a stronger guarantee. For each clause $C=(\neg t\lor a\lor b)$ that could lose its only true literal, the solver must rule out a working key where $t$, $a$ and $b$ are all false.

$$
F\land\neg t\land\neg a\land\neg b
\quad\text{is unsatisfiable}.
$$

If every such test succeeds, changing only the target dial preserves every working key. If the solver cannot certify the repair, it can still look for another way to keep a solution.

In the [nine-dial example](benchmarks/unified/examples/mixed.cnf), the first candidate fails. Unified learns that dials 3 and 4 agree, proves it can set dial 6 to one, then verifies `101101001`. The trace records 26 trial calls, one repair check and zero main search splits.

[Solver source](benchmarks/unified/locklab.cpp) · [Python interface](benchmarks/unified/locklab.py) · [Mathematical rules](benchmarks/unified/#decision-rules)

### Which features helped?

A [separate controlled study](benchmarks/unified/#timed-comparison) compared features within the same C++ engine. It measured median times without a cutoff. Those timings belong to this study alone.

- **100 constructed locks.** Sharing hidden links with the parity equations decided all 50 solvable and 50 impossible locks before a single trial. Restarting after the first failed candidate cost 93,463 main splits in total.
- **2,160 benchmark locks.** Unified made 8.7% fewer main splits than the restart configuration, down from 11,105 to 10,137. Repair proofs added 8,848 internal splits. Median runtime rose 9.8%, from 0.316 to 0.347 ms.
- **720 historical records.** Unified matched every earlier decision. It found keys on all 130 previously missed repair cases and committed a repair on 15 of them. Finding one key and proving a particular turn safe answer different questions.

## Reproduce the work

Use Python 3.12 with assertions enabled. The first demo checks all 32 keys on a five-dial lock and reduces the 69-dial example. It uses only the standard library.

```sh
git clone https://github.com/helenristov/pnp-lab.git
cd pnp-lab
python demo.py 13
```

Run the four newer examples and recompute the combined evidence from the saved data. These commands need only Python. The last one checks every recorded Unified prediction across the five benchmark rounds.

```sh
python -B demo.py 14
python -B demo.py 15
python -B demo.py 16
python -B demo.py 17
python -B experiments/combined/check.py
```

For the full deterministic rerun of Notes 14–17, use `python -B experiments/combined/check.py --full` on Linux or WSL with a C++17 compiler supporting 128-bit integers. The [run guide](RUNNING.md#notes-14-to-17) includes separate commands for the individual studies and browser checks.

Run Unified on Linux or WSL with a C++17 compiler supporting 128-bit integers, such as GCC on x86-64. The [input format](benchmarks/unified/#try-it) accepts normalized DIMACS formulas with 1–128 variables and at most three literals per clause. It uses no external SAT engine.

```sh
python -B benchmarks/unified/locklab.py benchmarks/unified/examples/mixed.cnf --trace
```

Verify both timed studies from the saved logs and recompute the ranking with and without the 40 parity contradictions. These checks need no external solvers.

```sh
python -B benchmarks/unified/check.py --all-logs
python -B benchmarks/unified/competition/sensitivity.py
```

[Full run guide](RUNNING.md) · [Rerun the ten-way benchmark](benchmarks/unified/competition/#reproduce-the-results) · [Check the stress experiment](benchmarks/unified/bound.md#reproduce-the-check) · [Methods and data](experiments/)

## Research papers

The 17 notes are exploratory and have not been peer reviewed. **Mathematics** identifies a formulation, theorem or counterexample. **Solver** emphasizes implementation and measured performance. **Both** connects a specific mathematical claim to an executable test.

| Note and paper | Focus | Main contribution |
| --- | --- | --- |
| [17 · A key before a safe turn](papers/LockLab-Safe-Moves.pdf) | Both | Short proofs, forced values, global parity keys and a restricted lower-bound argument |
| [16 · Coordinated reductions](papers/LockLab-Coordinated-Reductions.pdf) | Both | Simultaneous substitutions, table width and certificates for excluded inputs |
| [15 · Repeated subproblems](papers/LockLab-Repeated-Subproblems.pdf) | Both | Reusing verified blocks and measuring when recognition pays off |
| [14 · Logarithmic choices](papers/LockLab-Logarithmic-Choices.pdf) | Mathematics | A rank guarantee and a family that defeats this route to a universal bound |
| [13 · LockLab Unified](papers/LockLab-Unified.pdf) | Solver | Shared deductions, complete search and the ten-way comparison |
| [12 · How deep is a safe turn?](papers/Safe-Turn-Depth.pdf) | Mathematics | Depth bounds for a specified proof system |
| [11 · The 130 missed repairs](papers/The-130-Missed-Repairs.pdf) | Solver | Which proof heuristics recover missed turns |
| [10 · Compact repairs](papers/Compact-Repairs.pdf) | Mathematics | When finding a short repair requires solving the embedded problem |
| [09 · Safe-turn bounds](papers/Safe-Turn-Bounds.pdf) | Mathematics | Exact worst-case reading cost on one family |
| [08 · One safe turn](papers/One-Safe-Turn.pdf) | Both | Conditional repairs and limits on what a move must read |
| [07 · Where the 41 locks stalled](papers/Examining-41-Locks.pdf) | Solver | Following successful first moves to complete keys |
| [06 · Finding safe choices](papers/Branch-Repair.pdf) | Both | Certifying when one branch suffices |
| [05 · Hidden links](papers/Hidden-Links.pdf) | Solver | Discovering relationships by probing the clauses |
| [04 · Safe groups](papers/Safe-Groups.pdf) | Both | Reducing groups and constructing obstructions |
| [03 · One safe dial](papers/One-Safe-Dial.pdf) | Solver | Testing a small group of assignments before algebra |
| [02 · Algebraic lock](papers/Algebraic-Lock.pdf) | Mathematics | Boolean polynomial systems and degree limits |
| [01 · All-ones orientation](papers/All-Ones-Orientation.pdf) | Mathematics | What relabeling a solution requires |

[Synopsis](SYNOPSIS.md) · [Reproduction guide](RUNNING.md) · [Previous README](archive/) · [Detailed report through Note 13](https://github.com/helenristov/pnp-lab/blob/d83797fffc0b501bdb9cb3c71183e40875b64e62/README.md)

### Why focus on 41 locks?

The solver proved a safe first move on all 41 selected locks. Repairs alone finished 22. Trying pairs of settings found the remaining 19 keys. That gap between one safe move and a complete answer motivated the combined solver. [See the 41 keys](experiments/proof-gaps/results/41-Lock-Keys.csv)

### What the earlier bounds tell us

**Readings.** [Note 9](papers/Safe-Turn-Bounds.pdf#page=5) measured the minimum worst-case number of readings needed to apply a conditional flip on a family with $k$ blocks. Two readings per block suffice and are necessary in the worst case.

$$
n=5k+1,\qquad R(n)=2k=\frac{2(n-1)}{5}.
$$

**Repair size.** [Note 10](experiments/compact-repairs/supplement.md#growing-movement-radius-and-approximation) embeds a formula $H$ with $p$ variables and $m$ clauses inside a solvable lock. Define $D=p+2m+1$. On this $5D$-dial construction, let $\rho$ be the smallest worst-case number of dials a repair must change to reach a fixed target.

$$
\mathrm{SAT}(H)\Rightarrow \rho\le D,
\qquad
\neg\mathrm{SAT}(H)\Rightarrow \rho=2D+1.
$$

Applying a repair of cost at most $D$ to the known all-zero key would reveal a solution of $H$. Finding such a repair can therefore carry the original search problem with it.

**Proof depth.** [Note 12](experiments/depth/proofs.md) measured the largest number of splits on any path in a proof. On its chain of $k$ blocks, the original policy and the best split-and-propagate proof have depths

$$
D_{\mathrm{lab}}(k)=k,\qquad
D_{\min}(k)=1+\lceil\log_2 k\rceil.
$$

On a 50-dial chain, that change reduced the tree from 131,071 nodes to 63. Adding 32 parity equations proved the same turn with zero splits.

Across all eligible strict 3-SAT locks, let $D^\ast(n)$ be the worst-case depth even when we choose the easiest genuine one-dial repair and the best splits. Here a genuine repair requires both starting values to occur in working keys. With only binary splits and unit propagation, [the bound](experiments/depth/proofs.md#1-the-quantity-being-bounded) is

$$
\frac{n-4}{150}-1\le D^\ast(n)\le n-3
\qquad (n\ge386).
$$

This lower bound applies to those proof rules. Unified also uses algebra. [Note 13](papers/LockLab-Unified.pdf) asks how much work it takes to discover useful relationships and finish the entire decision.

## Research references

The [seventeen studies](#research-papers) report the lab’s experiments. The works below explain the mathematical methods, their origins and their limits.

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

## Historical letters

- **Alan Turing to Max Newman, circa 1940.** Turing wrote, [“I am rather puzzled why you draw this distinction between proof finders and proof checkers.”](https://www.cs.virginia.edu/~evans/ctbook/Computability.pdf#page=12) A machine can try candidate proofs in order of length and check each one. If a proof exists, the search eventually finds it. The same idea gives the Lock Lab a brute-force solver that may still check all 2ⁿ keys. Whether 3-SAT can always be solved in polynomial time remains open. See the [King’s College archive](https://turingarchive.kings.cam.ac.uk/correspondence-amtd/amt-d-2) and [*Letters on Logic to Max Newman* in Oxford’s edition](https://academic.oup.com/book/42030/chapter-abstract/355743787) (pp. 212 and 215).
- **John Nash to the NSA, 1955.** Nash conjectured that for sufficiently complex encryption systems the average work of recovering a key could grow exponentially with its length. Read the [declassified NSA scans](https://www.nsa.gov/serve-from-netstorage/Portals/70/documents/news-features/press-room/press-releases/2012/nash-exhibit/nash_letters1.pdf) or Mike Rosulek’s transcription of the [January letters](https://web.engr.oregonstate.edu/~rosulekm/pubs/nash.pdf#page=2), [conjecture](https://web.engr.oregonstate.edu/~rosulekm/pubs/nash.pdf#page=4), [February letter](https://web.engr.oregonstate.edu/~rosulekm/pubs/nash.pdf#page=5) and [NSA replies](https://web.engr.oregonstate.edu/~rosulekm/pubs/nash.pdf#page=8).
- **Kurt Gödel to John von Neumann, March 20, 1956.** Gödel asked how quickly an optimal machine could decide whether a formula has a proof of a given length. Read the [English translation at Carnegie Mellon](https://www.cs.cmu.edu/~sutner/CDM/resources/GoedelvonNeumann.pdf) or the [German text and translation at Charles University](https://www.karlin.mff.cuni.cz/~krajicek/goedel-letter.pdf).

These letters anticipate related questions about computational effort. For the modern formulation and the role of NP-completeness, see [Stephen Cook’s problem description](https://www.claymath.org/wp-content/uploads/2022/06/pvsnp.pdf) and the [Clay Mathematics Institute overview](https://www.claymath.org/millennium/p-vs-np/).
