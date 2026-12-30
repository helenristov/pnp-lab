# Methods and results

[Overview](../README.md) · [Research notes](../research-notes/) · [Local and algebraic commands](algebraic/README.md) · [Probe and exact commands](safe-dial/README.md) · [Safe groups and counterexamples](safe-groups/README.md) · [Hidden links](hidden-links/README.md) · [Safe choices](branch-repair/README.md) · [Stalled locks](proof-gaps/) · [Conditional repairs](conditional-repairs/) · [Adaptive repairs](safe-turns/) · [Compact repairs](compact-repairs/) · [One-dial repairs](one-dial/) · [Proof depth](depth/) · [Unified solver](../benchmarks/unified/) · [Exception patterns](exception-choices/) · [Signed search](overlapping/) · [Concealed groups](concealed/) · [Rules between groups](reductions/) · [Screening](screening/) · [Run guide](../RUNNING.md)

**SAT** means the solver produced a complete key that passes every original clause. **UNSAT** means it established that no key exists. **UNKNOWN** means the particular procedure stopped without deciding. In particular, a failed greedy choice can only rule out that attempt.

[Mathematical results](../README.md#3-breakthroughs-and-key-insights) · [Solver precision and coverage](combined/) · [Head-to-head comparison](../benchmarks/reuse/) · [Notes 18–19](../RUNNING.md#notes-18-and-19)

## Twenty-two questions about the same rules

### 1. Can local clues determine which labels to flip?

[orientation.py](algebraic/orientation.py) lists the assignments to each group of `k` variables containing a whole clause. It keeps the assignments compatible with the internal clauses and the XOR equations derived so far. It records parities that never change and pairs of parity values that never occur. An implication graph combines these facts across groups. Gaussian elimination over the two-element field combines the resulting equations. The solver repeats while their rank increases, then tests a candidate.

The 16-clause [lab](algebraic/results/lab.cnf) and 22-clause [twin](algebraic/results/twin.cnf) both have exactly one key, `010110101101`. At `k = 3` the procedure solves the first and stalls on the second. At `k = 4` it solves both. Note 01 gives a separate argument for why any fixed local group size can miss contradictions.

### 2. Can the equations reveal more when combined globally?

[algebraic_lock.py](algebraic/algebraic_lock.py) works modulo two. Let `mᵢ` indicate whether we flip dial `i`. To display all ones, its original value must be `xᵢ = 1 + mᵢ`. A positive literal fails when `mᵢ = 1`. A negative one fails when `1 + mᵢ = 1`. A clause passes exactly when the product of its failure indicators is zero. For example,

`x₁ OR NOT x₂ OR x₃` becomes `m₁ · (1 + m₂) · m₃ = 0`.

Each distinct square-free product through degree `d` gets a column, including the constant. Elimination adds rows by XOR. The algorithm multiplies lower-degree rows by variables and reduces repeated powers using `mᵢ² = mᵢ` until the span stops growing. Deriving `1 = 0` from the unconditioned rules proves impossibility.

A **direct** candidate solves the linear rows with free flips set to zero. **Conditioned** completion tries flips in index order while maintaining consistency of the product columns. Some consistent column values correspond to no genuine key. Both methods check their output against the input. Full degree would use 2ⁿ columns.

### 3. Can testing a few dials make one safe move possible?

[probe.py](safe-dial/probe.py) tries groups of zero through three unset dials in size order, then lexicographic order. For each setting it simplifies the original clauses, derives degree-three consequences and tries both bit preferences for candidate recovery. A contradiction closes only that branch. A verified key ends the search. If all branches for a group contradict, the formula is impossible. If every surviving branch agrees on a group member, that setting is forced and the search restarts. Otherwise the procedure can return `UNKNOWN`.

The three limits measure different things. `k` counts variables in a local truth table. `d` limits the degree of a product. The probe budget counts the variables assigned before algebra runs. The strict panel test in the [main example](../RUNNING.md#try-the-shortcut) requires each branch to contradict or force every remaining bit. The automatic probe can also accept a verified candidate or commit a single forced bit.

### 4. Can a group settle its own rules?

An [autarky](safe-groups/safe_groups.py) sets a group of dials so that every rule mentioning the group already passes. Any solution of the remaining rules extends by restoring that group. The search tries each starting dial in both positions, then repairs the first touched rule lacking a true assigned literal. That rule has at most two unassigned dials. A group limit of k therefore costs at most 2n(2ᵏ − 1) partial choices per search, with polynomial work per choice. Limit one is repeated pure-literal elimination, which sets a dial appearing with only one sign.

[Note 04](../research-notes/LockLab-Note-04.pdf) also tests a different condition. A group may be left unset if every possible setting of the outside dials admits an inside response that satisfies all touched rules. The [combined solver](safe-groups/solve.py) first looks for [parity equations](safe-groups/parity.py), then [components with small boundaries](safe-groups/boundary.py), then fixed groups and individual deferred dials. A separate, optional probe can try the remaining formula. The random comparison excludes that probe.

These tests answer a stronger question than whether some key survives a choice. The [six-dial ring](safe-groups/instances/equal6.cnf) illustrates the gap. An exhaustive check of all 64 strings gives two keys. Either value on any one dial preserves one key, but the combined reductions with a fixed-group limit of five leave all 12 clauses. At six the solver finds `000000`. See the [commands and recorded results](safe-groups/README.md#where-the-shortcut-breaks).

### 5. Can we discover which dials must move together?

[Hidden Links](../research-notes/Hidden-Links.md) tests individual settings and pairs. It keeps the clauses that simplify to at most two literals, looks for a contradiction in their implication graph and learns a short rule from each failed test. Mutual reachability in the graph of proved rules exposes equalities and oppositions. [The main solver](hidden-links/links.py) substitutes those relationships and repeats. [The optional split](hidden-links/condition.py) runs both settings of one more dial after a stall. A relationship must hold in every non-refuted case.

In a pure 3-CNF with each pair of variables occurring at most once, each initial pair test reduces to at most two matchings and possibly a separate unit. Every such short formula is satisfiable. [The 255-dial experiment](hidden-links/results/projective255.json) exposes this failure and shows how one split recovers two complementary keys. [The replay](hidden-links/replay.py) proves uniqueness inside each branch. This is a limitation of a specific test.

### 6. Can we certify a choice that some keys violate?

[Finding Safe Choices in 3-SAT](../research-notes/LockLab-Note-06.pdf) tries each literal and gathers its consequences under unit propagation or failed-literal elimination. If none of the trials proves a setting impossible or satisfies the formula, the [solver](branch-repair/solver.py) considers overwriting each inferred group in turn. A shortened clause must survive on every old key with the opposite trial setting. The solver checks this by looking for a contradiction when all the remaining alternatives are false. An accepted block preserves satisfiability but may discard keys. See the [algorithm and proof](branch-repair/README.md#algorithm-in-standard-notation).

### 7. Can a stronger proof or a second trial resolve the remaining cases?

[Where the 41 Locks Stalled](../research-notes/LockLab-Note-07.pdf) resumes exactly the commitments saved when Note 06 stopped. For each clause that a proposed repair shortens, try to refute a potential failure. If propagation stalls, split on the most frequent remaining dial and require both branches to contradict. Limit this extra recursion separately for every clause. At a new stall, try all settings of each pair of remaining dials, stopping as soon as propagation covers all clauses. This last step searches for a complete key. A partial result is discarded.

The [algorithm and controls](proof-gaps/README.md#exact-definitions) explain how the proof and search budgets differ. The [direct comparison](proof-gaps/controls.py) instead branches to find any working key and stops at the first one. A separate [exact audit](proof-gaps/exact.py) classifies proposals and counts keys after the solver runs.

### 8. Can a repair depend on other dials?

[One Safe Turn](../research-notes/LockLab-Note-08.pdf) tests an overwrite selected by another bit, a one-helper change triggered by a broken clause, and a choice of XOR masks indexed by unchanged dials. For the last method with a fixed set of questions, the exact minimum number of dials read is one on the [18-dial challenge](conditional-repairs/final/challenge.cnf) and three on the [27-dial example](conditional-repairs/final/barrier.cnf). Both experiments were designed after inspecting examples. The first move on 18 dials was rediscovered from clauses. The 27-dial table was discovered exhaustively. See [the independent verifier](conditional-repairs/verify27.py) and [scope of the minimum](conditional-repairs/#what-the-experiment-establishes).

### 9. Can earlier answers tell us which dial to inspect next?

[The Information Cost of a Safe Turn](../research-notes/LockLab-Note-09.pdf) considers adaptive trees. Each branch selects a mask that leaves all dials on that path unchanged. The [search](safe-turns/discover.py) recognizes exact parity groups, proposes small parity-preserving flips and combinations of two such flips, then checks for contradictions by unit propagation. A separate [exhaustive audit](safe-turns/previous.py) works with keys. On 27 dials, the optimum drops from three fixed readings to two adaptive readings. It stays at one on 18 dials.

The [switch detector](safe-turns/safe_turn.py) handles a second family with one shared bit and blocks of five dials. The worst-case number of readings grows linearly even though a short rule can generate all the flips. See the [four-dial obstruction](safe-turns/data/core.cnf) and [supplement](safe-turns/supplement.md) for limits of these transformations.

### 10. Can a short repair rule be discovered efficiently?

[Compact repairs](compact-repairs/) lets two different working keys map to the same result. The four-dial example can then be repaired with at most two changes. Given a key, a proposed target and a movement budget $r$, the [local evaluator](compact-repairs/local.py) tries at most $2^r-1$ nodes. A violated clause has at most two as-yet unchanged dials. This bounds the work to repair one key for a given target. Finding and guaranteeing the target for all keys is a separate question.

The [mathematical supplement](compact-repairs/supplement.md) distinguishes fixed-radius existence from constructing a circuit with a growing movement budget. The first test is coNP-complete at each fixed positive radius. The second construction hides an arbitrary SAT instance in a solvable formula with a known zero key. See the [fixed-radius code](compact-repairs/fixed.py) and [growing-radius code](compact-repairs/gate.py).

### 11. What lets one dial change without disturbing the others?

[One-dial repairs](one-dial/) tests each signed target $t$. For every threatened clause $(\neg t \lor a \lor b)$ it refutes the simultaneous failure of $a$ and $b$ by propagation and bounded splitting. This proves $F \models (a \lor b)$. All of these implications together are necessary and sufficient for setting $t$ alone to preserve every solution. An audit checks whether the target actually changes a working key.

At each split, let $B_i^+, B_i^-$ count the two signs of dial $i$ in unsatisfied clauses with two open literals. Define $T_i^+, T_i^-$ analogously for three. Both searches maximize

$$
(1 + 4B_i^+ + T_i^+)(1 + 4B_i^- + T_i^-).
$$

The local version chooses within the first shortest open clause. The global version scores all unset dials. The separate target order compares numeric order with the fewest threatened clauses first. The [protocol](one-dial/protocol.md) defines the held-out batches.

### 12. How deep is the proof of a turn?

[How Deep Is a Safe Turn?](../research-notes/LockLab-Note-12.pdf) measures binary choices along the longest path, counting unit propagation as free. On a structured chain, [choosing the middle connector](depth/separator.py) gives a logarithmic-depth proof. A [different graph family](depth/proofs.md#4-a-linear-barrier-independent-of-pivot-choice) makes the best possible split depth linear and forces exponentially many leaves. The [parity checker](depth/parity_proof.py) can instead certify both turns on either family by combining equations. Its extraction step needs four clauses forbidding the four triples of one parity.

For the five earlier misses the [retry rule](depth/retry.py) tries the second-ranked dial if the first attempt reaches the cap. The [new evaluation](depth/protocol.md) samples 100 additional 80-dial locks with 320 clauses each using seed `12142026`. All 89 eligible cases yielded proofs at depth nine, compared with 86 under the original rule. Full scans used 6.79 times as many nodes. A [later comparison](depth/data/extra.csv) found that raising the original limit to 11 reached all 89 on fewer visits. The [case table](depth/data/comparison.csv) keeps the five development cases separate from the fresh set.

### 13. How many choices remain after combining the clues?

[Unified](../benchmarks/unified/) retains parity equations during search and adds signed links, local implications, short repair proofs and a complete branching fallback. [Note 13](../research-notes/LockLab-Note-13.pdf) distinguishes four tests. A [ten-way benchmark](../benchmarks/unified/competition/) compares independent solvers. A [six-configuration study](../benchmarks/unified/#timed-comparison) measures each group of rules. A [historical replay](../benchmarks/unified/#historical-replay) checks 720 decisions. A [separate stress test](../benchmarks/unified/bound.md) counts redundant branching.

On the constructed 69-dial lock, rewriting the clauses using proven equalities reduces the main split count from 65,535 to zero. It still costs time to discover the equalities and close the remaining impossible core. The pass changed none of the 2,160 benchmark formulas. See [reproduction instructions](../RUNNING.md#locklab-unified).

### 14. How many bits must we branch on?

**Mathematics.** [Logarithmic choices](choices/) extracts necessary linear equations, then selects enough independent coordinates to fix at least one dial per triple. What remains is 2-SAT. The [rank guarantee and counterexample](choices/PROOFS.md) specify where the bound works and where it fails.

### 15. Can we reuse an entire subproblem?

**Both.** [Repeated blocks](repetition/) checks what a connected group permits on up to two neighboring variables. A verified signed mapping permits reuse of a previous table. The [mathematical analysis](repetition/PROOFS.md) studies the size of the smallest required groups. The [comparison with Unified](../benchmarks/reuse/) measures the cost of identifying them.

### 16. Can many dials move together?

**Both.** [Coordinated reductions](interfaces/) checks substitutions and eliminates variables by passing truth tables across the remaining neighbors. The [proofs](interfaces/PROOFS.md) define the rules. The [case classifications](interfaces/data/classification.csv) distinguish a failed greedy order from a certified obstruction to every order under those rules.

### 17. When is finding a key easier than proving a turn safe?

**Both.** [A key before a safe turn](safe-moves/) replaces dials by constants or signed copies after short proofs. It also tests a stronger parity condition as a way to propose a complete key. The [restricted proof argument](safe-moves/PROOFS.md) and the [fresh random trials](safe-moves/data/sizes.csv) answer different questions. The [combined analysis](combined/) checks precision and the overlap across all four recent experiments.

### 18. Can many exceptions be controlled by a few bits?

**Mathematical structure.** [Many exceptions, few choices?](exception-choices/) compares a bounded cover with a larger diagnostic traversal on 328 random inputs. A seven-bit map accounts for every key on the featured 128-dial lock. The [mathematical appendix](exception-choices/THEORY.md) explains why discovering a pattern and recovering a valid assignment are separate tasks.

### 19. What is lost when a solver forgets which literals are negated?

**Mathematics and solver improvements.** [What parity leaves out](overlapping/) compares the original search with signed branching on the same 328 formulas and another 144. A separate group of 144 constructed controls tests indistinguishable parity summaries. See the [proof arguments](overlapping/THEORY.md), the [raw comparisons](overlapping/results/) and the [cross-study verifier](check_frontier.py).

### 20. Can we find groups without a difference in dial frequencies?

**Mathematics.** [Concealed groups](concealed/) identifies 81-dial patterns using the full signed clauses. On one constructed family this recovers a logarithmic number of choices. The [proofs](concealed/THEORY.md) also show how the same occurrence restrictions can leave a hard problem between groups. [Main trials](concealed/results/runs.csv) · [Remaining rules](concealed/results/residual.csv)

### 21. Which combinations of groups work together?

**Mathematics and solver improvements.** [Successive reductions](reductions/) reconstructs rings, counts their keys and tries compatible options on coupled blocks. The earlier 27-group ring has 648 keys. The [12 signed examples](reductions/results/lifts.csv) include nine checked keys and three proofs of impossibility. [The bounds](reductions/THEORY.md) assume a particular representation of the available options.

### 22. Which triples should enter local elimination first?

**Mathematics and solver improvements.** [Screening](screening/) checks for a second common neighbor on two pairs of a triple. It defers other rows and still checks every rule. On the [fresh panel](screening/results/new.csv) this method found 120 keys compared with 92 for Note 21. A [random walk](screening/results/walk.csv) found keys on all 534 solvable test cases, including the [dense edits](screening/results/packing.csv) that defeated the screen. A separate [certificate](screening/results/lift.txt) leaves 960 groups free on a clean example.

The panels in Notes 20–22 use synthetic inputs and include deliberately reused cases. The [study comparison](../archive/README-archive-9b9df7e.md#from-signed-clauses-to-a-checked-key-in-notes-2022) reports coverage separately from Unified’s timed benchmark. [Reproduce Notes 20–22](../archive/README-archive-9b9df7e.md#from-signed-clauses-to-a-checked-key-in-notes-2022)

## Sampling and independent checks

The first three experiment directories regenerate the **same first 1,000 formulas**. Note 04 adds 500 more. A single Python `Random` stream per row of the table advances across sizes in the listed order.

| Data | Seed | Dial counts | Formulas | SAT | UNSAT |
| --- | ---: | --- | ---: | ---: | ---: |
| [Original CSV](algebraic/results/original.csv) | 20261213 | 4, 5, 6, 7, 8, 9 | 600 | 463 | 137 |
| [Larger CSV](algebraic/results/larger.csv) | 20261214 | 10, 12, 14, 16 | 400 | 347 | 53 |
| [Extension in Note 04](safe-groups/results/sample.csv) | 20261215 | 20, 24, 32, 48, 64 | 500 | 421 | 79 |

For each size `n`, [reproduce.py](algebraic/reproduce.py) draws 100 formulas. Every formula contains `4n` distinct signed clauses sampled without replacement from all increasing triples of different variables and all eight sign patterns. It enumerates all keys for the first 600 formulas. For the other 400, [stress.py](algebraic/stress.py) counts models by unit propagation and branching. [check.py](safe-dial/check.py) repeats the counts with a separate implementation and compares the probes with exact table elimination.

| Subset | Procedure | Key found | Refuted | Unknown |
| --- | --- | ---: | ---: | ---: |
| 600 | Local groups of 3 | 156 | 71 | 373 |
| 600 | Local groups of 4 | 330 | 130 | 140 |
| 600 | Degree 3, direct only | 382 | 137 | 81 |
| 600 | Degree 3, including completion | 463 | 137 | 0 |
| 600 | Degree 4, including completion | 463 | 137 | 0 |
| 400 | Degree 3, including completion | 239 | 35 | 126 |
| 400 | Degree 4, including completion | 347 | 53 | 0 |
| All 1,000 | Degree 3 with probes of up to 3 dials | 810 | 190 | 0 |

The direct-only row treats the 81 cases requiring completion as unresolved. For the probes, see [individual records](safe-dial/results/sample.csv) and [totals by size](safe-dial/results/sample.json). Join the runs on `(n, id)` and `(n, index)`. Multiple keys can work, so the returned strings may differ. Import keys as text to keep their leading zeros. Dial 1 is the leftmost printed bit and the least significant bit of an internal integer.

These samples measure which cases were settled correctly. They cover small sizes at one clause density. They establish no wall-clock speedup or worst-case running time.

### How often did groups improve on single dials?

For the [1,500 matched inputs](safe-groups/results/sample.csv), compare the number of original clauses removed by the four reductions together with the number removed by repeatedly setting pure literals. A win means strictly more clauses removed on the very same input. Solved means all clauses were removed and a complete key was verified against the input. Unresolved cases include satisfiable and unsatisfiable inputs. The [counter](safe-groups/oracle.py) checks both.

| Dials | Cases | Satisfiable | Wins over pure literals | Solved by reductions |
| --- | ---: | ---: | ---: | ---: |
| 4–5 | 200 | 141 | 141 | 141 |
| 6–9 | 400 | 322 | 56 | 56 |
| 10–16 | 400 | 347 | 0 | 0 |
| 20–64 | 500 | 421 | 0 | 0 |

At four or five dials the group limit covers the entire problem. On 101 of the 900 inputs at 10–64 dials, both approaches deleted some clauses. On the other 799, neither did. They deleted equal numbers of clauses on every one of those 900 cases. [Totals by size](safe-groups/results/sample.json) and [the test procedure](safe-groups/trials.py) give the details.

### Did the hidden links help?

Using the [same 1,500 formulas](hidden-links/results/trials.csv) as Note 04, a single sweep decided 623 cases. Repeating to a fixed point decided 884. Allowing one extra split decided 1,250, including 999 complete keys and 251 refutations. Exact search independently checked the predictions. [The one-split method](hidden-links/results/trials.json) recovered 4,682 of 9,826 nonconstant pairs that agree or disagree across all solutions. At 64 dials it found zero of 2,229 pairs and decided one of 100. These counts measure coverage at one density. They do not compare running times.

### Where did repairs help?

A [preliminary screen](branch-repair/screen.py) used the [earlier bounded method](branch-repair/bounded.py) on all 250 Note 05 misses. It recovered 23 keys directly and seven more with one extra split. The [cohort](branch-repair/cohort.csv) records every status and input hash. The remaining 220 original formulas contained 202 satisfiable and 18 unsatisfiable cases. Separately, seed `119731` generated 100 new 64-variable formulas at the same density, with 84 satisfiable and 16 unsatisfiable cases.

The [paired results](branch-repair/results/summary.txt) give decision counts of 69, 141 and 146 on the older subset for level-2 probes, one-setting repairs and full-block repairs respectively. The corresponding new-sample counts are 2, 52 and 54. On the 220 selected inputs the full method used 13,921,852 unit-propagation calls compared with 3,054,965 for probing alone. Calls vary in cost. No elapsed-time comparison was made.

[Recorded traces](branch-repair/results/runs.jsonl) contain the commitments. The [exact audit](branch-repair/audit.py) checks them against disjoint sets of solutions, including all changes to old keys. The [per-run table](branch-repair/results/audit.csv) distinguishes proposed block size, bits actually changed and moves with valid keys on both branches. [Reproduce Note 06](branch-repair/README.md#reproduce-the-comparisons).

### Which repairs could the proof rule certify?

Of the 74 earlier stalls, 41 contained at least one valid proposed overwrite. Among these 41, 39 had a forced active dial, 37 had at least one valid proposal whose trial value was optional, and 35 had both. The 33 other stalls had no valid proposal of this form. There were 46 additional stalls in the second sample, of which 27 had a valid proposal, 15 were satisfiable with no valid proposal, and four had no key. [All 120 cases](proof-gaps/results/ledger.csv) are included.

On the 41 cases, varying the number of extra split levels per proof produced the following [results](proof-gaps/results/summary.txt). The third column counts separately tested initial proposals. The last column follows the first accepted proposal at each step.

| Extra levels per proof | Cases with a first move | Initial proposals certified out of 665 | Locks finished by repairs |
| ---: | ---: | ---: | ---: |
| 0 | 0 | 0 | 0 |
| 1 | 40 | 144 | 22 |
| 2 | 41 | 397 | 22 |
| 3 | 41 | 609 | 22 |
| 4 | 41 | 641 | 22 |
| 6 | 41 | 665 | 22 |

At depth two, restricting the extra proofs to forced values finished 20. With the full repair test, 19 remained unresolved. For 18 of them, every next candidate could spoil a working key. The [pair audit](proof-gaps/pairs.py) recorded 2,186 examples of invalid overwrites across the 19. It also tested all 124,760 signed pair settings, including trials after a first successful key. Of these, 372 covered every clause and 164 more had a valid overwrite without finishing. These are trial counts. Several trials can yield the same settings after propagation.

The [main comparison](../archive/README-archive-01c488b.md#why-focus-on-41-locks) stops at the first finished key. It counts top-level P2 calls starting at the old stalls. At depth two, repairs followed by pairs cost 74,150 calls for 41 keys. Direct search from the same stalls took 433 calls, and starting from the original formulas took 446. Neither the old work nor the retrospective audit is part of the 74,150 or 433. A call can contain many individual propagation steps. These units differ from the unit calls in Note 06.

### Why are there two comparisons on the same 87 cases?

In Note 08 the original 120 saved inputs come from [Note 07](proof-gaps/inputs/stalls.jsonl). Two-level repair alone decided 33 of them. In one experiment we deliberately continued past incidental complete keys on the 87 remaining inputs. One-guard overwrites and clause-triggered repairs completed 55 and 18 cases respectively. The exact audit covered 202 and 154 accepted moves. The totals overlap. [Overwrite results](conditional-repairs/final/results.csv) · [Clause repair results](conditional-repairs/final/triggered.csv)

The [partial-repair supplement](conditional-repairs/#supplementary-partial-repairs) selects the 39 of these 87 with a nonempty repair trace. It tests a block after two trial settings, allowing three extra proof levels for each affected clause. In the same trial order, the first certified incomplete block came before a working key in just three cases. This comparison starts at the later stalls and excludes earlier work and the exact audit.

In the other experiment, the proof routine immediately returns a candidate when it covers the remaining clauses. Restore earlier settings and check the key on the original formula. This recovered keys on all 87. From the 120 original stopping points this took 33,759 P2 calls, compared with 164,354 for repairs followed by pairs and 1,117 for unrestricted direct search. Each of the 120 outcomes was independently checked. [Earlier sample](conditional-repairs/final/captured-summary.json)

For a separate sample, Python 3.12's `Random(321947)` supplied 100 draws of 256 distinct signed clauses on 64 variables, starting each formula without a prefix. Keeping keys and direct search both returned 92 SAT and eight UNSAT. The pair pipeline returned 91 SAT, eight UNSAT and one UNKNOWN. No case was removed after generation. See [generator](conditional-repairs/keep_keys.py), [inputs](conditional-repairs/final/new-inputs.jsonl), [new outcomes](conditional-repairs/final/new.csv) and [independent validation](conditional-repairs/validate.py).

### Note 09 controls

[Replay](safe-turns/replay.py) uses seed 9042026 to permute names, labels and order on 20 encodings per old example. All 40 were certified. The two detectors then tested the original 100 inputs from Note 08 without the other solver steps. Both recorded zero first moves. [Results](safe-turns/data/replay.json)

[Construction tests](safe-turns/audit.py) use seed 9132026. The switch detector recognized 50 recodings at each of eight sizes, from 6 to 5,001 dials. The audit checked 6,600 repairs after discovery. It also examined all 24,032 fixed choices across five small inputs, optimized the adaptive trees, and checked 355 pairs of formulas for the clause-query argument. [Results](safe-turns/data/results.json) · [Reproduction guide](safe-turns/)

### Notes 10 and 11 controls

The first 100 inputs reuse the unfiltered Note 08 batch. Two independent 64-dial streams added 100 each with seeds 14012613 and 78300641. The [Note 10 records](compact-repairs/data/proofs.jsonl) are the exact [Note 11 baseline](one-dial/inputs/note10.jsonl). The 130 misses form a subset of the original 300, so they add no new observations. Note 11 used fresh seeds 411260713 for 64 dials and 510620863 for 80. Each formula has $4n$ distinct signed triples on $n$ variables. No satisfiability filter was applied.

| Set | Formulas | Genuine repair available | Local 8 | Local 9 | Global 8 | Global 9 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 300 | 266 | 136 | 175 | 262 | 266 |
| Earlier misses within original | 130 | 130 | 0 | 39 | 126 | 130 |
| Fresh 64 dials | 100 | 88 | 44 | 60 | 87 | 87 |
| Fresh 80 dials | 100 | 89 | 31 | 33 | 72 | 85 |

The [independent proof checker](one-dial/verify.py) replayed 17,914 contradiction trees and validated 8,864 witness records across 500 formulas. [All rows](one-dial/data/cases.csv) · [Earlier misses](one-dial/data/missed-130.csv) · [Data definitions](one-dial/#files-and-definitions)

## Stress tests outside the sample

- **A connected limit for pair trials.** Require each triple of a shared bit and a private pair to contain both values. The [five-dial example](proof-gaps/examples/five.cnf) has 18 keys. P2 cannot cover every clause after just two assumptions. The [family test](proof-gaps/family.py) enumerates cases with two to five pairs and verifies a different partial-move strategy on 63 dials.
- **Hidden groups.** The detector recovered [24 groups in 11,520 clauses](hidden-links/results/shuffled1152.json). On a [second constructed input](hidden-links/results/mixed1120.json), it exposed the 28-dial problem inside 1,120 dials. Passing the remainder to the group search and reconstructing the full key satisfied all 11,276 clauses.

- **One sign changes the answer.** [S](safe-dial/instances/S.cnf) and [U](safe-dial/instances/U.cnf) each have 31 dials and 155 clauses. Clause 3 changes from `-1 6 7` to `1 6 7`. The unbranched degree-four method gives `UNKNOWN` on both. The [algebra results](algebraic/results/examples.json) include a prefix search. The [probe results](safe-dial/results/examples.json) show a separate search over groups and the eight strict rows for dials 1, 2 and 5.
- **Many keys, no forced move.** [blocks28.cnf](safe-dial/instances/blocks28.cnf) has four gates and four private six-bit blocks. Eleven gate patterns work, each with seven choices per block, giving 11 × 7⁴ = 26,411 keys. Two complementary keys show that every dial can take either value. The [full scan](safe-dial/results/scan.json) tried 3,683 groups including the empty group and 27,777 partial settings. None produced a key or forced a move. This family was constructed to challenge this specific procedure.
- **The same 28 dials, a different test.** The [bounded search](safe-groups/results/threshold.json) finds `01000` on dials 5–9. It needs six moves to cover all 76 rules. Independent enumeration found no qualifying signed group below size five and 20 of size five. The first search had to discover its group without knowing which dials were connected to which gate.
- **Changing the encoding.** [Helper experiments](safe-groups/results/transforms.json) preserve each original key with exactly one extension. Tables identify 27 groups on the 244-dial example. In the 406-dial example, the equations allow 378 helper dials to be removed together. The 28 original variables still have to be solved. On two 496-dial controls the reductions leave the original 31-dial cases S and U unresolved until the earlier probe is enabled.
- **Exact fallback.** [exact.py](safe-dial/exact.py) eliminates variables, stores a permissible bit for each feasible row, and reconstructs a key in reverse. The [28-dial trace](safe-dial/results/blocks.json) uses 351 projected rows and peak width 5. A table on `w` neighbors has 2ʷ rows. The command line defaults to case splitting above width 15, which limits table size but can still take exponential time.
- **A restricted wiring pattern.** [geometry.py](safe-dial/geometry.py) encodes a formula with three distinct variables per clause using one signed OR clause on each triple of labels `{p, q, p XOR q}`. XOR acts on the labels. The construction can use order `m⁴` clauses for `m` source clauses. The [five checks](safe-dial/results/geometry.json) test 96 source assignments and their canonical extensions, plus structural checks. The general argument appears on pages 5–6 of [note 03](../research-notes/LockLab-Note-03.pdf).

## Reproducibility

See the [run guide](../RUNNING.md). Use `python verify.py --full` from the repository root with Python 3.12 and assertions enabled. On Linux or WSL, use `python verify.py --full --native` to compile the accelerators and both guard audits temporarily with C++17. This runs the scripts in temporary copies with empty result directories, then compares the regenerated CSV, JSON, JSON Lines, DIMACS and summary files with the saved versions, allowing platform line endings. Running the scripts directly inside their own directories regenerates their local results.

The first three experiment directories share the same algebra module and eight CNF inputs. The safe-dial and safe-groups studies also share the probe and the 28-dial lock. The hidden-links study shares the fixed-group search, ten input files and all 1,500 reference rows with safe-groups. For the optional accelerator, see the [build instructions](hidden-links/README.md#reproduce-a-deduction). [verify.py](../verify.py) checks that these copies agree. Note 07 reconstructs its inputs from the regenerated Note 06 traces before rerunning its nine result files. Note 08 cross-checks the hashes of the reused modules and inputs, regenerates 26 Python outputs including the partial-repair supplement and adds two full guard audits in native mode. Note 09 reuses the two grid inputs and the 100 control formulas from Note 08. Its [reproduction script](safe-turns/check.py) compares five JSON records and six generated CNF files. Notes 10 and 11 regenerate 11 and 12 data files respectively. Note 12 regenerates 13 files and includes a frozen copy of the Note 11 baseline, five selected audit records, fresh proofs and the constructed controls. The paper layouts are maintained separately in [research-notes/source](../research-notes/source/).
