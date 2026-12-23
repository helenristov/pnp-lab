# Native-SCC and Unified-SCC — LockLab flagship solvers

[Flagship overview](../../README.md#solver-guide) · [Paper 06: mathematical guarantees](../../research-papers/06/) · [Paper 07: formal verification](../../research-papers/07/) · [Paper 08: model repair](../../research-papers/08/) · [Paper 09: production verification](../../research-papers/09/)

| Solver | Role | General-search fallback |
| --- | --- | --- |
| **[Native-SCC](native_scc.py)** | **Primary flagship** — Native C++ engine with optional equality rewriting | Up to 256 variables |
| **[Unified-SCC](unified_scc.py)** | **Companion flagship** — Unified algebraic and repair engine | Up to 128 variables |

Both flagships use the same [strongly connected components routine](two_sat.py) for pure 2-SAT. When the input contains a triple, they first [check whether a binary formula preserves all its solutions](_binary_coverage.py). They only load the original C++ solver if that check fails.

| Input | [Native-SCC](native_scc.py) | [Unified-SCC](unified_scc.py) |
| --- | --- | --- |
| Clauses of width at most two | SCC | SCC |
| Three-literal clauses certified by direct coverage or implication | SCC | SCC |
| Uncertified, normalized 3-CNF | [Native](../fast.py), up to 256 variables | [Unified](../../benchmarks/unified/), up to 128 variables |

### Mathematical guarantees and verification

- **Polynomial-time decisions (SAT and UNSAT)** for valid pure 2-SAT and the 3-SAT families successfully certified by the implemented exact binary reduction. Both certificate methods have a Python implementation and an optional C++ backend. [Proofs and scope (Paper 06)](../../research-papers/06/).
- **Model repair:** a proved exponential-to-constant main-node reduction on a constructed UNSAT family with no pure literals; both engines went from 131,075 to three to one main nodes on the 126-variable example. [Paper 08](../../research-papers/08/).
- **Machine-checked UNSAT soundness:** a finite admitted rejection in the verified fallback model excludes every solution of the original formula. [Paper 07](../../research-papers/07/) and its [verification follow-up](../../research-papers/07/follow-up/).
- **Partial production verification:** Paper 09 consolidates conditional implementation invariants and refinement results in [29 studies and verification packages](../../research-papers/09/LockLab-09-Source-Index.md). The published snapshot update passed finite regression panels including 786,432 binary decisions across three configurations and 672 deliberately mutated public solve calls. [Regression and performance evidence](tests/snapshots/README.md).

The variable and clause caps govern the general-search fallback; pure 2-SAT and successfully certified inputs bypass the fallback caps. Universal correspondence between actual production executions and the formal model remains open, as does a polynomial-time bound for arbitrary 3-SAT. The papers are working papers pending independent review.

The [earlier solver family](../../README.md#earlier-solvers--research-and-development-history) remains available for research, reproducibility and benchmarks, including Unified, Unified-256, Unified-256-Adaptive, Native and Native+. [Preserved pre-snapshot versions](https://github.com/helenristov/pnp-lab/tree/archive/pre-snapshot-20261223) · [Construction and mathematical foundations (Paper 03)](../../research-papers/03/).

## Private formula capture (December 2026)

The current callers incorporate LockLab Paper 09 Studies 04–06. Unified-SCC captures a tuple of tuple clauses before certification. Native-SCC privately owns an outer list or tuple of tuple clauses before certification and passes that capture to fallback or optional rewriting. Native's Fast caller also captures before validation/packing and uses the captured row count and clauses for dispatch and SAT-key checking. The class and instance decision helpers capture their inputs as well.

Supply built-in lists or tuples of built-in list or tuple clauses, with ordinary integer literals. Custom container subclasses and iterables are rejected. The copy is **not atomic**; keep the source stable during copying if the result must describe the entry state. Subsequent changes to the original containers do not change the captured rows. General engine caps still apply only when certification declines. The original C++ checker and search engines are unchanged.

Capture adds linear time and storage in the rows and literals. Native direct fallback takes a second private copy inside Fast; this is the implementation checked in the archived studies. The earlier Paper 06 timing tables and source hashes describe the historical implementation. See the [snapshot regression and timing comparison](tests/snapshots/README.md) and [full preserved pre-change repository](https://github.com/helenristov/pnp-lab/tree/archive/pre-snapshot-20261223).

## Optional C++ backend

From the repository root, build the [CPython extension](certfast.cpp) once for the interpreter you will use. The tested environment is Linux with CPython 3.12, development headers and a C++17 compiler. The [build script](build_backend.py) uses `g++` by default. Set `CXX` to a different compiler executable if needed. It checks the new binary before installing it alongside these scripts. Rebuild after changing the C++ source or interpreter, then start a fresh process.

```sh
python3 -BS solvers/scc/build_backend.py
python3 -BS solvers/scc/unified_scc.py solvers/scc/examples/chain16-strict.cnf --backend cpp --json
python3 -BS solvers/scc/native_scc.py solvers/scc/examples/implication.cnf --backend cpp --decision-only
```

| CLI option | Python constructor | Behavior |
| --- | --- | --- |
| `--backend auto` (default) | `UnifiedSCC()` or `NativeSCC()` | Use a compatible local build when available. Otherwise keep the Python checker. |
| `--backend python` | `UnifiedSCC(backend="python")` | Force the reference checker, even with the extension installed. |
| `--backend cpp` | `NativeSCC(backend="cpp")` | Require a loadable extension. A missing build produces an explicit error. |

Both solvers accept all three choices. The [selector](_backend.py) is local to each solver instance. No compilation occurs on import. `solver.backend` reports the selected checker, either `python` or `cpp`. A selected C++ checker can still delegate a particular input to Python.

The compiled checker accepts normalized formulas containing triples with at most **256 variables and 100,000 clauses** in built-in lists or tuples of ordinary integers. It groups triples by their three variable labels and uses one sortable record per triple. The source indices, returned assignment and contradiction paths use the same conventions as the Python version. The extension retains the interpreter lock.

Pure 2-SAT, larger inputs and unsupported input types go through Python for validation and certification. Only a failed certificate allows a full solve to call the original general engine. Its existing size limits apply. Explicit `cpp` mode requires the extension but still uses Python for inputs outside its scope. Both `solve` and `decide_certified` on an instance honor its selection. The earlier class-level call to `decide_certified` continues to use automatic selection.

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
    print(solver.backend)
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

[Paper 06, Section 27](../../research-papers/06/LockLab-Repair-Verification.pdf#page=27) compares the original engines and both backends on the same ten groups. The small direct and implication groups show the benefit of compiled certification. The paired measurements in Section 28 quantify the cost when the original engine must still run. [All timings](tests/backends/summary.csv) · [Reproduction guide](../../research-papers/06/CHECKS.md#7-compare-the-python-and-c-backends)

## Verify the release

```sh
python3 -BS solvers/scc/tests/verify_coverage.py --certified-only
python3 -BS solvers/scc/tests/verify_coverage.py
python3 -BS solvers/scc/tests/verify.py
```

The first command can run without a compiler. The second also runs the 608 fallback controls per solver. The last exercises the 2-SAT suite and mixed regression checks. Add `--quick` to that command to skip the exhaustive 2-SAT loop. Keep Python assertions enabled.

After building the extension, compare both backends, exercise CLI selection, and force the full coverage run through C++.

```sh
python3 -BS solvers/scc/tests/verify_selection.py
python3 -BS solvers/scc/tests/verify_backend.py
python3 -BS solvers/scc/tests/verify_coverage.py --backend cpp
python3 -BS solvers/scc/tests/verify.py --backend cpp
```

The last two commands also accept `--backend python`. [Backend comparison](tests/backends/verification.txt) · [CLI checks](tests/backends/selection.txt) · [C++ coverage](tests/backends/coverage-cpp.txt) · [C++ regression tests](tests/backends/regression-cpp.txt)

[Coverage transcript](tests/coverage/checks.txt) · [Census](tests/coverage/census.csv) · [2-SAT and fallback checks](tests/records/checks.txt) · [408 comparisons](tests/before-after.csv) · [Checksums](SHA256SUMS)
