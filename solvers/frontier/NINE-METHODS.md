# Frontier with nine recognition methods

**31 December 2026 · Experimental results pending independent review**

Direct Frontier tries polynomial-time checks and returns a certificate or `UNKNOWN`. Adaptive Frontier can branch on unresolved inputs. The seven original recognition categories retain their order. Horn and dual Horn count as one category with two implementations.

## What changed on the benchmark?

The replay of revision `7b1d105` matched all archived direct outcomes. We matched 2,855 records by identity, dimensions and ordered SHA-256 digest across 23 family groups and 2,804 distinct ordered inputs.

| Direct solver | SAT | UNSAT | Decided | UNKNOWN |
|---|---:|---:|---:|---:|
| Seven methods | 323 | 220 | 543 | 2,312 |
| Nine methods | 325 | 220 | **545** | **2,310** |

Every previous decision was retained. All 545 definite outputs passed certificate checks and agreed with the reference answers. Two former declines now have SAT assignments from majority voting. Both [equal.cnf](../../experiments/concealed/examples/equal.cnf) and [free.cnf](../../experiments/concealed/examples/free.cnf) contain 81 variables and 1,080 clauses.

On the original inputs in isolation, voting found 41 assignments. The original solver already decided 39 of those inputs. The spectral criterion refuted zero benchmark inputs.

The 2,310 direct declines comprise 2,000 SATLIB records, 200 random formulas at fixed ratios 2 through 5, 80 mixed formulas, 26 repository CNFs and four pigeonhole records. Rechecking the archived adaptive certificates established 1,214 SAT and 1,096 UNSAT among those declines. We replayed previously saved adaptive evidence without repeating adaptive search.

### Why the direct checks declined

Every raw majority assignment on these 2,310 inputs missed at least one clause. For all 1,096 independently verified UNSAT inputs in that group, the spectral inequality was impossible even before any matrix test. Nine lacked eligible pairs. The remaining 1,087 had a weighted sign imbalance at least as large as the pair count. Both matrices have zero trace, so their largest eigenvalues are nonnegative. This leaves no room for the required strict upper bounds.

| First reason for spectral decline | Verified SAT | Verified UNSAT |
|---|---:|---:|
| No eligible pairs | 7 | 9 |
| Imbalance at least as large as the positive pair count | 1,199 | 1,087 |
| One matrix entry already excludes the available bounds | 4 | 0 |
| No admissible pair of exact bounds at resolution 1/256 | 4 | 0 |
| **Total** | **1,214** | **1,096** |

[Full verification package](nine-methods/) · [Family comparison](results/nine-families.csv) · [Integration tests](tests/test_dense.py)

## Separate dense experiments

| Comparison set | Original direct | New method alone | New direct | Added |
|---|---:|---:|---:|---:|
| 140 satisfiable controls and planted formulas | 87 | 51 majority | **105 SAT** | **18** |
| 90 uniform random formulas at six densities | 26 | 27 spectral | **30 UNSAT** | **4** |

The direct pipeline certified all 80 small SAT-conditioned samples and 25 of 60 larger planted comparisons. A further 120 planted scaling inputs received only the raw vote, which passed on 75. Across both SAT grids, the independent checks accepted 126 of 260 raw votes and rejected 134. The 90 uniform samples include 30 fixed-ratio controls. All four new refutations occurred at $m=10n^{3/2}$. The pilots have different sampling schemes. They are reported separately from the benchmark, and some controls overlap with it. There is no guarantee that a particular formula will be decided at any specified density.

## Method 8 · Majority voting

For each variable count positive and negative occurrences. Choose true if positive occurrences are more frequent and false otherwise. An assignment passes only if it satisfies every clause. A failed vote leaves the status open. On `(1,2,3)` and `(-1,-2,-3)` the all-false tie break misses the first clause while `001` satisfies both.

[The recognizer](recognizers.py) operates on residual components, with a full normalized vote available after simplification or component splitting. Normalization removes tautologies and merges repeated literals within clauses. Duplicate clauses retain their multiplicity. Complete assignments are verified against the input. The standalone vote plus verification takes linear time in the number of variables and literal occurrences. Earlier recognition stages have their own costs. For dense planted and SAT-conditioned inputs, see the [sampling assumptions and probability bound](nine-methods/SAT-guarantee.md). See [Flaxman, Theorem 7](https://www.math.cmu.edu/users/adf/research/rand-sat-algs.pdf#page=4) for background.

## Method 9 · Spectral refutation

[The producer](spectral.py) uses the sufficient condition of [Feige and Ofek, Theorem 5.2](https://theoryofcomputing.org/articles/v003a002/v003a002.pdf). Keep original clauses with exactly three distinct variable names. Pair any two occurrences that share exactly two names. A matched clause participates once per partner. Repeated rows are separate occurrences, but equal supports do not form a pair with one another.

Let `P` count pairs and let `r` count all names in the retained triples. Let `D` be the sum of absolute positive-minus-negative occurrence differences by variable, weighted by partner counts. Construct two symmetric zero-diagonal matrices.

* For each weighted clause, add the negative product of literal signs to both mirrored entries of `X` for each of its three variable pairs, multiplied by the clause weight.
* For every match, add the product of all six literal signs to both mirrored entries of `Y` for the two unshared variables.

For a satisfying assignment written as a sign vector, let each literal evaluate to +1 if true and −1 otherwise. For the three values in a satisfied clause, their product equals one minus their sum plus the sum of their pairwise products. Summing over weighted clauses gives a lower bound of `2P − D − r λmax(X)/2` on the sum of clause products. For signs `s,t` the inequality `st ≥ s + t − 1` holds. Summing it over matches makes the sum of matched products at least `P − D − r λmax(X)/2`. The two shared variable signs cancel, so this last sum is bounded above by `r λmax(Y)/2`. A strict violation rules out every satisfying assignment.

The certificate stores `version`, `pairs`, `imbalance_sum`, `u256` and `v256`. For the two positive integer bounds `u,v`, [the checker](spectral_check.py) requires all three conditions.

1. `u I − 256 X` is positive definite.
2. `v I − 256 Y` is positive definite.
3. `512 D + r (u + v) < 512 P`.

The producer searches a finite integer interval by bisection. The checker reconstructs the pair data independently and uses the same exact fraction-free positive-definiteness routine. The separate replay verifier also uses different arithmetic, based on exact row reductions and greatest common divisors. No floating-point tolerance decides a proof. Fixing the denominator can cause abstentions when the spectral gap is small. Polynomial running time follows from polynomially many pairs, a logarithmic number of matrix tests and polynomial bit lengths of the integer minors.

A successful spectral certificate proves the entire formula UNSAT through its retained subformula. An inconclusive test yields no SAT claim. The high-probability analysis for a specific random refuter in the literature does not automatically carry over to these matching and rounding choices.

[The backdoor tree](backdoor.py) permits spectral evidence only at the root. It excludes this recognizer under assumptions. Spectral evidence is kept separate from unit-propagation proofs and parity witnesses.

## Reproduce from the repository root

```bash
python3 -B solvers/frontier/tests/test_dense.py
python3 -B solvers/frontier/tests/test_frontier.py
python3 -B solvers/frontier/measure.py --workers 4
```

The measurement command writes `results/runs-nine.csv` and `results/runs-nine-summary.md`. It also measures a variant without bounded elimination. The stored `results/runs.csv` describes the original seven categories. Use `order=LEGACY_ORDER` from `pipeline` for read-only historical comparisons. The explicit `--legacy` measurement option regenerates the historical ledger, including timing fields. Leave Python assertions enabled for all verification.
