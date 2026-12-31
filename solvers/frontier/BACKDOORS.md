# Backdoors: measuring how far a formula is from Frontier

**Design note and first measurements · December 2026 · experimental**

Frontier answers `UNKNOWN` whenever some part of a formula falls outside its
seven polynomial-time methods. `UNKNOWN` says nothing about *how far* outside.
A **backdoor** turns that yes/no answer into a number.

## Definitions

A set of variables `B` is a **strong backdoor** into a class `C` when every
assignment to `B` leaves a formula in `C` (Williams, Gomes and Selman, 2003).
Trying all `2^|B|` assignments then decides the formula, so a formula with a
backdoor of size `k` is solved in `2^k · poly(n)` time. Every formula has a
backdoor of size at most `n`, so this applies to arbitrary 3-SAT. The guarantee
degrades gracefully with `k` instead of stopping at `UNKNOWN`.

A **backdoor tree** (Samer and Szeider, 2008) branches on different variables
in different branches. Its leaves are decided by the class. The number of
leaves can be much smaller than `2^k` for the smallest strong backdoor `k`.

This note uses two kinds of class.

| Class | What a leaf must be | Why it is decided in polynomial time |
|---|---|---|
| **2-CNF** | every remaining clause has at most two literals | strongly connected components (Frontier's `2-SAT`) |
| **Horn** | at most one positive literal per remaining clause | unit propagation (Frontier's `Horn`) |
| **dual Horn** | at most one negative literal per remaining clause | unit propagation (Frontier's `dual Horn`) |
| **Frontier** | the full pipeline returns SAT, or UNSAT with a RUP proof | every Frontier stage is polynomial |

For 2-CNF, Horn and dual Horn, assigning a variable only shortens or removes
clauses, so the **deletion backdoors** are strong backdoors (Nishimura, Ragde
and Szeider, 2004) and they reduce to covering problems:

* **2-CNF:** `B` must contain a variable of every clause with three or more
  literals. This is a 3-hitting set.
* **Horn:** in every clause, all positive variables but one must be in `B`.
  This is a vertex cover of the graph joining positive variables that share a
  clause. Dual Horn is the same with negative literals.

Minimum hitting sets and vertex covers are NP-hard to compute in general, so
`backdoor.py` reports an **interval**. A greedy cover is an upper bound. A set
of pairwise disjoint clauses (2-CNF) or a matching (Horn) is a lower bound,
because each needs its own backdoor variable. These intervals are exact
statements about each formula, not estimates.

The **Frontier backdoor tree** is a heuristic upper bound: branch on the
variable that appears most often in clauses of width three or more, run the
full pipeline at each node, and stop a branch once it is decided.

## Certificates need no new checker

Every answer passes through the existing [`check.py`](check.py), unchanged.

* **SAT:** a leaf's assignment, together with the branch literals, is checked
  against the original formula.
* **UNSAT:** a leaf under branch assignment `β` returns RUP lemmas for
  `F ∧ β`. Adding the negation of `β` to each lemma gives clauses that are RUP
  for `F` itself, since assuming `β` restores the leaf's propagation. The
  leaf's empty clause becomes the clause `¬β`. At an inner node, the clause
  for the shorter path is RUP from its two children's clauses, and the root
  yields the empty clause.

A leaf whose UNSAT answer ends in an XOR certificate rather than the empty
clause cannot be weakened this way, so the tree branches further below it.
The proof grows by at most the leaves' lemmas plus one clause per node.

## First measurements

[`backdoor_measure.py`](backdoor_measure.py) took up to 40 evenly spaced
formulas from each benchmark family, 725 in all. Each tree could use up to
4,096 leaves and 30 seconds, and each formula was stopped after 60 seconds.
Every SAT and UNSAT answer passed `check.py`. Full table:
[`results/backdoors-summary.md`](results/backdoors-summary.md). Per formula:
[`results/backdoors.csv`](results/backdoors.csv).

**Branching closed almost every gap.** Frontier alone decided 473 of the 725
sampled formulas. The backdoor tree decided 723. The two left were pigeonhole
formulas with 8 and 9 pigeons, which reached the time limit.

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

Four observations:

1. **On these sizes the distance is small.** Fifty-variable SATLIB formulas
   need about five Frontier calls, and 100-variable random formulas at the
   threshold about forty. The median depth of these trees is at most eight
   fixed variables, far fewer than any deletion backdoor below.
2. **Pigeonhole trees grow quickly:** 1, 7 and 45 leaves for 5, 6 and 7
   pigeons, then beyond the limits. Resolution proofs for pigeonhole formulas
   are known to be exponentially long, and the tree's UNSAT certificates are
   checked by unit propagation, so fast growth is expected.
3. **Proving every branch decided is hardest for satisfiable formulas at
   ratios 2 to 3.5,** not at the threshold. Complete trees needed a median of
   349 leaves at ratio 2.0 and 462 at ratio 3.5. None of the forty at ratio
   3.0 finished within the limits. Finding one solution there took one or two
   leaves. Many partial assignments leave a satisfiable formula with no
   structure that Frontier recognizes. The complete tree measures that, while
   the first-solution count measures solving.
4. **The simple classes alone are far away.** The smallest deletion backdoor
   into 2-CNF, Horn or dual Horn covers roughly a sixth to a half of the
   variables in every family, including the ones Frontier decides outright.
   Frontier's propagation, probing and recognizers do most of the work, so the
   tree is the more informative measure.

These numbers come from formulas of at most 200 variables, apart from a
sample of repository files. They show how far each formula is from Frontier,
not how the distance grows with size. The scaling test below measures that.

## Exact minimum backdoors

The intervals above come from a greedy cover and a packing bound.
`exact_backdoor` finds the true minimum by fixed-parameter search, which runs
in `2^O(k) · poly(n)` time for a backdoor of size `k` (Nishimura, Ragde and
Szeider, 2004):

* **Horn and dual Horn** are vertex cover problems. The search removes
  isolated vertices, gives way to the neighbour of a degree-one vertex, takes
  any vertex with more neighbours than the remaining budget, and otherwise
  branches on a maximum-degree vertex: either it, or all its neighbours. A
  matching bound prunes the search.
* **2-CNF** is a hitting-set problem. Some three remaining variables of an
  overfull clause must lose one, so the search branches three ways, pruned by
  the packing bound.

`solve_by_backdoor` then branches on the backdoor it found, using only that
class's recognizer. Together they realize the guarantee: a formula with a
deletion backdoor of size `k` into Horn, dual Horn or 2-CNF is found and
decided in `2^O(k) · poly(n)` time, so in polynomial time when `k = O(log n)`.

The brute-force tests confirm that the search returns the true minimum on all
957 small cases and that branching on it decides each formula correctly. On
16 benchmark formulas of up to 100 variables, the Horn and dual Horn minimums
also matched an independent exact computation, a maximum clique in the
complement graph with networkx.

[`backdoor_exact.py`](backdoor_exact.py) ran the search on the same 725
formulas, with a budget of 200,000 search nodes for Horn and dual Horn and
20,000 for 2-CNF. Full table:
[`results/backdoors-exact-summary.md`](results/backdoors-exact-summary.md).

| Family | Variables | Exact Horn minimum (median) | Exact dual Horn minimum (median) | Exact 2-CNF minimum |
|---|---:|---:|---:|---|
| SATLIB | 50 | 30 | 31 | beyond the budget |
| Parity | 42 | 28 | 28 | 12 (30 of 40) |
| Random 3-SAT, ratio 0.5 | 100 | 21 | 22 | 20 (27 of 40) |
| Random 3-SAT, ratio 4.26 | 100 | 59.5 | 61 | beyond the budget |
| Hidden Horn | 200 | 95 | 93 | beyond the budget |
| 3-XOR, density 0.95 | 150 | 85 | 85 | beyond the budget |
| Pigeonhole 5→4 to 9→8 | 20–72 | 15, 24, 35, 48, 63 | 16, 25, 36, – , – | 10, 18, 28, 40, 54 |

Three observations:

1. **The search reaches large sizes.** It proved Horn minimums for 632 of the
   725 formulas and dual Horn minimums for 625, at sizes up to about 110.
   Vertex cover on these sparse graphs reduces well. Only the dense banded
   formulas ran out of budget. 2-CNF minimums were found for 95 formulas, the
   small and sparse ones.
2. **The greedy cover was usually not optimal.** For Horn it was larger than
   the minimum in 507 of the 632 exact cases, by about 2.6 variables on
   average. For dual Horn, 504 of 625. The greedy intervals reported earlier
   remain correct, since each contains the minimum.
3. **The minimums grow in proportion to `n`.** They cover about 20% to 60% of
   the variables in the random and structured families, around 60% for
   random 3-SAT at the threshold, and 75% to 90% for the larger pigeonhole
   formulas. So these
   deletion backdoors never come close to `O(log n)` on the benchmark, and the
   `2^k` guarantee gives nothing better than search there. Even formulas that
   Frontier decides at once have large minimums. Hidden Horn formulas need
   about 95 of 200 variables for plain Horn, because their signs are flipped:
   they are renamable Horn, a class Frontier recognizes directly, with
   backdoor size zero. The Frontier backdoor tree, which uses every Frontier
   method at each leaf, is the far more informative distance.

## Scaling at the threshold

[`backdoor_scaling.py`](backdoor_scaling.py) uses the same random 3-SAT
formulas at ratio 4.26 as the [Native-SCC scaling test](README.md#scaling-test),
20 at each size, so the two can be compared formula for formula.
Unsatisfiable formulas get a complete tree. Its leaves are the pieces of a
checked refutation. Satisfiable formulas are counted up to the first solution.
Each formula had 150 seconds, with a hard stop at 240. Every answer passed
`check.py`. Full table: [`results/backdoor-scaling-summary.md`](results/backdoor-scaling-summary.md).

| Variables | SAT / UNSAT / limit | UNSAT: median leaves (depth) | UNSAT: median proof lemmas | SAT: median Frontier calls to first solution | Native-SCC median search nodes |
|---:|---:|---:|---:|---:|---:|
| 50 | 15 / 5 / 0 | 4 (3) | 41 | 7 | 10.5 |
| 75 | 11 / 9 / 0 | 10 (5) | 135 | 11 | 28.5 |
| 100 | 9 / 11 / 0 | 44 (8) | 609 | 33 | 84 |
| 125 | 11 / 9 / 0 | 108 (11) | 1,712 | 95 | 142.5 |
| 150 | 12 / 6 / 2 | 292.5 (12.5) | 5,088 | 214.5 | 302 |
| 175 | 9 / 0 / 11 | – | – | 653 | 992 |

At 150 variables the median covers the six refutations that finished. The two
formulas stopped at the limit were not refuted in time, so the true median is
probably higher. At 175 variables no refutation finished within the limits,
while all nine satisfiable formulas were solved.

| Series, sizes 50–125 | Doubles every | Polynomial exponent | R² exponential | R² polynomial |
|---|---:|---:|---:|---:|
| UNSAT tree leaves | 15.2 variables | 3.67 | **0.990** | 0.970 |
| SAT Frontier calls to first solution | 19.4 variables | 2.82 | **0.972** | 0.913 |
| Native-SCC search nodes (50–175) | 20.0 variables | 3.44 | **0.990** | 0.967 |

**The distance grows exponentially, as the theory predicts.** Refutation
trees roughly double every 15 variables, a little faster than Native-SCC's
search, which doubles every 20 on the same formulas. Proof size grows about
120-fold from 50 to 150 variables. The exponential model fits better than the
polynomial one in each series, though four sizes cannot settle the shape on
their own. This is the expected outcome. The leaves of these trees are
refuted by unit propagation and probing, so each refutation is a resolution
proof, and resolution refutations of random 3-SAT at this density are known to
need exponential size (Chvátal and Szemerédi, 1988).

So backdoors make Frontier's `UNKNOWN` informative and decide every formula
with a checked certificate. On random formulas near the threshold the backdoor
grows with `n`, and no polynomial-time guarantee follows.

## What this does and does not establish

* A backdoor of size `k` into Horn or 2-CNF gives a proven `2^k · poly(n)`
  bound for that formula, and a backdoor tree with `L` leaves a bound of
  `L · poly(n)`.
* The measurements describe the benchmark formulas. They do not give a
  polynomial-time guarantee for any new family, since `k` grows with `n` on
  random 3-SAT, as expected from known resolution lower bounds.
* Finding a minimum backdoor is itself hard in general. The tree is a
  heuristic, so a large tree is an upper bound on the distance, not a lower
  bound.

## Running it

```sh
python3 solvers/frontier/backdoor.py                  # small demonstration
python3 solvers/frontier/tests/test_backdoor.py       # brute-force checks
python3 solvers/frontier/backdoor_measure.py          # benchmark measurement
python3 solvers/frontier/backdoor_scaling.py          # growth at ratio 4.26
python3 solvers/frontier/backdoor_exact.py            # exact minimum backdoors
```
