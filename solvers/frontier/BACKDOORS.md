# Backdoors: measuring how far a formula is from Frontier

**Design note and first measurements · December 2026 · experimental**

[Ratio 4.26 investigation](ratio-4.26/) · [Reconciliation by input](ratio-4.26/reconciliation.csv) · [Verification package](ratio-4.26/LockLab-426-Checks.zip)

Direct Frontier returns `UNKNOWN` when its structural methods leave a component unresolved. A backdoor measures how much additional branching can make the remaining work tractable. The measurements below distinguish a fixed set of variables from the tree actually explored.

**Correction · 30 December 2026.** Direct Frontier decided **433** of the 725 benchmark formulas. The earlier note reported 473. The adaptive tree decided **723**. In the separate 175-variable scaling sample, one SAT input and ten UNSAT inputs reached the limit. The archived verdicts, counts and times are unchanged.

## Definitions

A set of variables `B` is a **strong backdoor** into a class `C` when every
assignment to `B` leaves a formula in `C` (Williams, Gomes and Selman, 2003).
Given such a set of size `k` and a polynomial-time decision procedure for the class, trying all assignments costs at most `2^k · poly(N)` for input size `N`. Finding the set is a separate cost. Assigning all variables always suffices for the three fixed classes below, so the bound also allows exponential work.

A **backdoor tree** (Samer and Szeider, 2008) branches on different variables
in different branches. Its leaves are decided by the class. The number of
leaves can be much smaller than `2^k` for the smallest strong backdoor `k`.

The first three rows are fixed target classes. The last row describes the adaptive tree.

| Class | What a leaf must be | Why it is decided in polynomial time |
|---|---|---|
| **2-CNF** | every remaining clause has at most two literals | strongly connected components (Frontier's `2-SAT`) |
| **Horn** | at most one positive literal per remaining clause | unit propagation (Frontier's `Horn`) |
| **dual Horn** | at most one negative literal per remaining clause | unit propagation (Frontier's `dual Horn`) |
| **Frontier** | SAT, UNSAT with a RUP proof, or an accepted XOR certificate at the root | every Frontier stage is polynomial |

A **deletion backdoor** is a set of variables whose removal from every normalized clause leaves the formula in the target class. Assigning those variables can also satisfy entire clauses. For the three fixed classes, every such assignment therefore leaves a formula in the chosen class (Nishimura, Ragde and Szeider, 2004).

- For **2-CNF**, a 3-CNF input requires at least one variable from each three-literal clause. A wider clause requires all but two of its variables.
- For **Horn**, the set must contain all but at most one positive variable per clause. This is a vertex cover of the graph joining positive variables that share a clause. **Dual Horn** uses negative variables.

[`deletion_backdoor`](backdoor.py) brackets the minimum. A greedy set gives an upper bound. Disjoint clause requirements or a matching give a lower bound because each needs its own variables.

The **adaptive tree** runs the whole pipeline at each node. It can choose different variables on different branches. The heuristic favors a variable occurring often in unresolved wide clauses. A complete tree gives an upper bound on the minimum tree size under the same rules. One route to a first solution can leave large parts of that tree unexplored.

## Certificates need no new checker

The benchmark drivers submit each definitive answer to the existing [`check.py`](check.py).

* **SAT:** a leaf's assignment, together with the branch literals, is checked
  against the original formula.
* **UNSAT:** a leaf under branch assignment `β` returns RUP lemmas for
  `F ∧ β`. Adding the negation of `β` to each lemma gives clauses that are RUP
  for `F` itself, since assuming `β` restores the leaf's propagation. The
  leaf's empty clause becomes the clause `¬β`. At an inner node, the clause
  for the shorter path is RUP from its two children's clauses, and the root
  yields the empty clause.

The checker can accept an XOR certificate at the root. Below the root, an XOR-only certificate cannot be combined by this RUP construction, so the search continues. Combining RUP proofs adds at most one clause per internal node beyond the weakened leaf lemmas.

## First measurements

[`backdoor_measure.py --per-family 40`](backdoor_measure.py) sampled up to 40 evenly spaced formulas per family. Each traversal had a 4,096-leaf limit and a 30-second soft limit. The outer process allowed 60 seconds per formula. The driver checked every definitive tree answer with [`check.py`](check.py).

| Method | SAT | UNSAT | Undecided | Decided |
|---|---:|---:|---:|---:|
| Direct Frontier | 273 | 160 | 292 | **433 / 725** |
| Adaptive backdoor tree | 465 | 258 | 2 | **723 / 725** |

The tree supplied **290 additional decisions** on the same inputs, comprising 192 assignments and 98 refutations. The two unresolved formulas were pigeonhole instances with eight and nine pigeons. This is a subsample of the 2,855-record benchmark. The project's full-benchmark totals are unchanged.

[Direct runs](results/runs.csv) · [Tree results](results/backdoors.csv) · [Family summary](results/backdoors-summary.md)

| Family | Frontier alone | UNSAT: median leaves (depth) | SAT: leaves to first solution |
|---|---:|---:|---:|
| SATLIB uf50 / uuf50 | 0 / 40 | 4.5 (3) | 2.5 |
| Mixed parity and random | 0 / 40 | 7.5 (3.5) | 2 |
| Random 3-SAT, n = 100, ratio 4.26 | 0 / 40 | 40 (8) | 17 |
| Random 3-SAT, n = 100, ratio 5.0 | 0 / 40 | 18 (6) | – |
| Pigeonhole 6→5, 7→6 | 0 / 2 | 7 (6), 45 (11) | – |
| Parity, Horn, XOR, banded and mixture families | all | 1 (0) | 1 |

A leaf count of 1 to the first solution means the first branch reached a
solution. The search may still have fixed several variables along the way.

**Calls and leaves measure different work.** On the UNSAT inputs, the medians were 4.5 leaves and eight Frontier calls for SATLIB, versus 40 leaves and 79 calls for the 100-variable random sample at ratio 4.26. Each internal node also invokes Frontier. The pigeonhole trees used one, seven and 45 leaves for five, six and seven pigeons, before reaching the limits at eight and nine.

**Finding one solution can be much cheaper than deciding every branch.** At ratio 3.0 the median first solution took one leaf, yet none of the 40 complete trees finished within budget. At ratios 2.0 and 3.5, the median completed tree used 348.5 and 461.5 leaves respectively. These medians exclude unfinished trees.

The 40 random inputs at ratio 4.26 here are a separate sample from the 20 per size in the scaling study below.

## Exact minimum backdoors

For a target class and minimum deletion-set size `k`, [`exact_backdoor`](backdoor.py) searches successively larger candidate sizes. The Horn and dual Horn searches use vertex cover. The 2-CNF search on 3-CNF inputs branches on a variable from a remaining triple. The exact search takes at most `2^O(k) · poly(N)` work.

With sufficient budgets, `solve_by_backdoor` then tries at most `2^k` assignments using the chosen recognizer. **Both decisions take polynomial time on a family with `k ≤ c log₂ N` for a fixed constant `c`.** This guarantee applies to the fixed-class procedure. The adaptive tree uses a different search policy.

The implementation defaults to 200,000 search nodes for finding a set and 4,096 leaves for branching on it. If the exact search runs out of nodes, the returned interval can still include a valid larger set. A tree that reaches its limit without a certificate returns `UNKNOWN`.

The [regression suite](tests/test_backdoor.py) checks 319 small inputs against three classes, giving 957 exact searches. Each minimum matched exhaustive subset enumeration, and each resulting decision matched the truth table. The suite also checked 800 tree answers across 400 inputs and rejected 116 damaged proofs. The original study additionally reported a maximum-clique cross-check for Horn and dual Horn on 16 benchmark inputs.

[`backdoor_exact.py`](backdoor_exact.py) ran the search on the same 725
formulas, with a budget of 200,000 search nodes for Horn and dual Horn and
20,000 for 2-CNF. The [summary](results/backdoors-exact-summary.md) gives medians for completed searches only.

| Family | Variables | Exact Horn minimum (median) | Exact dual Horn minimum (median) | Exact 2-CNF minimum |
|---|---:|---:|---:|---|
| SATLIB | 50 | 30 | 31 | beyond the budget |
| Parity | 42 | 28 | 28 | 12 (30 of 40) |
| Random 3-SAT, ratio 0.5 | 100 | 21 | 22 | 20 (27 of 40) |
| Random 3-SAT, ratio 4.26 | 100 | 59.5 | 61 | beyond the budget |
| Hidden Horn | 200 | 95 | 93 | beyond the budget |
| 3-XOR, density 0.95 | 150 | 85 | 85 | beyond the budget |
| Pigeonhole 5→4 to 9→8 | 20–72 | 15, 24, 35, 48, 63 | 16, 25, 36, – , – | 10, 18, 28, 40, 54 |

Across all 725 records the search found exact minima for **632 Horn**, **625 dual Horn** and **95 2-CNF** cases. Most unresolved Horn and dual Horn searches were on banded formulas. Each also missed five repository inputs, and dual Horn missed the two largest pigeonhole instances. In 507 of the 632 exact Horn cases the greedy set was larger than the minimum. For dual Horn this happened in 504 of 625.

The hidden Horn sample illustrates why the target class matters. The median minimum deletion set for plain Horn was 95 of 200 variables, yet Frontier recognized every input directly. A large fixed deletion set by itself says little about what the full pipeline will do.

## Scaling at the threshold

The ratio is the number of clauses divided by the number of variables. At target 4.26 the generator rounds `4.26 × n` to a whole clause count. This is a sampling point near the random 3-SAT transition. The density alone cannot determine a formula’s verdict or running time.

[`backdoor_scaling.py`](backdoor_scaling.py) uses the same generator and seed indices as [Native-SCC](README.md#scaling-test), with 20 inputs per size. A SAT answer needs one satisfying leaf. An UNSAT tree closes all branches. The driver checks each completed answer. Medians below cover completed runs of the indicated kind. The final column covers all 20 Native-SCC inputs at each size.

**How to read the timing.** Each traversal allows 32,768 leaves and a 150-second soft limit. A process limit of 240 seconds covers the whole formula. If the first traversal returns anything other than SAT, the driver starts another traversal in complete mode. For a completed refutation the timer includes both traversals and checking, while the recorded tree counts describe the second traversal alone. The [investigation](ratio-4.26/) times one traversal and checks the answer separately on the 60 inputs through 100 variables.

[Archived results](results/backdoor-scaling.csv) · [Summary](results/backdoor-scaling-summary.md) · [Comparison with Native-SCC and Z3](ratio-4.26/reconciliation.csv)

| Variables | SAT / UNSAT / limit | UNSAT: median leaves (depth) | UNSAT: median proof lemmas | SAT: median Frontier calls to first solution | Native-SCC median search nodes |
|---:|---:|---:|---:|---:|---:|
| 50 | 15 / 5 / 0 | 4 (3) | 41 | 7 | 10.5 |
| 75 | 11 / 9 / 0 | 10 (5) | 135 | 11 | 28.5 |
| 100 | 9 / 11 / 0 | 44 (8) | 609 | 33 | 84 |
| 125 | 11 / 9 / 0 | 108 (11) | 1,712 | 95 | 142.5 |
| 150 | 12 / 6 / 2 | 292.5 (12.5) | 5,088 | 214.5 | 302 |
| 175 | 9 / 0 / 11 | – | – | 653 | 992 |

**Matching all 120 inputs.** Native-SCC and Z3 agreed with all 107 completed tree decisions (67 SAT and 40 UNSAT). They also agreed on the outcomes of the 13 formulas for which the tree recorded `LIMIT`. Those 13 remain limits in the tree results.

- **150 variables.** Of 12 SAT and eight UNSAT formulas, the tree solved all 12 SAT cases and six UNSAT cases. The median of 292.5 leaves covers those six refutations. Seed indices 6 and 15 reached the limit.
- **175 variables.** The sample contained ten SAT and ten UNSAT formulas. Nine SAT runs finished, with a median of 653 calls. The 11 limits included **one SAT formula** (seed index 13, generator seed 7175013) and all ten UNSAT formulas. No UNSAT median can be reported.

The hashes in the comparison identify formulas reconstructed from the archived generator and seeds. The original scaling records omit input hashes. Agreement with Z3 is a separate solver check. The 13 limits have no completed tree certificate in this run.

| Series and fitted range | Doubles every | Power exponent | R² exponential | R² power law |
|---|---:|---:|---:|---:|
| UNSAT tree leaves (50–125) | 15.2 variables | 3.67 | **0.990** | 0.970 |
| SAT Frontier calls to first solution (50–125) | 19.4 variables | 2.82 | **0.972** | 0.913 |
| Native-SCC search nodes (50–175) | 20.0 variables | 3.44 | **0.990** | 0.967 |

The exponential curve fit these medians better than the fitted power law. The tree fits cover only four sizes with no limits. Their doubling rates describe the observed runs. These measurements leave the smallest possible tree, general running time and minimum deletion-set size open.

## What this does and does not establish

A supplied deletion set of size `k` gives an enumeration bound of `2^k · poly(N)`. Finding and using a minimum set for the three fixed classes costs `2^O(k) · poly(N)` with sufficient resources. A completed full tree with `L` leaves has `2L − 1` nodes. Each node invokes the polynomial-time pipeline. The measurements supply no family-wide polynomial bound on the adaptive tree for arbitrary 3-SAT.

The [verification package](ratio-4.26/LockLab-426-Checks.zip) contains the reconciliation script, timing profiles, 40 fresh formulas and their checked answers. The [investigation guide](ratio-4.26/) explains how to reproduce the checks without overwriting the archived results.

## Running it

Run the last three commands in a disposable checkout. They overwrite benchmark files in `results/`.

```sh
python3 solvers/frontier/backdoor.py                  # small demonstration
python3 solvers/frontier/tests/test_backdoor.py       # brute-force checks
python3 solvers/frontier/backdoor_measure.py --per-family 40  # 725 inputs
python3 solvers/frontier/backdoor_scaling.py          # growth at ratio 4.26
python3 solvers/frontier/backdoor_exact.py            # exact minimum backdoors
```
