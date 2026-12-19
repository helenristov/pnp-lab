# LockLab Native and LockLab Native+

These are the two flagship configurations of Unified-256-Adaptive. The engine and loaders match the [Note 35 package](../research-notes/LockLab-Fresh-Benchmark.zip). The command-line wrapper and two examples make it possible to run them without installing a comparison solver.

| Configuration | Entry point | Behavior |
|---|---|---|
| Native | [Fast(Adapter())](fast.py) | C++ clause packing, Adaptive search, one check of each returned model |
| Native+ | [candidate()](candidate.py) | Same packing with up to 16 probes below the root in the sparse mode, compared with 1 for Native |

The sparse rule applies in the combined policy with no extracted parity equations and at most 2.5 clauses per active variable. Native+ prepares its variant in a temporary tree. Neither configuration enables the Note 32 rewrite selector. The benchmark log labels are **Fast** for Native and **Wide** for Native+.

## Run from the repository root

Use Linux or WSL, CPython 3.12 with development headers, and g++ with C++17 support. Leave Python assertions enabled. Both builds compile at startup. Compilation time is excluded from published measurements.

```sh
python -B solvers/solve.py --solver native solvers/examples/sat.cnf
python -B solvers/solve.py --solver native-plus solvers/examples/unsat.cnf
```

The first prints SATISFIABLE and a signed model. The second prints UNSATISFIABLE. Supply normalized ASCII DIMACS with one `p cnf` header, 1–256 variables, at most 100,000 clauses and zero-terminated clauses of width 0–3. Each variable may occur at most once per clause. The CLI has no timeout and emits no general UNSAT certificate. Use the [benchmark harness](../research-notes/README.md#reproduction) for timed comparisons.

## Source

- [Clause conversion](pack.cpp) and [solver engine](engine/solver/locklab.cpp)
- [Policy assembly](engine/variants.py) and [pair-testing source](engine/legacy/pairpass.py). The matched policy reads the embedded C++ fragment from the legacy study without importing that historical script.
- [Command-line wrapper](solve.py) and [benchmark protocol](../research-notes/LockLab-Note-35.pdf)
