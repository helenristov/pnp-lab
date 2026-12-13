# Methods and results

[Overview](../README.md) · [Papers](../papers/) · [Local and algebraic commands](algebraic/README.md) · [Probe and exact commands](safe-dial/README.md)

**SAT** means the solver produced a complete key that passes every original clause. **UNSAT** means it established that no key exists. **UNKNOWN** means the particular procedure stopped without deciding. In particular, a failed greedy choice can only rule out that attempt.

## Three questions about the same rules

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

## Sampling and independent checks

Both research bundles regenerate the **same 1,000 formulas**. A single Python `Random` stream per row of the table advances across sizes in the listed order.

| Data | Seed | Dial counts | Formulas | SAT | UNSAT |
| --- | ---: | --- | ---: | ---: | ---: |
| [Original CSV](algebraic/results/original.csv) | 20261213 | 4, 5, 6, 7, 8, 9 | 600 | 463 | 137 |
| [Larger CSV](algebraic/results/larger.csv) | 20261214 | 10, 12, 14, 16 | 400 | 347 | 53 |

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

## Stress tests outside the sample

- **One sign changes the answer.** [S](safe-dial/instances/S.cnf) and [U](safe-dial/instances/U.cnf) each have 31 dials and 155 clauses. Clause 3 changes from `-1 6 7` to `1 6 7`. The unbranched degree-four method gives `UNKNOWN` on both. The [algebra results](algebraic/results/examples.json) include a prefix search. The [probe results](safe-dial/results/examples.json) show a separate search over groups and the eight strict rows for dials 1, 2 and 5.
- **Many keys, no forced move.** [blocks28.cnf](safe-dial/instances/blocks28.cnf) has four gates and four private six-bit blocks. Eleven gate patterns work, each with seven choices per block, giving 11 × 7⁴ = 26,411 keys. Two complementary keys show that every dial can take either value. The [full scan](safe-dial/results/scan.json) tried 3,683 groups including the empty group and 27,777 partial settings. None produced a key or forced a move. This family was constructed to challenge this specific procedure.
- **Exact fallback.** [exact.py](safe-dial/exact.py) eliminates variables, stores a permissible bit for each feasible row, and reconstructs a key in reverse. The [28-dial trace](safe-dial/results/blocks.json) uses 351 projected rows and peak width 5. A table on `w` neighbors has 2ʷ rows. The command line defaults to case splitting above width 15, which limits table size but can still take exponential time.
- **A restricted wiring pattern.** [geometry.py](safe-dial/geometry.py) encodes a formula with three distinct variables per clause using one signed OR clause on each triple of labels `{p, q, p XOR q}`. XOR acts on the labels. The construction can use order `m⁴` clauses for `m` source clauses. The [five checks](safe-dial/results/geometry.json) test 96 source assignments and their canonical extensions, plus structural checks. The general argument appears on pages 5–6 of [note 03](../papers/One-Safe-Dial.pdf).

## Reproducibility

Run `python verify.py --full` from the repository root with Python 3.12 and assertions enabled. This runs the scripts in temporary copies with empty result directories, then compares the regenerated CSV, JSON and DIMACS files with the saved versions, allowing platform line endings. Running the scripts directly inside their own directories regenerates their local results.

The two experiment directories are self-contained. Both include the same algebra module and eight shared CNF inputs. [verify.py](../verify.py) checks that these copies agree. The paper layouts are maintained separately in [papers/source](../papers/source/).
