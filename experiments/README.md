# Methods and results

[Overview](../README.md) · [Papers](../papers/) · [Local and algebraic commands](algebraic/README.md) · [Probe and exact commands](safe-dial/README.md) · [Safe groups and counterexamples](safe-groups/README.md) · [Hidden links](hidden-links/README.md) · [Safe choices](branch-repair/README.md)

**SAT** means the solver produced a complete key that passes every original clause. **UNSAT** means it established that no key exists. **UNKNOWN** means the particular procedure stopped without deciding. In particular, a failed greedy choice can only rule out that attempt.

## Six questions about the same rules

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

The three limits measure different things. `k` counts variables in a local truth table. `d` limits the degree of a product. The probe budget counts the variables assigned before algebra runs. The strict panel test in the [main example](../README.md#try-the-shortcut) requires each branch to contradict or force every remaining bit. The automatic probe can also accept a verified candidate or commit a single forced bit.

### 4. Can a group settle its own rules?

An [autarky](safe-groups/safe_groups.py) sets a group of dials so that every rule mentioning the group already passes. Any solution of the remaining rules extends by restoring that group. The search tries each starting dial in both positions, then repairs the first touched rule lacking a true assigned literal. That rule has at most two unassigned dials. A group limit of k therefore costs at most 2n(2ᵏ − 1) partial choices per search, with polynomial work per choice. Limit one is repeated pure-literal elimination, which sets a dial appearing with only one sign.

[Note 04](../papers/Safe-Groups.pdf) also tests a different condition. A group may be left unset if every possible setting of the outside dials admits an inside response that satisfies all touched rules. The [combined solver](safe-groups/solve.py) first looks for [parity equations](safe-groups/parity.py), then [components with small boundaries](safe-groups/boundary.py), then fixed groups and individual deferred dials. A separate, optional probe can try the remaining formula. The random comparison excludes that probe.

These tests answer a stronger question than whether some key survives a choice. The [six-dial ring](safe-groups/instances/equal6.cnf) illustrates the gap. An exhaustive check of all 64 strings gives two keys. Either value on any one dial preserves one key, but the combined reductions with a fixed-group limit of five leave all 12 clauses. At six the solver finds `000000`. See the [commands and recorded results](safe-groups/README.md#where-the-shortcut-breaks).

### 5. Can we discover which dials must move together?

[Hidden Links](../papers/Hidden-Links.md) tests individual settings and pairs. It keeps the clauses that simplify to at most two literals, looks for a contradiction in their implication graph and learns a short rule from each failed test. Mutual reachability in the graph of proved rules exposes equalities and oppositions. [The main solver](hidden-links/links.py) substitutes those relationships and repeats. [The optional split](hidden-links/condition.py) runs both settings of one more dial after a stall. A relationship must hold in every non-refuted case.

In a pure 3-CNF with each pair of variables occurring at most once, each initial pair test reduces to at most two matchings and possibly a separate unit. Every such short formula is satisfiable. [The 255-dial experiment](hidden-links/results/projective255.json) exposes this failure and shows how one split recovers two complementary keys. [The replay](hidden-links/replay.py) proves uniqueness inside each branch. This is a limitation of a specific test.

### 6. Can we certify a choice that some keys violate?

[Finding Safe Choices in 3-SAT](../papers/Branch-Repair.pdf) tries each literal and gathers its consequences under unit propagation or failed-literal elimination. If none of the trials proves a setting impossible or satisfies the formula, the [solver](branch-repair/solver.py) considers overwriting each inferred group in turn. A shortened clause must survive on every old key with the opposite trial setting. The solver checks this by looking for a contradiction when all the remaining alternatives are false. An accepted block preserves satisfiability but may discard keys. See the [algorithm and proof](branch-repair/README.md#algorithm-in-standard-notation).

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

## Stress tests outside the sample

- **Hidden groups.** The detector recovered [24 groups in 11,520 clauses](hidden-links/results/shuffled1152.json). On a [second constructed input](hidden-links/results/mixed1120.json), it exposed the 28-dial problem inside 1,120 dials. Passing the remainder to the group search and reconstructing the full key satisfied all 11,276 clauses.

- **One sign changes the answer.** [S](safe-dial/instances/S.cnf) and [U](safe-dial/instances/U.cnf) each have 31 dials and 155 clauses. Clause 3 changes from `-1 6 7` to `1 6 7`. The unbranched degree-four method gives `UNKNOWN` on both. The [algebra results](algebraic/results/examples.json) include a prefix search. The [probe results](safe-dial/results/examples.json) show a separate search over groups and the eight strict rows for dials 1, 2 and 5.
- **Many keys, no forced move.** [blocks28.cnf](safe-dial/instances/blocks28.cnf) has four gates and four private six-bit blocks. Eleven gate patterns work, each with seven choices per block, giving 11 × 7⁴ = 26,411 keys. Two complementary keys show that every dial can take either value. The [full scan](safe-dial/results/scan.json) tried 3,683 groups including the empty group and 27,777 partial settings. None produced a key or forced a move. This family was constructed to challenge this specific procedure.
- **The same 28 dials, a different test.** The [bounded search](safe-groups/results/threshold.json) finds `01000` on dials 5–9. It needs six moves to cover all 76 rules. Independent enumeration found no qualifying signed group below size five and 20 of size five. The first search had to discover its group without knowing which dials were connected to which gate.
- **Changing the encoding.** [Helper experiments](safe-groups/results/transforms.json) preserve each original key with exactly one extension. Tables identify 27 groups on the 244-dial example. In the 406-dial example, the equations allow 378 helper dials to be removed together. The 28 original variables still have to be solved. On two 496-dial controls the reductions leave the original 31-dial cases S and U unresolved until the earlier probe is enabled.
- **Exact fallback.** [exact.py](safe-dial/exact.py) eliminates variables, stores a permissible bit for each feasible row, and reconstructs a key in reverse. The [28-dial trace](safe-dial/results/blocks.json) uses 351 projected rows and peak width 5. A table on `w` neighbors has 2ʷ rows. The command line defaults to case splitting above width 15, which limits table size but can still take exponential time.
- **A restricted wiring pattern.** [geometry.py](safe-dial/geometry.py) encodes a formula with three distinct variables per clause using one signed OR clause on each triple of labels `{p, q, p XOR q}`. XOR acts on the labels. The construction can use order `m⁴` clauses for `m` source clauses. The [five checks](safe-dial/results/geometry.json) test 96 source assignments and their canonical extensions, plus structural checks. The general argument appears on pages 5–6 of [note 03](../papers/One-Safe-Dial.pdf).

## Reproducibility

Run `python verify.py --full` from the repository root with Python 3.12 and assertions enabled. This runs the scripts in temporary copies with empty result directories, then compares the regenerated CSV, JSON, JSON Lines, DIMACS and summary files with the saved versions, allowing platform line endings. Running the scripts directly inside their own directories regenerates their local results.

The first three experiment directories share the same algebra module and eight CNF inputs. The safe-dial and safe-groups studies also share the probe and the 28-dial lock. The hidden-links study shares the fixed-group search, ten input files and all 1,500 reference rows with safe-groups. For the optional accelerator, see the [build instructions](hidden-links/README.md#reproduce-a-deduction). [verify.py](../verify.py) checks that these copies agree. The paper layouts are maintained separately in [papers/source](../papers/source/).
