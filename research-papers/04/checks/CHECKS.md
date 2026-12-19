# Finite checks for the Note 17 working paper

The companion verifies numerical constants, fixed local patterns and two explicit resolution derivations. It contains no general SAT procedure, proof search, generated benchmarks or timing comparison.

## Run

Use Python 3.10 or later with assertions enabled. No external packages or network access are needed. In the directory containing this file, run

```sh
python3 -B verify.py
```

The complete output is recorded in `expected.txt`. A successful run ends with `PASS`. To compare it directly on a system with `diff`, run

```sh
python3 -B verify.py | diff -u expected.txt -
```

## What is checked

- **Constants.** Exact rational arithmetic encloses the exponential at 1 using terms through degree 10 and a geometric bound on the remaining factorial tail. The natural logarithm of 2 uses eight terms of twice the inverse hyperbolic tangent series at 1/3 and an upper bound on its tail. Taking fourth powers avoids floating-point exponents. The script checks the expansion bracket at the cutoff, the owner coefficient, the odd-hit estimate and the constants in the cycle sum.
- **Three substitution modes.** The original one-owner estimate, with bracket at most 7e/64, is retained for uniqueness. A separate bound counts new clauses. A constant charges every nonexternal row among its eight rows of the falsified type. A copy charges half of one plus the number of nonexternal rows among all sixteen. The copy charge covers both signs and all possible copy sources. For five rational square roots of u = s/n, the check expands the corresponding binomial moments directly.
- **Endpoint arithmetic.** For a total charge at least λs, the union bound has bracket `e u^(λ−1) [2(3−2u)^8 + u^(−1/2)(1+2√u−2u)^16]`. At λ = 59/10 the bracket increases to a value strictly between 0.7873836 and 0.7873837 at u = 1/8. The check uses rational enclosures of e and √2 and takes tenth powers. At λ = 5 the bracket is less than `38000 u^(7/2)`, tending uniformly to zero for s at most 10√n. The script checks the numerical margins in the new-clause count after subtracting at most s or √n deletions. The uniform probability argument is given in the paper.
- **Collisions.** Three distinct old rows contributing to a single triple would have 27 ordered choices of partner pairs. In 21 cases a pair repeats, giving a four-cycle. The six assignments with all three pairs distinct give a six-cycle. The script checks the incidences of each cycle.
- **Counts.** For each dimension from 3 through 32, the three kinds of row incidences at a fixed variable pair give total weight 216 divided by the dimension minus one. The script checks the expected support bound for each positive support size in those dimensions, 525 comparisons in total. It also evaluates the boundary inequalities for 2 through 11 rows and all eight patterns of hits against four odd-positive signings.
- **Owner quantifiers.** A fixed local pattern at variable 1 uses two rows of each type, with partner pairs (2,3), (4,5), (6,7) and (8,9). Two constant images and both signs of eight possible copy sources cover its 18 local substitutions. The script checks at least two distinct new binary supports per constant and at least three distinct new triple supports per signed copy. These are local counts for one owner. A separate pair of count vectors, (3,0) and (0,3), illustrates why separate witnesses for the two types do not suffice. For the same owner with counts (3,3), losing any single row preserves both counts at level two.

## Fixed counterexamples

The signed integers 1, 2, 3 and 4 stand for the variables x, y, z and w. A minus sign indicates negation. Each proof check receives both parents, the pivot and the proposed resolvent.

1. **Shared pair.** The clauses `(x OR y OR z)` and `(x OR NOT y OR NOT w)` share x and y. Replacing y by the negation of w leaves one tautology and the resolvent `(x OR z OR NOT w)`. All sixteen truth assignments satisfy the implication from the original conjunction to its image. This fixture lacks the incidence girth hypothesis.
2. **Seven clauses.** Take all signings of the triple x, y, z except the all-negative signing. Exactly the row 111 survives. Resolving the four positive-x clauses in two pairs on z gives `(x OR y)` and `(x OR NOT y)`. Resolving those on y gives x. Three further steps resolve x with the remaining negative-x clauses to give the three images under x set to 1. This is six inferences, or thirteen lines including all seven input clauses. The three-variable example alone is below the size needed for a nonempty substitution under the one-eighth cutoff. Three disjoint copies reach nine variables and the same local proof applies in one copy. Repeated supports still violate the girth hypothesis.

## Scope

The script checks finite details. The simultaneous probability statement, the passage to arbitrary sufficiently large dimensions, the semantic support argument and the resolution width-to-size implication rely on the mathematical proofs. The two examples illustrate the role of structural hypotheses. Neither is a sample from the asserted large family.
