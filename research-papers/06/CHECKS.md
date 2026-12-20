# Verification guide for Paper 06

[Working paper](LockLab-Repair-Verification.pdf) · [Solver commands](../../solvers/scc/) · [Before-and-after counts](../../solvers/scc/tests/before-after.csv)

Run the commands below from the repository root or the top of the extracted [source package](https://raw.githubusercontent.com/helenristov/pnp-lab/main/research-papers/06/LockLab-Repair-Verification-Source.zip). Leave Python assertions enabled. The published runs used CPython 3.12 on Linux. For the compiled checks, install Python development headers and a C++17-capable `g++`. Preserve LF line endings to compare the evidence byte for byte.

## 1. Replay the recorded repairs

```sh
python3 -B research-papers/06/verify.py
```

This command needs Python 3.10 or later and no compiler. It checks the [paper manifest](SHA256SUMS), reads the uninstrumented and instrumented records, reruns [two](checks/audit.py) [checkers](checks/second.py) and reproduces five CSV files. The checkers use different implementations and share the recorded traces. The [negative controls](checks/controls.py) deliberately introduce nine semantic errors and a counter error. Expect diagnostics about these corruptions and a final pass.

| Runs | Accepted repairs | With discarded models | Images checked |
| --- | ---: | ---: | ---: |
| Unified and Native, 328 runs | 77 | 67 | 921 |
| All four configurations, 656 runs | 152 | 132 | 1,790 |

[Cases](checks/cases.json) · [Summary by build](results/summary.csv) · [Attempts](results/attempts.csv) · [Images](results/images.csv) · [Guards](results/guards.csv) · [Runs](results/runs.csv)

To regenerate the records from the original sources, use a trusted copy of the code and the build tools listed above.

```sh
python3 -B research-papers/06/verify.py --repo .
```

The [recorder](checks/record.py) verifies the [16 source files](checks/sources.sha256) from [revision d0a5997](https://github.com/helenristov/pnp-lab/tree/d0a599789878b8085b9a8573b3c15b550d3a9d47). It builds temporary copies and compares the status, returned key and non-timing counters with and without instrumentation.

## 2. Reproduce the original search counts

```sh
python3 -B research-papers/06/baseline/verify.py . Unified
python3 -B research-papers/06/baseline/verify.py . Native
python3 -B research-papers/06/baseline/verify.py . Rewrite
```

The [runner](baseline/verify.py) tests 136 cases per configuration across both layouts. The historical label `Rewrite` identifies Native with its optional rewrite enabled. Of the 408 runs, 326 test exact tree predictions and 82 are controls. The [Unified](baseline/Unified.csv), [Native](baseline/Native.csv) and [rewrite](baseline/Rewrite.csv) records are the inputs to the paired comparisons. The SCC test directory carries identical copies so that it can run independently of the paper folder.

## 3. Check Unified-SCC and Native-SCC

```sh
python3 -BS solvers/scc/tests/verify.py
```

The [suite](../../solvers/scc/tests/verify.py) exercises both solvers and the Native rewrite control. It verifies SAT assignments against the original clauses and checks both paths in every nonempty UNSAT certificate. It also checks both import orders, both command-line programs, invalid inputs, long chains, sparse declarations and inputs beyond the original size caps.

- The 408 paired runs used zero main search calls. Graph processing still takes time. These counts do not measure elapsed speed.
- Each configuration passed 532 additional cases and 262,144 subsets of the three-variable clause set. The exhaustive set contains 26,365 SAT and 235,779 UNSAT formulas.
- For 512 seeded inputs containing a three-literal clause per configuration, the runner compares all non-timing fields against the [original fingerprints](../../solvers/scc/tests/records/wider-base.txt). These are regression checks of the original dispatch behavior.

Use `--quick` to omit the exhaustive subset loop. Both modes need the build tools. [Full expected output](../../solvers/scc/tests/records/checks.txt)

## Integrity

```sh
(cd research-papers/06 && sha256sum -c SHA256SUMS)
(cd solvers/scc && sha256sum -c SHA256SUMS)
```

The paper manifest excludes itself and its enclosing ZIP. The solver manifest covers the new entry points, graph routine, fixtures and tests. In the extracted ZIP, the top-level manifest also covers the original source files.
