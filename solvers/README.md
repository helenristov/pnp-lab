# LockLab solver guide

[Run Unified-SCC and Native-SCC](scc/) · [Paper 06](../research-papers/06/) · [Full run guide](../RUNNING.md)

| Solver | 2-SAT | 3-SAT | 3-SAT variable limit |
|---|---|---|---:|
| **[Unified-SCC](../solvers/scc/unified_scc.py)** | Yes · SCC | Yes · Unified | 128 |
| **[Native-SCC](../solvers/scc/native_scc.py)** | Yes · SCC | Yes · Native | 256 |
| [Unified](../benchmarks/unified/) | Yes · general search | Yes | 128 |
| [Unified-256](../benchmarks/unified-256/) | Yes · general search | Yes | 256 |
| [Unified-256-Adaptive](../benchmarks/unified-256-adaptive/) | Yes · general search | Yes | 256 |
| [Native](../solvers/fast.py) | Yes · general search | Yes | 256 |
| [Native+](../solvers/candidate.py) | Yes · general search | Yes | 256 |

For **2-SAT**, every clause has at most two literals. The SCC variants use strongly connected components to decide both SAT and UNSAT in polynomial time. The originals accept normalized 2-SAT inputs through their general engines.

For **3-SAT** inputs containing a three-literal clause, the SCC variants call their original solvers. The variable limits above and the 100,000-clause cap apply to that path and to all original builds. The SCC path bypasses these caps for 2-SAT. No general 3-SAT polynomial-time guarantee is claimed.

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
