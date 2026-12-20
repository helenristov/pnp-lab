# Unified-SCC and Native-SCC

[Solver guide](../../README.md#solver-guide) · [Paper 06](../../research-papers/06/) · [Verification](../../research-papers/06/CHECKS.md) · [Original solvers](../)

Both solvers check the width of the input before starting the original search. If every clause contains at most two literals, they decide the formula using strongly connected components (SCCs) in the [implication graph](two_sat.py). A variable and its negation in the same component give a contradiction. Otherwise the order of the components gives a satisfying assignment.

| Entry point | 2-SAT | 3-SAT with at least one three-literal clause |
| --- | --- | --- |
| [Unified-SCC](unified_scc.py) | SCC, no branching | [Original Unified](../../benchmarks/unified/), up to 128 variables |
| [Native-SCC](native_scc.py) | SCC, no branching | [Original Native](../fast.py), up to 256 variables |

The polynomial-time guarantee covers **all 2-SAT formulas**, including unsatisfiable ones. The original 3-SAT engines retain their existing limits and search behavior. The SCC method is classical. [Paper 06](../../research-papers/06/) identifies a family on which the old search grows exponentially and proves the bound for these two new entry points.

## Try it

From the repository root, use Python 3.10 or later. Neither 2-SAT example requires a compiler.

```sh
python3 -BS solvers/scc/unified_scc.py solvers/scc/examples/forced.cnf
python3 -BS solvers/scc/native_scc.py solvers/scc/examples/connected-w7-k16.cnf --json
```

The [first example](examples/forced.cnf) prints `s SATISFIABLE` and `v 1 2 -3 0`. Variables 1 and 2 are true and variable 3 is false. The final zero ends the assignment.

The [second example](examples/connected-w7-k16.cnf) has 118 variables and 568 clauses. The original Unified and Native each made 131,071 main search calls. Both new solvers answer **UNSAT with zero main search calls**. In the JSON certificate, follow clauses 4 and 3 from variable 1 to its negation, then clauses 2 and 1 back. Clause numbers start at 1 in input order. An empty clause is itself a certificate.

Use `--decision-only` for a 2-SAT answer without a full assignment or certificate. Use `--json` for machine-readable results. Either flag works with both commands.

## Python interface

```python
from solvers.scc.unified_scc import UnifiedSCC
from solvers.scc.native_scc import NativeSCC

for solver in (UnifiedSCC(), NativeSCC()):
    answer = solver.solve(2, [(1,), (-1, 2)])
    assert answer["status"] == "SAT" and answer["key"] == "11"
    assert solver.decide_2sat(1, [(1,), (-1,)]) == "UNSAT"
```

- Supply a nonnegative variable count and a list or tuple of clauses. Each clause is a list or tuple of signed, nonzero integers with absolute values from 1 through the declared count. Omit DIMACS terminators in Python.
- On 2-SAT, `solve` returns a bit string in variable order for SAT or `None` for UNSAT. The `two_sat` record contains the graph size and any contradiction certificate. Unified-SCC keeps the original search counters under `work`. Native-SCC keeps them at the top level.
- The 2-SAT path accepts empty clauses, units, repeated literals and tautologies. It bypasses the fixed masks and clause cap. The full assignment takes one bit per declared variable. For very sparse declarations, `decide_2sat` avoids that output cost and rejects wider inputs.
- For 3-SAT, `solve` accepts at most 100,000 clauses with distinct variables within each clause, subject to the limits in the table. The original engines require a C++17 build environment. Use Linux or WSL with CPython 3.12, development headers and `g++` to reproduce the published runs.
- `NativeSCC(rewrite=True)` enables the original optional rewrite on wider formulas. Paper 06 includes this setting as a third test configuration. Both Native settings use the same 2-SAT check first.

## Verify the results

```sh
python3 -BS solvers/scc/tests/verify.py
```

The [test runner](tests/verify.py) checks both entry points, their certificates and the original 3-SAT paths. Add `--quick` to skip the exhaustive loop. Both modes exercise compiled code. Keep Python assertions enabled.

[408 comparisons](tests/before-after.csv) · [Test transcript](tests/records/checks.txt) · [Reproduce the original runs](../../research-papers/06/CHECKS.md) · [Checksums](SHA256SUMS)
