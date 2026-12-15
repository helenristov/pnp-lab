# Boolean Lock Lab · P vs NP

[Try the interactive lock](https://boolean-lock-lab.helen-ristov.chatgpt.site/) · [Solver benchmark](benchmarks/) · [Run the code](#reproduce-the-work) · [13 research notes](#research-papers) · [Proof depth](#how-deep-must-a-proof-go) · [Results](#experimental-results) · [Open questions](#what-remains-open) · [README archive](archive/) · [References](#research-references) · [Historical letters](#historical-letters)

## LockLab Unified

[Note 13 · How many choices remain?](papers/LockLab-Unified.pdf) · [Mathematical argument](benchmarks/unified/bound.md) · [All ten results](benchmarks/unified/competition/) · [Download scorecard](https://raw.githubusercontent.com/helenristov/pnp-lab/main/benchmarks/unified/competition/results/Lock-Lab-Scorecard.html) · [Run Unified](RUNNING.md#locklab-unified)

**Unified ranked first of ten by mean PAR-2 at 0.471 ms on this run.** It solved **2,160 of 2,160 locks** in each of five shuffled rounds. Every round produced 1,095 verified keys and 1,065 correct impossibility decisions. All 10,800 Unified calls finished within the one-second limit.

| Configuration | All 2,160 · mean PAR-2 | 40 impossible parity · mean | Other 2,120 · mean | All 2,160 · median |
| --- | ---: | ---: | ---: | ---: |
| LockLab Unified | 0.471 ms | 0.201 ms | 0.476 ms | 0.443 ms |
| Glucose 4.2.1 | 0.493 ms | 10.900 ms | 0.297 ms | 0.278 ms |
| MiniSat 2.2 | 0.686 ms | 22.923 ms | 0.266 ms | 0.248 ms |
| LockLab: Parity + Direct | 1.114 ms | 0.286 ms | 1.130 ms | 1.047 ms |

Lower is better. PAR-2 averages all five rounds, charging 2,000 ms per timeout or unknown. All four methods above finished every call. The last column takes the median of each lock’s five times and then the median across locks.

**Why the ranking changes.** Glucose had the lower median time on **2,090 of 2,160** locks. On the 40 impossible parity locks, Unified averaged **0.201 ms** per call and Glucose averaged **10.900 ms**. Those 40 cases reverse the order of the means. Excluding them puts MiniSat first at 0.266 ms, Glucose second at 0.297 ms and Unified third at 0.476 ms. [Reproduce this calculation](benchmarks/unified/competition/#sensitivity-to-the-test-mix).

Unified combines LockLab’s own parity equations, hidden links, local deductions, bounded repairs and complete search. External solvers run independently as competitors. These small problems were known during development. The ranking depends on the test mix, the machine and the cost of each solver’s interface.

### The potential breakthrough to test

**Can we prove which choices can be removed before searching?** On a constructed 69-dial lock, Unified repeatedly checked the same five-dial contradiction. Replacing dials proven equal with a single representative reduced 228 clauses to 20 and **65,535 main search splits to zero**. The same preprocessing pass changed none of the 2,160 benchmark inputs. We tested it separately from the timed solver.

The research priority is to [bound the independent choices left after simplification](#how-many-independent-choices-remain). The combined solver lets us find examples that defeat a proposed bound. The mathematical challenge is to include the cost of discovering the relationships and cover every solvable and impossible input.

### LockLab: Parity + Direct

[Parity + Direct](benchmarks/#earlier-comparison) solved all 2,160 locks in every round. It ranked third of nine at 1.148 ms in the original run and fourth of ten at 1.114 ms in the new one. Unified had the lower five-run median on all 2,160 locks in the new comparison. The implementation also changed, so the [controlled study](benchmarks/unified/#timed-comparison) measures the effect of adding rules within the same engine.

## Summary

**Can we tell which dial is safe to turn before we know a working key?** Sometimes we can. Two dials at opposite ends of a lock might always disagree, even when no single rule requires it. Proving that single fact can tell us that a third dial is safe to turn either way.

The Boolean Lock Lab studies how to discover these relationships from the rules of a 3-SAT puzzle. Three findings changed the direction of the project.

- **A broader search recovered 130 missed repairs.** Choosing from all dials recovered 126 at the old depth limit. Raising the limit from eight splits to nine recovered the last four. [See the cases](experiments/one-dial/data/missed-130.csv).
- **A short rule can be hard to discover.** Storing a working key gives a compact repair. A polynomial-time procedure that finds a fixed-target repair from the clauses alone on every solvable lock would establish P = NP. [See the reduction](experiments/compact-repairs/supplement.md).
- **The proof rules matter.** On one 50-dial lock, a better split reduced a proof from 131,071 nodes to 63. Combining parity equations proved the same turn without branching. Other locks require deep branching proofs even with the best split choices. [Read Note 12](papers/Safe-Turn-Depth.pdf).

**[Safe-turn test](#the-five-remaining-misses-and-a-new-test).** Of 100 new locks, 89 had a genuine one-dial repair. The revised method certified a turn for all 89, up from 86, with 6.79 times as many search node visits. These are first moves. A complete solver still has to find a key or prove that none exists.

**[P versus NP remains open](#what-would-settle-the-question).** These exploratory studies establish limits for specific methods and report experiments on finite samples. They have not been peer reviewed.

## How the lock works

A dial is a Boolean variable, a key is a complete assignment, and a lock is a list of clauses. Each clause offers three alternatives. The lock opens when at least one alternative in every clause is true. Shared dials connect the rules.

For example, the clause

$$
x_1 \lor \neg x_2 \lor x_3
$$

fails only when the first three dials read `010`. On a 12-dial lock, the other nine can take any values. That single clause therefore rules out $2^9=512$ of the $2^{12}=4{,}096$ possible keys. Clauses can rule out overlapping sets, so we cannot simply add up their counts.

Checking a proposed key takes at most $3m$ literal tests for $m$ clauses. Finding one requires a set of choices that works across all the clauses. Exhaustive search can visit all $2^n$ assignments. That count alone gives no lower bound on the work of a smarter solver.

**Why not set everything to 1?** The [three-dial example](experiments/branch-repair/examples/three.cnf) rejects both `000` and `111`, yet the other six keys work. More generally, a single clause can exclude any proposed universal key by choosing its signs. Relabeling a different set of dials for each lock can make a solution read all ones. Reversing those labels gives the original key, so finding the right labels already solves the puzzle.

### Three different guarantees

| Guarantee | Meaning on a solvable lock |
| --- | --- |
| Forced setting | Every working key already has that setting. |
| Safe setting | At least one working key remains possible after committing to that setting. |
| Genuine one-dial repair | Both settings occur among working keys. Changing only that dial to the chosen value preserves every working key. |

The [six-dial ring](experiments/safe-groups/instances/equal6.cnf) has exactly two keys, `000000` and `111111`. Either choice for the first dial is safe. Neither is forced. Changing the first bit of `000000` produces `100000`, which fails. The reverse change fails on `111111` too. The ring is solvable even though no genuine one-dial repair exists.

## The solver and its mathematical rules

Let $F$ be the remaining formula. A setting $x_i=b$ is safe if

$$
\mathrm{SAT}(F) \Rightarrow \mathrm{SAT}(F|_{x_i=b}).
$$

In a configuration system, this asks whether committing to an option still allows a valid configuration. A one-dial repair guarantees that every existing configuration survives the change without adjusting any other settings.

The studies use several solvers. The steps below describe how their main ideas fit together.

1. **Propagate.** If only one alternative remains in a clause, it must hold. A clause with no remaining alternative is a contradiction. A trial that leads to a contradiction rules out that trial.
2. **Look for a repair.** Show how any working key on the opposite side could be changed into a working key on the chosen side. Some proofs change one dial. Others change a group or use the values of other dials to choose what to flip.
3. **Prove the vulnerable clauses survive.** For a target literal $t$, only clauses containing $\neg t$ can lose a true literal when we make $t$ true. A one-dial repair works exactly when every such clause passes the test below.
4. **Check the result.** Verify any complete key against the original clauses. Report `SAT` for a verified key, `UNSAT` for a proof that no key exists, and `UNKNOWN` if the search budget runs out. Only `UNKNOWN` leaves that decision unresolved.

For each threatened clause $C=(\neg t\lor a\lor b)$, the one-dial test is

$$
F \models (a\lor b)
\quad\Longleftrightarrow\quad
F\land\neg t\land\neg a\land\neg b\ \text{is unsatisfiable}.
$$

**Example.** In [case additional-027](experiments/one-dial/data/missed-130.csv), the only clause threatened by turning dial 57 off is $(x_{27}\lor x_{35}\lor x_{57})$. Either of the first two dials can be off, but they can never both be off. Their relationship protects the clause. Run `python demo.py 11` to see the proof. A separate audit checks that both starting values actually occur.

## How deep must a proof go?

[Note 12](papers/Safe-Turn-Depth.pdf) counts a **split** each time a proof tries both values of an unset dial. Forced settings cost zero splits. Depth is the most splits on any path to a contradiction. Tree size counts all proof nodes. Discovery work also includes failed attempts.

### One lock, three proofs

In the [50-dial example](experiments/depth/data/chain50.cnf), 32 equations connect the end dials $s$ and $t$. Adding the equations modulo two cancels every internal dial because it appears twice. The remaining equation is $s\oplus t=1$, which means exactly one end is on. Now look at the only two clauses involving the target $u$.

$$
(s\lor t\lor\neg u)\land(\neg s\lor\neg t\lor u)
$$

One end is on, so the first clause passes. One end is off, so the second passes. Either value of $u$ works on every key.

| Method for the same turn | Longest path | What the proof used |
| --- | ---: | --- |
| Note 11 clause score | 16 splits | 131,071 tree nodes |
| Split near the middle of the chain | 5 splits | 63 tree nodes, found in 191 recursive calls |
| Combine parity equations | 0 splits | 32 equations extracted from the clauses and added modulo two |

The [parity checker](experiments/depth/parity_proof.py) found both turns on all 120 shuffled constructions, including examples with 3,074 dials. It found **no complete four-clause parity groups** in the 600 random formulas from Notes 11 and 12. That specific pattern has limited reach. Other relationships may still be present.

### What grows with the number of dials?

| Quantity | Bound | Scope |
| --- | --- | --- |
| Possible keys | $2^n$ | Every lock with $n$ Boolean dials, before applying clauses |
| Readings to apply a conditional flip | $R(n)=2(n-1)/5$ | Exact worst-case minimum in the Note 09 family with $n=5k+1$ |
| Splits on a chain | $D_{\mathrm{lab}}=k$ and $D_{\min}=1+\lceil\log_2 k\rceil$ | Note 11 policy and optimal proof on the Note 12 family with $n=3k+2$ |
| Worst-case minimum proof depth | $D^\ast(n)=\Theta(n)$ | Eligible strict 3-SAT locks, using only binary splits and unit propagation |

**Why the chain gets easier.** One well-chosen connector divides the chain in half. Each answer leaves one inconsistent half to refute. More generally, join two dials in a graph when they share a clause. Suppose every induced subgraph can be separated into components of at most half its size by removing at most $b$ dials. On a test with $r$ remaining variables, the resulting proof has depth at most $b\lceil\log_2(r+1)\rceil$. For fixed $b$, finding these separators and checking the components takes polynomial work. [Constructive argument](experiments/depth/proofs.md#6-a-sufficient-condition-for-finding-shallow-proofs)

**Why choosing better dials has a limit.** For a given turn, use the shortest possible proof for each threatened clause and take the largest of those depths. Pick the easiest genuine turn on each lock. Then take the worst case over all eligible locks of size $n$ with three distinct dials per clause. Note 12 derives the following bound for that quantity, for $n\ge386$.

$$
\frac{n-4}{150}-1 \ \le\ D^\ast(n)\ \le\ n-3.
$$

Three distinct dials are fixed by the initial test, giving the upper bound. For the lower bound, a more densely connected parity graph forces many splits where **both** answers must still be explored. A [separate counting argument](experiments/depth/proofs.md#4-a-linear-barrier-independent-of-pivot-choice) gives exponentially many leaves for these proof trees. A single long path alone would not imply that result. The bound applies to this proof system. Algebraic deductions can bypass it.

## How much information does a safe turn need?

A conditional repair reads other dials on a hypothetical working key. It leaves those dials unchanged and chooses a set of bits to flip. In the [18-dial example](experiments/conditional-repairs/final/challenge.cnf), dial 4 tells us which bits must change together to turn dial 1 on. Once we prove the rule covers every working key, we can commit to dial 1 even before we have a key.

![Two checked repairs for the 18-dial lock. If dial 4 is off, 000000000 becomes 101011110. If it is on, 011110101 becomes 101110011. Both keep the suffix 110110000.](experiments/conditional-repairs/turn.svg)

On a [27-dial lock](experiments/conditional-repairs/final/barrier.cnf), turning dial 18 on requires three readings if we choose all questions in advance. [Note 09](papers/Safe-Turn-Bounds.pdf) brings that down to two by adapting the second question. Read dial 1 first. If it is off, read dial 21. Otherwise read dial 27.

For the separate family with $k$ five-dial blocks and one shared switch, each block needs to know whether two inputs differ. Two readings per block always suffice, and on the hardest key one reading per block cannot distinguish the needed changes. The [proof](papers/Safe-Turn-Bounds.pdf#page=5) also rules out a cheaper target. With 101 dials, 40 readings and 20 XOR comparisons generate over a million possible flip patterns. This measures the cost of applying a known rule. Discovering it is a separate problem. On a [four-dial counterexample](experiments/safe-turns/data/core.cnf) with six working keys, no conditional flip rule of this kind exists.

### Can we discover a compact repair?

Allow the repair to change other dials, including any it inspects. If we already know a working key $w$, select one setting $t$ in that key. Keep any working input that already has $t$ and replace any other input with $w$. This gives a circuit of size $O(n)$. It contains a solution.

[Note 10](papers/Compact-Repairs.pdf) also asks how few dials a repair can change. In a constructed lock with a known all-zero key, hide a formula $H$ with $p$ variables and $m$ clauses. Let $D=p+2m+1$ and use $5D$ dials. Write $\rho$ for the smallest worst-case number of changed dials over all fixed-target repairs.

$$
H\ \text{solvable}\ \Rightarrow\ \rho\le D
\qquad
H\ \text{impossible}\ \Rightarrow\ \rho=2D+1.
$$

On this family, applying a repair with budget $D$ to the zero key reveals a solution of $H$ whenever one exists. Even starting with a key can leave a hard discovery problem. [Proof and construction](experiments/compact-repairs/supplement.md)

## Experimental results

The studies ask two different questions. Did the solver **decide the whole lock**? Could it **prove one useful turn**? Some studies reuse earlier cases, so adding their sample sizes would double-count inputs.

### Complete keys and impossibility proofs

[Hidden Links](papers/Hidden-Links.md) recovered 24 deliberately hidden groups in a 1,152-dial lock with 11,520 clauses. On [1,500 random formulas](experiments/hidden-links/results/trials.csv), the one-split method found 999 keys, proved 251 impossible and left 250 unresolved. It missed all 2,229 linked pairs in the 64-dial subset. The later studies explored what to do when those relationships were hard to find.

### Why focus on 41 locks?

[Note 07](papers/Examining-41-Locks.pdf) certified a first move on all 41 selected locks. Repairs alone finished 22. Trying pairs then found the remaining 19 keys. That gap led to another discovery. Proof attempts sometimes encountered complete keys that the solver discarded. [Note 08](papers/One-Safe-Turn.pdf) kept and verified them immediately.

| Note 08 sample | SAT | UNSAT | UNKNOWN | Calls keeping keys | Direct search calls |
| --- | ---: | ---: | ---: | ---: | ---: |
| [120 earlier stopping points](experiments/conditional-repairs/final/captured.csv) | 116 | 4 | 0 | 33,759 | 1,117 |
| [100 new formulas](experiments/conditional-repairs/final/new.csv) | 92 | 8 | 0 | 66,665 | 1,209 |
| **Combined** | **208** | **12** | **0** | **100,424** | **2,326** |

Both methods decided all 220. Keeping keys reduced calls to the shared reasoning routine by 79.5% on the earlier sample compared with trying pairs after repairs. Direct search used far fewer calls. Each call can cost a different amount of time.

### The 130 missed repairs

Notes 10 and 11 counted a success if a full scan certified at least one genuine one-dial repair. The earlier search chose a split from one short clause. The revised search scored every unset dial.

| Sample | Solvable | Eligible | Earlier rule, depth 8 | All dials, depth 8 | All dials, depth 9 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 300 original, 64 dials | 269 | 266 | 136 | 262 | 266 |
| 100 fresh, 64 dials | 88 | 88 | 44 | 87 | 87 |
| 100 fresh, 80 dials | 92 | 89 | 31 | 72 | 85 |

[Of the 130 original misses](experiments/one-dial/data/missed-130.csv), **79** admitted a repair where a forced literal protected each threatened clause. The other **51** required at least one pair of alternatives that could vary individually yet never fail together. Scoring all dials recovered 126 cases at depth eight and all 130 at depth nine.

Trying targets with the fewest threatened clauses first produced an early genuine certificate before any satisfying branch on **32 of 130**. A proof found later in a scan may be too late to help find the first key. [All 500 records](experiments/one-dial/data/cases.csv) · [Search and audit](experiments/one-dial/)

### The five remaining misses and a new test

Note 11 reached **172 of 177** eligible fresh locks. On the five misses, Note 12 tried the second-ranked dial whenever the first choice exhausted the depth budget. This recovered all five at depth nine. Those examples informed the method, so the next comparison used **100 new 80-dial locks**. The independent audit found 89 solvable, all with a genuine repair, and 11 impossible.

| Policy | Eligible locks reached | Nodes visited across all 100 |
| --- | ---: | ---: |
| Original, depth 9 | 86 of 89 | 1,316,105 |
| Retry, depth 9 | 89 of 89 | 8,935,331 |
| Original, depth 10, follow-up | 88 of 89 | 1,829,705 |
| Original, depth 11, follow-up | 89 of 89 | 2,176,036 |

The retry recovered three more cases at **6.79 times** the node visits. Raising the original cap to 11 achieved the same coverage with fewer visits in this sample. We added the higher caps after the planned comparison. Counts include failed searches and exclude the independent audit. They establish no general speedup. [Plan](experiments/depth/protocol.md) · [Per-lock results](experiments/depth/data/comparison.csv) · [Higher caps](experiments/depth/data/extra.csv) · [Proofs and raw logs](experiments/depth/data/)

### What did the combined solver change?

In a separate [six-configuration experiment](benchmarks/unified/#timed-comparison) we measured median time without a cutoff. These times belong to that experiment alone.

- **80 mixed locks.** Keeping the parity equations after the first candidate failed reduced main splits from 497 to 456. Median time rose from 0.289 to 0.315 ms.
- **2,160 benchmark locks.** With all the rules enabled, Unified used 10,137 main splits against 11,105 for a restart in the same engine. That saved 8.7% of main splits. It also made 8,848 splits inside repair proofs. Median time rose 9.8%, from 0.316 to 0.347 ms.
- **100 constructed controls.** Sharing hidden links with the parity equations resolved all 50 solvable and 50 impossible inputs before any trial. Restart needed 93,463 main splits in total. Local implications with retained parity also avoided main splits, using 124 trials.
- **720 earlier records.** All decisions matched. Unified found a key on each of the 130 earlier misses and committed a repair on 15. Finding a key and proving a particular dial safe are different tests. [Replay](benchmarks/unified/results/history.csv)

### How many independent choices remain?

[Note 9](papers/Safe-Turn-Bounds.pdf) measured readings needed to apply a conditional flip. [Note 12](papers/Safe-Turn-Depth.pdf) measured depth in a particular proof system. [Note 13](papers/LockLab-Unified.pdf) asks about total work to reach a correct decision.

Take five dials and require every triple to contain both a zero and a one. At least three of the five dials must agree, so no assignment can work. Add $k$ groups of four equal dials. Each group can be `0000` or `1111`. Neither choice changes the contradiction. Even when redundant clauses connect the groups, this solver’s branching rule tries both settings of every group for $k\ge3$. With $n=5+4k$ dials, its main split count is exactly

$$
S(k)=2^k-1=2^{(n-5)/4}-1.
$$

Each extra group makes two copies of the same remaining task. A separate pass proves the equalities and rewrites the clauses. The groups then disappear, leaving the same five-dial core at every size. At 69 dials the simplified solver still needed 14 trials and six repair checks, plus preprocessing. This is an exact count for one policy on one family. [Derivation and all 34 tests](benchmarks/unified/bound.md) · [Download the interactive example](https://raw.githubusercontent.com/helenristov/pnp-lab/main/benchmarks/unified/LockLab-Unified.html)

**The proposed bound.** Let $N$ be the encoded input length. Suppose a polynomial-time procedure can reduce every input to $r$ free Boolean choices whose completions cover every possible solution, with polynomial work to test a completion and reconstruct a key. For a fixed constant $c$,

$$
T(N)\le \mathrm{poly}(N)\,2^r,
\qquad r\le c\log_2 N\quad\Longrightarrow\quad 2^r\le N^c.
$$

For independent pieces we can add their search costs. If a piece has $v$ dials and its consistent parity equations have rank $q$, then $v-q$ bits describe all candidates that satisfy those equations. The [conditional proof](benchmarks/unified/bound.md#the-bound-worth-extending) also allows branching on a constant number of shared dials when that splits the piece into parts at most half its size. No proof establishes such coverage for arbitrary 3-SAT.

## What would settle the question?

### Why 3-SAT is NP-complete

**P** consists of decision problems solvable deterministically in polynomial time. **NP** consists of those whose yes answers have polynomial-size certificates checkable in polynomial time. A working key certifies 3-SAT. In the other direction, the Cook–Levin theorem reduces every problem in NP to SAT. Introducing helper variables lets us replace long clauses with triples while preserving satisfiability and keeping the growth polynomial. Those two facts make 3-SAT NP-complete. [Worked reduction](https://github.com/helenristov/pnp-lab/blob/48ae1fcb05aeca8dc579ecc6b17f02b893625eef/README.md#why-3-sat-is-np-complete)

### What remains open

**To establish P = NP by this route**, give one deterministic procedure that runs in polynomial time on every input and chooses a safe setting of an unset dial whenever the remaining formula is solvable. It must handle the shorter clauses created by earlier choices. Repeat at most $n$ times, then check the key. A solvable input keeps at least one solution at every step. An impossible input can never pass the final check. Conversely, a polynomial-time SAT decision procedure could test each proposed setting and recover a key.

Three obstacles remain.

1. **Coverage.** Some solvable locks have no genuine one-dial repair. We need a provably safe alternative whenever this happens.
2. **Discovery cost.** Count failed trials, preprocessing and proof construction. A small final proof can still take a long time to find.
3. **Completion.** Guarantee progress on every remainder and a correct decision in polynomial time even on impossible inputs. A cap that can return `UNKNOWN` leaves a gap.

**To establish P ≠ NP**, a lower bound would have to rule out every deterministic polynomial-time algorithm for an NP problem. The tree lower bound here leaves stronger algorithms available. Even a faster exponential search would still leave the polynomial-time question open.

**Next experiment.** Measure how many free bits remain in each connected piece after proving and substituting links. Look for families where the pieces stay large and the equations leave too many choices. Include the cost of failed attempts, and test the same fixed procedure on unseen problems.

## Reproduce the work

Use Python 3.12 with assertions enabled. The demos and saved-result checks use the standard library. Run the benchmark checker on Linux or WSL.

```sh
git clone https://github.com/helenristov/pnp-lab.git
cd pnp-lab
python demo.py 13
python verify.py
python -B benchmarks/compare_unified.py
python -B benchmarks/unified/competition/sensitivity.py
```

The demo checks all 32 keys on the five-dial example and reduces the 69-dial lock. Use `python demo.py` for all thirteen studies or `python demo.py 12` for three proofs on the same chain. The last two commands verify 108,000 calls and show how the ranking changes with the input mix.

For a new solve, install a C++17 compiler with 128-bit integer support, such as GCC on x86-64 Linux. The prototype accepts up to 128 dials. It requires no third-party SAT solver.

```sh
python -B benchmarks/unified/locklab.py benchmarks/unified/examples/mixed.cnf --trace
python -B benchmarks/unified/check.py --replay
```

[Full run guide](RUNNING.md) · [Rerun ten configurations](benchmarks/unified/competition/#reproduce-the-results) · [Earlier benchmark](benchmarks/#earlier-comparison) · [Experiments](experiments/) · [Research synopsis](SYNOPSIS.md) · [Earlier README editions](archive/)

## Research papers

| Study | What changed | Reproduce |
| --- | --- | --- |
| 01 · [All-Ones Orientation](papers/All-Ones-Orientation.pdf) | A successful relabeling gives a working key. | [Orientation](experiments/algebraic/orientation.py) |
| 02 · [Algebraic Lock](papers/Algebraic-Lock.pdf) | Combining equations exposed relationships hidden from local tests. | [Algebra](experiments/algebraic/) |
| 03 · [One Safe Dial](papers/One-Safe-Dial.pdf) | Three trial dials resolved two algebraic stalls. A 28-dial example remained. | [Probing](experiments/safe-dial/) |
| 04 · [Safe Groups](papers/Safe-Groups.pdf) | Group choices solved the 28-dial example. A five-dial limit stalled on a six-dial ring. | [Groups](experiments/safe-groups/) |
| 05 · [Hidden Links](papers/Hidden-Links.pdf) | The detector recovered every pairwise equality in the ring. | [Links](experiments/hidden-links/) |
| 06 · [Finding Safe Choices in 3-SAT](papers/Branch-Repair.pdf) | A repair can justify a setting even when both values are possible. | [Repairs](experiments/branch-repair/) |
| 07 · [Where the 41 Locks Stalled](papers/Examining-41-Locks.pdf) | A first certified move still left 19 of 41 cases needing another method. | [41 keys](experiments/proof-gaps/results/41-Lock-Keys.csv) |
| 08 · [One Safe Turn](papers/One-Safe-Turn.pdf) | Conditional flips protected solutions. Checking keys found along the way reduced work. | [Experiments](experiments/conditional-repairs/) |
| 09 · [The Information Cost of a Safe Turn](papers/Safe-Turn-Bounds.pdf) | Adaptive questions saved a reading. A separate family gave an exact linear bound. | [Code](experiments/safe-turns/) · [ZIP](downloads/Safe-Turn-Experiments.zip) |
| 10 · [Can we discover a compact repair?](papers/Compact-Repairs.pdf) | Storing a key gives a short repair. Discovering one from scratch is the hard part. | [Code](experiments/compact-repairs/) · [ZIP](downloads/Compact-Repair-Experiments.zip) |
| 11 · [The 130 Missed Repairs](papers/The-130-Missed-Repairs.pdf) | All 130 earlier misses were recovered. Five eligible fresh inputs remained. | [Code](experiments/one-dial/) · [ZIP](downloads/One-Dial-Experiments.zip) |
| 12 · [How Deep Is a Safe Turn?](papers/Safe-Turn-Depth.pdf) | A second split choice recovered the five. The proof model still has a linear worst-case depth bound. | [Code](experiments/depth/) · [Proof](experiments/depth/proofs.md) · [ZIP](downloads/Depth-Experiments.zip) |
| 13 · [How many choices remain?](papers/LockLab-Unified.pdf) | Unified combines the lab methods. A separate substitution test removes exponentially repeated work on a constructed family. | [Solver](benchmarks/unified/) · [Proof](benchmarks/unified/bound.md) · [Benchmarks](benchmarks/unified/competition/) |

[All papers](papers/) · [Paper source](papers/source/) · [Experiment folders](experiments/) · [Archived reports](archive/)

## Research references

The [thirteen studies](#research-papers) report the lab’s experiments. The works below explain the mathematical methods, their origins and their limits.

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

## Historical letters

- **Alan Turing to Max Newman, circa 1940.** Turing wrote, [“I am rather puzzled why you draw this distinction between proof finders and proof checkers.”](https://www.cs.virginia.edu/~evans/ctbook/Computability.pdf#page=12) A machine can try candidate proofs in order of length and check each one. If a proof exists, the search eventually finds it. The same idea gives the Lock Lab a brute-force solver that may still check all 2ⁿ keys. Whether 3-SAT can always be solved in polynomial time remains open. See the [King’s College archive](https://turingarchive.kings.cam.ac.uk/correspondence-amtd/amt-d-2) and [*Letters on Logic to Max Newman* in Oxford’s edition](https://academic.oup.com/book/42030/chapter-abstract/355743787) (pp. 212 and 215).
- **John Nash to the NSA, 1955.** Nash conjectured that for sufficiently complex encryption systems the average work of recovering a key could grow exponentially with its length. Read the [declassified NSA scans](https://www.nsa.gov/serve-from-netstorage/Portals/70/documents/news-features/press-room/press-releases/2012/nash-exhibit/nash_letters1.pdf) or Mike Rosulek’s transcription of the [January letters](https://web.engr.oregonstate.edu/~rosulekm/pubs/nash.pdf#page=2), [conjecture](https://web.engr.oregonstate.edu/~rosulekm/pubs/nash.pdf#page=4), [February letter](https://web.engr.oregonstate.edu/~rosulekm/pubs/nash.pdf#page=5) and [NSA replies](https://web.engr.oregonstate.edu/~rosulekm/pubs/nash.pdf#page=8).
- **Kurt Gödel to John von Neumann, March 20, 1956.** Gödel asked how quickly an optimal machine could decide whether a formula has a proof of a given length. Read the [English translation at Carnegie Mellon](https://www.cs.cmu.edu/~sutner/CDM/resources/GoedelvonNeumann.pdf) or the [German text and translation at Charles University](https://www.karlin.mff.cuni.cz/~krajicek/goedel-letter.pdf).

These letters anticipate related questions about computational effort. For the modern formulation and the role of NP-completeness, see [Stephen Cook’s problem description](https://www.claymath.org/wp-content/uploads/2022/06/pvsnp.pdf) and the [Clay Mathematics Institute overview](https://www.claymath.org/millennium/p-vs-np/).
