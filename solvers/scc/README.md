# Unified-SCC and Native-SCC

[Solver guide](../../README.md#solver-guide) · [Paper 06](../../research-papers/06/) · [Verification](../../research-papers/06/CHECKS.md) · [Original solvers](../)

Both solvers use the same [strongly connected components routine](two_sat.py) for pure 2-SAT. When the input contains a triple, they first [check whether a binary formula preserves all its solutions](_binary_coverage.py). They only load the original C++ solver if that check fails.

| Input | [Unified-SCC](unified_scc.py) | [Native-SCC](native_scc.py) |
| --- | --- | --- |
| Clauses of width at most two | SCC | SCC |
| Three-literal clauses certified by direct coverage or implication | SCC | SCC |
| Uncertified, normalized 3-CNF | [Unified](../../benchmarks/unified/), up to 128 variables | [Native](../fast.py), up to 256 variables |

The SCC paths need only Python. The polynomial bounds apply to these paths. Uncertified formulas retain the original search behavior.

## Try both certificates

Run from the repository root with Python 3.10 or later.

```sh
python3 -BS solvers/scc/unified_scc.py solvers/scc/examples/chain16-strict.cnf --json
python3 -BS solvers/scc/native_scc.py solvers/scc/examples/implication.cnf --json
```

- **Direct coverage.** In the [first example](examples/chain16-strict.cnf), 200 binary clauses cover all 408 triples. Both solvers return UNSAT with zero main search calls. Section 22 of Paper 06 traces the contradiction back to eight original triples.
- **Logical implication.** In the [second example](examples/implication.cnf), four triples have covering pairs. The fifth follows from those pairs. One additional 2-SAT check certifies it. Both solvers return SAT.
- **Fallback.** The [third example](examples/uncertified.cnf) has a different equivalent 2-CNF. The binary clauses found by these solvers are too weak. A full solve passes the original formula to the original engine. The decision-only interface declines to give a verdict.

Pure 2-SAT examples include [a forced assignment](examples/forced.cnf) and [a connected contradiction](examples/connected-w7-k16.cnf). Without options the programs print `s SATISFIABLE` with a signed model or `s UNSATISFIABLE`.

## What is certified?

The candidate keeps all original short clauses. Each pair of triples with two matching literals and an opposite third literal supplies a binary clause.

$$
(u\lor v\lor w)\land(u\lor v\lor\neg w)\equiv(u\lor v)
$$

The input therefore implies the candidate. The checker proves the reverse implication in two stages.

1. A triple is directly covered if it contains both literals of a binary clause in the candidate.
2. For each other triple, set all three literals false as temporary units in the candidate. An UNSAT result proves that the candidate forces the triple. A SAT result rejects this candidate and leaves the original input unchanged. If the candidate itself is inconsistent, no further tests are needed.

On parsed inputs with $m$ clauses, put $M=m+1$. Direct coverage takes $O(M\log(2M))$ word operations. With $u$ uncovered triples, the implication test gives $O(M\log(2M)+uM)$ including candidate construction and the decision. A full key adds $O(n)$ work and storage. These bounds cover the particular candidate above. They leave general 3-SAT open.

## Python interface

```python
from solvers.scc.unified_scc import UnifiedSCC
from solvers.scc.native_scc import NativeSCC

rows = [(1, 3, 4), (1, 3, -4), (-3, 2, 4), (-3, 2, -4), (1, 2, 4)]
for solver in (UnifiedSCC(), NativeSCC()):
    answer = solver.solve(4, rows)
    assert answer["status"] == "SAT"
    assert answer["coverage"]["method"] == "implication"
    assert answer["coverage"]["checks"] == 1
    assert solver.decide_certified(4, rows) == "SAT"
    assert solver.decide_2sat(1, [(1,), (-1,)]) == "UNSAT"
```

- `solve` automatically selects the route. On SAT, `key` is a bit string for variables 1 through $n$. It is checked against the original input. On UNSAT the key is `None`.
- `decide_2sat` remains restricted to pure 2-CNF. `decide_certified` and the CLI flag `--decision-only` accept pure 2-CNF and certified triples. They avoid the full assignment and never invoke general search. An uncertified input raises `ValueError` in Python and causes a nonzero CLI exit. Use `solve` or omit the flag to enable fallback.
- Supply a nonnegative variable count and a list or tuple of clauses. Each clause is a list or tuple of signed nonzero integers in range. Omit DIMACS terminators in Python. Pure 2-SAT also accepts empty clauses, units, repeated literals and tautologies.
- If any clause contains three literals, every clause must contain at most three distinct variables with no variable repeated. The checker validates the entire input. Only fallback imposes the variable limits above and the 100,000-clause cap. For fallback use Linux or WSL, CPython 3.12 with development headers and a C++17-capable `g++`.
- `NativeSCC(rewrite=True)` enables Native's original optional rewrite on fallback. All certificate checks precede rewriting.

## Read the JSON evidence

Use `--json` without `--decision-only` for the complete evidence. Pure 2-CNF results still use the original format. Certified results on inputs containing triples add a `coverage` record.

| Field | Meaning |
| --- | --- |
| `coverage.method` | `direct` or `implication` |
| `coverage.direct`, `coverage.uncovered` | Counts of triples with and without a covering binary |
| `coverage.checks` | Additional implication queries, zero when the candidate already contradicts itself |
| `coverage.clauses` | The deduplicated candidate in original variable labels |
| `coverage.sources` | One source row for a copied clause, two for a derived binary, in candidate order |
| `two_sat` | Graph counts and any contradiction certificate for the formula actually passed to SCC |

For a certified input, certificate indices start at 1 in `coverage.clauses`. Binary row $i$ uses original input rows listed in `coverage.sources[i-1]`. For pure 2-SAT, certificate indices refer directly to original input rows. An empty input clause is sufficient evidence. Otherwise follow `to_negative` and `to_positive` to check the two paths.

Unified-SCC reports original search counters under `work`. Native-SCC reports them at the top level. On fallback, Native's engine timings exclude the preceding certification attempt. Zero search calls still entail graph work.

## Performance

Avoiding search saves time on the two constructed contradictions in [Paper 06, Section 25](../../research-papers/06/LockLab-Repair-Verification.pdf#page=25). On the matching satisfiable 69-variable case and the four-variable implication and fallback cases, the originals finished sooner. [Compare all ten groups](../../research-papers/06/CHECKS.md#6-compare-elapsed-time) · [Trial data](tests/coverage/runtime.csv) · [Timing script](tests/compare_runtime.py)

## Verify the release

```sh
python3 -BS solvers/scc/tests/verify_coverage.py --certified-only
python3 -BS solvers/scc/tests/verify_coverage.py
python3 -BS solvers/scc/tests/verify.py
```

The first command runs without a compiler. The second also runs the 608 fallback controls per solver. The last exercises the 2-SAT suite and mixed regression checks. Add `--quick` to that command to skip the exhaustive 2-SAT loop. Keep Python assertions enabled.

[Coverage transcript](tests/coverage/checks.txt) · [Census](tests/coverage/census.csv) · [2-SAT and fallback checks](tests/records/checks.txt) · [408 comparisons](tests/before-after.csv) · [Checksums](SHA256SUMS)
