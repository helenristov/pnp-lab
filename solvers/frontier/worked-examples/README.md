# Frontier worked examples

These 14 inputs accompany the [mathematical procedures](../../../README.md#mathematical-procedures). Each row pairs a satisfiable formula with an unsatisfiable one. Horn and dual Horn have separate examples. Clause–variable matching has a [one-sided guarantee](../../../README.md#mathematical-procedures), so it has no SAT/UNSAT pair here.

## Run from the repository root

Use a full checkout and Python 3.12. No packages, compiler or network access are needed. Keep assertions enabled because the checker uses them.

```sh
python3 -BS solvers/frontier/worked-examples/verify.py
```

The final line should read **PASS: 14 examples, 28 certificate checks**. A failed check exits with a nonzero status. To inspect the evidence or run the independent truth tables alone, use

```sh
python3 -BS solvers/frontier/worked-examples/verify.py --show
python3 -BS solvers/frontier/worked-examples/truth_tables.py
```

## Inputs and expected results

The SAT witness is one valid bit string in variable order $x,y,z,w$, using only the variables present. A 1 means true. The model count refers to the SAT input. Every UNSAT input has zero models.

| Method | SAT input | UNSAT input | Witness | Models |
|---|---|---|---|---:|
| 2-SAT | [two_sat-sat.dimacs](two_sat-sat.dimacs) | [two_sat-unsat.dimacs](two_sat-unsat.dimacs) | `11` | 1 |
| Horn | [horn-sat.dimacs](horn-sat.dimacs) | [horn-unsat.dimacs](horn-unsat.dimacs) | `111` | 1 |
| Dual Horn | [dual_horn-sat.dimacs](dual_horn-sat.dimacs) | [dual_horn-unsat.dimacs](dual_horn-unsat.dimacs) | `000` | 1 |
| Renamable Horn | [renamable_horn-sat.dimacs](renamable_horn-sat.dimacs) | [renamable_horn-unsat.dimacs](renamable_horn-unsat.dimacs) | `0010` | 2 |
| Binary coverage | [binary_coverage-sat.dimacs](binary_coverage-sat.dimacs) | [binary_coverage-unsat.dimacs](binary_coverage-unsat.dimacs) | `110` | 2 |
| Affine (XOR) | [affine-sat.dimacs](affine-sat.dimacs) | [affine-unsat.dimacs](affine-unsat.dimacs) | `0001` | 4 |
| Bounded elimination | [elimination-sat.dimacs](elimination-sat.dimacs) | [elimination-unsat.dimacs](elimination-unsat.dimacs) | `000` | 1 |

Each file uses DIMACS CNF with one clause per line. A negative integer denotes a negated variable and zero ends the clause. The `.dimacs` suffix keeps these teaching examples out of the [benchmark scan](../measure.py), which collects `.cnf` files.

## What the scripts verify

1. [truth_tables.py](truth_tables.py) enumerates every assignment for each two- to four-variable input. It checks the exact model count and the displayed SAT witness without importing solver code.
2. [verify.py](verify.py) calls both the [named recognizer](../recognizers.py) and the [full pipeline](../pipeline.py) on the same input. It compares both verdicts with the truth table and checks that returned SAT assignments belong to the model set.
3. [check.py](../check.py) checks both certificates against the original clauses. It evaluates SAT assignments, replays reverse unit propagation steps and checks XOR evidence when supplied.

The direct calls illustrate the named rules, including unit clauses in the Horn examples. The ordinary pipeline can simplify these inputs before reaching the named method. Different valid witnesses or proof steps are allowed. These tests verify the examples, not asymptotic running times.
