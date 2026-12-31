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
| **Frontier** | SAT, UNSAT with a RUP proof, or an accepted XOR or spectral certificate at the root | every Frontier stage is polynomial |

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

The checker accepts XOR and [spectral](NINE-METHODS.md) certificates at the root. Spectral recognition is disabled under branch assumptions because its certificate concerns the original triples. Below the root, an XOR-only certificate cannot be combined by this RUP construction, so the search continues. Combining RUP proofs adds at most one clause per internal node beyond the weakened leaf lemmas.

## First measurements

These historical measurements used the original seven recognition categories. The nine-method direct comparison is reported [separately](NINE-METHODS.md).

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

## A worst-case bound for every input

The default rule can, in principle, branch on any variable, so it has no bound below `2^n`. The optional **shortest-clause rule**, `backdoor_tree(n, rows, rule="shortest", max_leaves=None)`, branches on a literal of a shortest unsatisfied clause. Its tree on any 3-CNF has at most `B(m)` leaves. Here `m` counts the variables left in unsatisfied clauses after root propagation, `B(0) = 1` and `B(m) = B(m−1) + B(m−2) + B(m−3)`. These are the tribonacci numbers 1, 1, 2, 4, 7, 13, 24, …, which grow like `1.8393^m`. A completed tree has at most `2B(m) − 1` nodes, and each node invokes the polynomial-time pipeline. With no leaf or time limit, the tree therefore decides **every** 3-CNF in `O(1.8393^n · poly(N))` time, and `check.py` accepts its assignment or refutation. A clause with `w` free literals gives the same recurrence with `w` terms, so the bound covers wider CNF too.

**Why the bound holds.** At an undecided node, unit propagation has run, so every unsatisfied clause has at least two free literals.

- Branching on a literal of a two-literal clause: one branch satisfies the clause and fixes one variable. The other falsifies the literal, and propagation then fixes the second literal. The children have at most `m − 1` and `m − 2` relevant variables.
- Branching on a literal of a three-literal clause: one branch fixes one variable. The other leaves that clause with two free literals, so the child branches on some clause with at most two. Its two children have at most `m − 2` and `m − 3` relevant variables.

Induction on `m` gives `B(m)`. The argument uses only these branching steps. A node decided by the pipeline is a leaf, which only shortens the tree. Each answer reports `bound_variables`, `bound_width` and `bound_leaves` in its statistics.

This is the classical shortest-clause branching bound. Monien and Speckenmeyer (1985) reduce it to about `1.618^n` with autarky checks, and Kullmann (1999) to about `1.505^n`. Randomized algorithms such as PPSZ find solutions faster, near `1.307^n`, but give no refutation. **An exponential bound is not a polynomial-time guarantee, so arbitrary 3-SAT remains open.** What changes is that no input is left without a proven, certified bound.

**What the rule costs in practice.** [`backdoor_bound.py`](backdoor_bound.py) ran both rules on the ratio-4.26 scaling formulas, 20 per size, once each. A SAT tree stops at the first solution, and an UNSAT tree is complete. `check.py` accepted every definitive answer. [Summary](results/backdoors-bound-summary.md) · [Per formula](results/backdoors-bound.csv)

| Pipeline at each node | Variables | UNSAT median leaves, frequency → shortest | SAT median calls to a solution, frequency → shortest | UNSAT formulas where the shortest rule used fewer / equal / more leaves |
|---|---:|---:|---:|---:|
| Full | 50 | 4 → 4 | 7 → 5 | 1 / 4 / 0 |
| Full | 75 | 10 → 14 | 11 → 12 | 3 / 0 / 6 |
| Full | 100 | 44 → 28 | 33 → 21 | 11 / 0 / 0 |
| Full | 125 | 108 → 67 | 95 → 24 | 9 / 0 / 0 |
| Unit propagation only | 50 | 175 → 23 | 184 → 16 | 5 / 0 / 0 |
| Unit propagation only | 75 | 1,035 → 96 | 926 → 57 | 9 / 0 / 0 |
| Unit propagation only | 100 | 5,273 → 274 | 5,188 → 166 | 3 / 0 / 0 |

- **With unit propagation only,** the tree is plain DPLL, and the shortest rule used about 10, 14 and 33 times fewer leaves at the three sizes (median paired ratios). At 100 variables the frequency rule reached the limits on 8 of the 11 UNSAT formulas, so its median there covers the easiest three. One tree reached the leaf limit. The other seven finished, but tree and proof check together took longer than the 240-second limit. A rerun of one gave 11,733 leaves, and `check.py` accepted its proof after 459 s in all. The shortest rule finished and checked all 20.
- **With the full pipeline,** both rules decided all 80 formulas. They were close at 50 and 75 variables. At 100 and 125 variables the shortest rule used fewer leaves on every UNSAT formula, with median ratios of 0.68 and 0.59, and its median time at 125 variables was 4.0 s against 12.1 s.
- **Growth.** From 50 to 125 variables, the UNSAT median leaves doubled every 18.9 variables under the shortest rule and every 15.2 under the frequency rule. The second figure matches the scaling measurements above.
- **The trees stay far below the bound.** At 125 variables the bound is about `2^109` leaves, and the median UNSAT tree had 67.

These are four sizes of one family, so the fits describe this sample only. The default rule stays unchanged, so archived results still reproduce.

[`tests/test_bounded_tree.py`](tests/test_bounded_tree.py) builds 1,684 trees on small formulas, with the full pipeline and with unit propagation only. Every verdict matched an exhaustive truth table, every answer passed `check.py`, and no tree exceeded its bound. Twenty-one small trees met the bound exactly. The default rule is unchanged: on 854 trees, the edited module returned the same status, key or proof and statistics as the previous version.

## A lower bound for every branching rule

The previous section gives an upper bound. In the other direction, **no branching rule makes Frontier's tree polynomial on random unsatisfiable 3-SAT.** Apart from a parity or spectral certificate at the root, every refutation the tree returns is a compact resolution proof. Resolution is known to need exponential size on these formulas.

**Theorem.** Let `F` be an unsatisfiable CNF with `n` variables, and let `S(F)` be the fewest derived clauses in a resolution refutation of `F`. Every refutation that `backdoor_tree` returns without an XOR or spectral certificate has at least `S(F) / (n(p + 1))` leaves. This holds for either rule, any `branch_order` and any pipeline options. Here `p` is the largest number of lemmas the pipeline returns at one leaf: `p = 1` with unit propagation only, and `p ≤ 3n + 1 + max(2n² + 2, 400,000)` with the full pipeline.

**Proof.**

1. **Each lemma is a short resolution derivation.** `check.py` accepts a lemma `C` when unit propagation from the negation of `C` reaches a falsified clause. Resolve that clause with the reason of each propagated literal, latest first. Each step removes one propagated variable, so after at most `n` steps only a clause `C' ⊆ C` remains. Beame, Kautz and Sabharwal (2004) call this trivial resolution. Replacing `C` by `C'` in the database only strengthens unit propagation, so every later lemma is still accepted, and the final empty clause ends a resolution refutation. A certificate with `L` lemmas therefore gives `S(F) ≤ nL`.
2. **The tree's certificate has fewer than `p + 1` lemmas per leaf.** Each leaf contributes the pipeline's lemmas, weakened by its branch, and each of the `leaves − 1` internal nodes adds one lemma. So `L ≤ p · leaves + leaves − 1`.
   - Failed-literal probing and common consequences add at most three lemmas per variable they fix, plus the empty clause. A leaf's recognizer adds at most 2 lemmas (2-SAT), 1 (Horn and its variants), `2n² + 2` (binary coverage) or 400,000 (bounded elimination, capped by its work limit). This gives the bound on `p`.
   - The tree cannot weaken an XOR certificate or spectral evidence, so it accepts either only at the root. A lower node with a parity refutation branches instead, and spectral recognition does not run below the root.
3. Together, `S(F) ≤ nL < n(p + 1) · leaves`.

**Corollary: random 3-SAT.** Fix a ratio `Δ`. Consider a random 3-CNF with `Δn` clauses. As `n` grows, the probability tends to 1 that it is satisfiable, or that every refutation `backdoor_tree` returns has at least `2^(δn)` leaves, where `δ > 0` depends only on `Δ`. Above ratio 4.4898, the formulas are unsatisfiable with probability tending to 1 (Díaz, Kirousis, Mitsche and Pérez-Giménez 2008). There the tree needs `2^(δn)` leaves with probability tending to 1.

- **Resolution is exponential.** Chvátal and Szemerédi (1988) proved exponential lower bounds for random 3-CNF at large enough fixed ratios. Ben-Sasson and Wigderson (2001) derive the bound from expansion, which random 3-CNF has at every fixed ratio with probability tending to 1. Every refutation, if one exists, has width `Ω(n)`, and their size–width relation gives `S(F) = 2^Ω(n)`.
- **`p` is polynomial,** so dividing by `n(p + 1)` keeps the bound exponential.
- **A root parity certificate almost never arises.** The affine recognizer accepts a set of clauses only when each one shares its exact variable set with another clause. A single clause on `w ≥ 2` variables allows `2^w − 1` assignments, which is not a power of two, so it is not an affine set. Two clauses on the same variables come from two input clauses sharing at least two variables. A random formula has about `9Δ²` such pairs. The expected number of pairs that share a clause or a variable with another pair is `O((Δ³ + Δ⁴)/n)`. So with probability tending to 1 the pairs are variable-disjoint. Every connected set of such clauses then has at most two clauses with at least two literals each, which is satisfiable. With unit propagation only, no recognizer runs and this step is not needed.
- **Root spectral evidence almost never arises.** [`spectral_check.py`](spectral_check.py) accepts evidence only when `512d + k(u + v) < 512p` with `u, v ≥ 1`, so it needs `p > k/256`. Here `p` counts pairs of 3-clauses that share exactly two variables, and `k` counts the variables in 3-clauses. A random formula has about `9Δ²` such pairs on average, while `k` grows linearly with `n`. By Markov's inequality, the condition fails with probability tending to 1. This matches the Feige–Ofek method, which needs about `n^1.5` clauses.

**What it covers.** The deletion-backdoor route, `solve_by_backdoor`, is a tree with a fixed branch order, so it is covered. So is `pipeline.solve` on its own, a single leaf with polynomially many lemmas. On large random unsatisfiable formulas it therefore returns `UNKNOWN` with probability tending to 1. The measured growth, one doubling per 15–19 variables, is consistent with the theorem, which gives no constant.

**What it does not cover.**

- **Satisfiable formulas.** A tree on a satisfiable formula stops at its first solution, and nothing here bounds how long that takes.
- **Particular sizes.** The probabilities are asymptotic, with large constants in the parity step, so the corollary says nothing about a particular size such as 100 variables.
- **Stronger certificates.** A method whose certificates go beyond resolution, through parity reasoning below the root or new extension variables, is not ruled out by this argument. [EXTENSIONS.md](EXTENSIONS.md) tests extension variables found by search.

The ingredients are standard. The new part is checking that they apply to every refutation Frontier's tree can return.

**Checked conversion.** [`resolution.py`](resolution.py) performs step 1 explicitly, and its `check_resolution` verifies every resolution step independently. [`tests/test_resolution.py`](tests/test_resolution.py) converted 1,074 refutations, from `pipeline.solve`, `solve_by_backdoor`, and both tree rules with both pipelines. The formulas were the small test formulas, random 3-SAT up to 60 variables and pigeonhole formulas up to 6 → 5. No lemma needed more than `n` steps, and one four-variable formula used the whole `n · L` allowance. The 33 XOR certificates all came from a tree's root or the pipeline itself, and the converter rejected them as expected. On random 3-SAT at ratio 5.0 with 40–60 variables, certificates of 17 to 623 lemmas became refutations of 143 to 1,460 resolution steps.

## What this does and does not establish

A supplied deletion set of size `k` gives an enumeration bound of `2^k · poly(N)`. Finding and using a minimum set for the three fixed classes costs `2^O(k) · poly(N)` with sufficient resources. A completed full tree with `L` leaves has `2L − 1` nodes. Each node invokes the polynomial-time pipeline. Under the shortest-clause rule, every 3-CNF is decided in `O(1.8393^n · poly(N))` time. Conversely, a refutation without a parity or spectral certificate needs at least `S(F) / (n(p + 1))` leaves under every rule, which is `2^Ω(n)` on random unsatisfiable 3-SAT with probability tending to 1. The measurements supply no family-wide polynomial bound on the adaptive tree for arbitrary 3-SAT.

The [verification package](ratio-4.26/LockLab-426-Checks.zip) contains the reconciliation script, timing profiles, 40 fresh formulas and their checked answers. The [investigation guide](ratio-4.26/) explains how to reproduce the checks without overwriting the archived results.

## Running it

Run the last four commands in a disposable checkout. They overwrite benchmark files in `results/`.

```sh
python3 solvers/frontier/backdoor.py                  # small demonstration
python3 solvers/frontier/tests/test_backdoor.py       # brute-force checks
python3 solvers/frontier/tests/test_bounded_tree.py   # shortest-clause rule and its bound
python3 solvers/frontier/tests/test_resolution.py     # refutations as explicit resolution
python3 solvers/frontier/backdoor_measure.py --per-family 40  # 725 inputs
python3 solvers/frontier/backdoor_scaling.py          # growth at ratio 4.26
python3 solvers/frontier/backdoor_exact.py            # exact minimum backdoors
python3 solvers/frontier/backdoor_bound.py            # the two branching rules at ratio 4.26
```
