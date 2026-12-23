# LockLab solver guide

[Run Unified-SCC and Native-SCC](scc/) · [Paper 06](../research-papers/06/) · [Full run guide](../RUNNING.md)

| Solver | 2-SAT | 3-SAT | Engine limit (variables) |
|---|---|---|---:|
| **[Unified-SCC](../solvers/scc/unified_scc.py)** | Yes · SCC | SCC or Unified | 128 |
| **[Native-SCC](../solvers/scc/native_scc.py)** | Yes · SCC | SCC or Native | 256 |
| [Unified](../benchmarks/unified/) | Yes · general search | Yes | 128 |
| [Unified-256](../benchmarks/unified-256/) | Yes · general search | Yes | 256 |
| [Unified-256-Adaptive](../benchmarks/unified-256-adaptive/) | Yes · general search | Yes | 256 |
| [Native](../solvers/fast.py) | Yes · general search | Yes | 256 |
| [Native+](../solvers/candidate.py) | Yes · general search | Yes | 256 |

**2-SAT.** The SCC solvers decide every formula with at most two literals per clause using strongly connected components. The original solvers use general search.

**3-SAT.** Unified-SCC and Native-SCC try **direct coverage** first. If a triple lacks a covering pair, they test **logical implication**. A successful check certifies that the binary formula has exactly the same solutions. Otherwise they pass the original input to Unified or Native.

The variable limits in the table and the 100,000-clause cap apply to the original engines, including fallback. Pure 2-SAT and certified inputs bypass these caps. The polynomial guarantee covers those two cases. Arbitrary 3-SAT remains open.

**Input ownership.** The SCC callers and Native Fast now capture their own clause rows before processing. See the [snapshot scope, regression tests and performance comparisons](scc/tests/snapshots/README.md). The [previous versions](https://github.com/helenristov/pnp-lab/tree/archive/pre-snapshot-20261223) remain available. Existing benchmark tables describe earlier releases.

Build the [optional C++ backend](scc/#optional-c-backend) once with `python3 -BS solvers/scc/build_backend.py`. Both SCC solvers use the local build automatically. Select `--backend python` to force the original checker or `--backend cpp` to require the build. [Measured performance](scc/tests/backends/summary.csv)

The commands and sources below reproduce the Native and Native+ benchmarks. The SCC solvers have [separate commands and examples](scc/).

## LockLab Native and LockLab Native+

These are the two flagship configurations of Unified-256-Adaptive. The engine and loaders match the [Note 35 package](../research-notes/LockLab-Fresh-Benchmark.zip). The command-line wrapper and two examples make it possible to run them without installing a comparison solver.

| Configuration | Entry point | Behavior |
|---|---|---|
| Native | [Fast(Adapter())](fast.py) | C++ clause packing, Adaptive search, one check of each returned model |
| Native+ | [candidate()](candidate.py) | Same packing with up to 16 probes below the root in the sparse mode, compared with 1 for Native |

The sparse rule applies in the combined policy with no extracted parity equations and at most 2.5 clauses per active variable. Native+ prepares its variant in a temporary tree. Neither configuration enables the Note 32 rewrite selector. The benchmark log labels are **Fast** for Native and **Wide** for Native+.

### Run from the repository root

Use Linux or WSL, CPython 3.12 with development headers, and g++ with C++17 support. Leave Python assertions enabled. Both builds compile at startup. Compilation time is excluded from published measurements.

```sh
python -B solvers/solve.py --solver native solvers/examples/sat.cnf
python -B solvers/solve.py --solver native-plus solvers/examples/unsat.cnf
```

The first prints SATISFIABLE and a signed model. The second prints UNSATISFIABLE. Supply normalized ASCII DIMACS with one `p cnf` header, 1–256 variables, at most 100,000 clauses and zero-terminated clauses of width 0–3. Each variable may occur at most once per clause. The CLI has no timeout and emits no general UNSAT certificate. Use the [benchmark harness](../research-notes/README.md#reproduction) for timed comparisons.

### Source

- [Clause conversion](pack.cpp) and [solver engine](engine/solver/locklab.cpp)
- [Policy assembly](engine/variants.py) and [pair-testing source](engine/legacy/pairpass.py). The matched policy reads the embedded C++ fragment from the legacy study without importing that historical script.
- [Command-line wrapper](solve.py) and [benchmark protocol](../research-notes/LockLab-Note-35.pdf)
