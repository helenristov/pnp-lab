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
- For 512 seeded inputs with triples, each configuration agreed with the original decisions and independent truth tables. The 49 direct and 280 implication outcomes have SCC evidence. All 183 fallbacks preserved every non-timing field. Separate calls to the original engines reproduce the [archived fingerprints](../../solvers/scc/tests/records/wider-base.txt).

Use `--quick` to omit the exhaustive subset loop. Both modes need the build tools. [Full expected output](../../solvers/scc/tests/records/checks.txt)

## 4. Verify the integrated certificates on original triples

```sh
python3 -BS solvers/scc/tests/verify_coverage.py --certified-only
python3 -BS solvers/scc/tests/verify_coverage.py
```

The first command runs on Python alone and checks that the decision-only API rejects the fallback controls. The second repeats those checks and exercises the general engines. Both methods use the same [backend selection](../../solvers/scc/_backend.py). The [verification program](../../solvers/scc/tests/verify_coverage.py) reconstructs candidate clauses independently and checks every source index, SAT assignment, implication path and empty-clause reference.

| Test pool per default solver | Cases | Expected outcome |
| --- | ---: | --- |
| Direct coverage | 4,303 | 2,500 SAT and 1,803 UNSAT, zero search calls |
| Logical implication | 6,624 | All SAT, 6,720 implication queries, zero search calls |
| Fallback controls | 608 | All rejected by decision-only, full decisions agree with independent truth tables |
| Additional mixed inputs | 6 | Copied short clauses, units, a contradiction and an empty clause |

The census enumerates clause sets on three labels and sets of up to six triples on four labels. It uses truth tables to distinguish exact coverage from the existence of a different representation. The CSV includes the empty conjunction. Omit the row with zero triples for each label count to reproduce the nonempty totals in Section 23. From the last two columns, the controls take at most 64 cases per nonempty cell on four variables in combination order. The full runner compares the tables and tests both default solvers on the selected original formulas.

[Coverage transcript](../../solvers/scc/tests/coverage/checks.txt) · [Census](../../solvers/scc/tests/coverage/census.csv) · [Example comparisons](../../solvers/scc/tests/coverage/example-comparison.csv)

## 5. Check the 69-variable example

```sh
python3 -BS solvers/scc/unified_scc.py solvers/scc/examples/chain16-strict.cnf --json
python3 -BS solvers/scc/native_scc.py solvers/scc/examples/chain16-strict.cnf --json
```

Both runs report direct coverage of all 408 triples by 200 candidate rows. In the certificate the path from 1 to −1 cites binary rows 100 and 97, and the return path cites 104 and 101. Use the corresponding `coverage.sources` entries to find input pairs (5, 7), (6, 8), (1, 3) and (2, 4). These are clause numbers starting at one, excluding the header and comments.

To repeat the historical comparison, run the same commands using the scripts from a separate [checkout of 76b555e](https://github.com/helenristov/pnp-lab/tree/76b555e0324bdb485bb42875f58109fabfca521b) with the input file from this release. The older solvers require the C++ toolchain on triples. Each visits 131,071 main nodes. The [implication example](../../solvers/scc/examples/implication.cnf) and [fallback example](../../solvers/scc/examples/uncertified.cnf) exercise the two other outcomes.

## 6. Compare elapsed time

Section 25 retains the historical measurements with the Python checker. The driver explicitly selects Python so it works the same way after a local C++ build. Section 7 below covers the new three-way comparisons.

Run the [comparison](../../solvers/scc/tests/compare_runtime.py) with the same compiler setup as the full checks. Save fresh measurements separately.

```sh
python3 -BS solvers/scc/tests/compare_runtime.py > local-runtime.csv
```

The [published measurements](../../solvers/scc/tests/coverage/runtime.csv) contain 160 paired observations. For each group and engine, take the median of the eight `original_ns` totals and separately the median of the eight `scc_ns` totals. Divide each by one million to get the milliseconds in Section 25. The reported speed ratio divides the first median by the second. Use unrounded figures to compute ratios.

| Input group | Cases | Unified | Unified-SCC | Native | Native-SCC |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2-SAT contradiction | 1 | 424.79 | 1.39 | 368.14 | 0.87 |
| 69-variable 3-SAT · UNSAT | 1 | 717.52 | 4.71 | 666.66 | 5.64 |
| 69-variable 3-SAT · SAT | 1 | 1.11 | 5.03 | 0.43 | 4.12 |
| Small direct cases | 4,095 | 97.91 | 486.43 | 81.54 | 519.55 |
| Equality paths | 72 | 24.49 | 112.28 | 12.16 | 118.90 |
| Other equality groups | 134 | 691.03 | 215.07 | 651.04 | 221.97 |
| Four-variable implication cases | 6,624 | 161.72 | 831.48 | 167.21 | 864.06 |
| Fallback controls | 608 | 11.81 | 75.78 | 12.99 | 80.00 |
| Seeded mixed cases | 512 | 13.37 | 81.85 | 12.39 | 82.15 |
| Repair study | 164 | 10.92 | 67.79 | 8.49 | 68.86 |

Every trial sums the monotonic wall-clock intervals around the public `solve` calls on the same parsed inputs. Both original engines and lazy fallback loaders are warmed first. Each version runs first in four trials. The clock includes returning the result, certification and any fallback. It excludes file I/O, parsing, compilation and external checks. Every trial checks decisions, returned assignments, main call counts and route totals. The baseline is the original Unified or Native default. The first row uses the existing pure 2-SAT path.

The two 69-variable rows are the last pair of the 136 equality-group cases. The other 134 have their own row. These and the small direct cases and equality paths account for all 4,303 direct inputs. The comparison also includes every implication and fallback fixture, the 512 seeded inputs and the original 164 repair cases. Inputs can overlap between studies. The cases were chosen to test mechanisms. Relative times depend on input mix, environment and system load. The measurements used Linux, CPython 3.12.16 and GCC 14.2.0 on a virtualized Intel Xeon Platinum 8573C host.

## 7. Compare the Python and C++ backends

Build the optional checker once using the same CPython interpreter as the tests. The reference run works without building this extension. Full fallback controls require the original C++ engines.

```sh
python3 -BS solvers/scc/tests/verify_coverage.py --backend python --certified-only
python3 -BS solvers/scc/build_backend.py
python3 -BS solvers/scc/tests/verify_selection.py
python3 -BS solvers/scc/tests/verify_backend.py
python3 -BS solvers/scc/tests/verify_coverage.py --backend cpp
python3 -BS solvers/scc/tests/verify.py --backend cpp
```

The [selection check](../../solvers/scc/tests/verify_selection.py) tests the installed extension and a source-only copy. The [differential test](../../solvers/scc/tests/verify_backend.py) compares both modes of each backend with the reference and separately calls the extension to distinguish successful dispatch, rejection and delegation. It compares all 30,521 results per backend, then six more boundary inputs in both modes. The counts include validation errors and uncertified inputs. The separate coverage and regression checks verify returned models, source rows, proof paths, fallback behavior and 2-SAT decisions.

[Selection log](../../solvers/scc/tests/backends/selection.txt) · [Differential checks](../../solvers/scc/tests/backends/verification.txt) · [Coverage](../../solvers/scc/tests/backends/coverage-cpp.txt) · [Regression checks](../../solvers/scc/tests/backends/regression-cpp.txt)

Run the [six-order comparison](../../solvers/scc/tests/compare_backends.py) and [paired follow-up](../../solvers/scc/tests/paired_backends.py) sequentially from the root. Leave assertions enabled. The [summary script](../../solvers/scc/tests/summarize_backends.py) checks the trial structure before calculating the table.

```sh
python3 -BS solvers/scc/tests/compare_backends.py > local-trials.csv
python3 -BS solvers/scc/tests/paired_backends.py > local-paired.csv
python3 -BS solvers/scc/tests/summarize_backends.py local-trials.csv local-paired.csv > local-summary.csv
```

- [Three-way trials](../../solvers/scc/tests/backends/trials.csv) contain 120 rows. Each engine ran each group in all six orders of original, Python SCC and compiled SCC. Times cover warmed `solve` calls on parsed inputs. They include certificate construction and any fallback. They exclude startup, compilation, file I/O and independent verification.
- [Paired trials](../../solvers/scc/tests/backends/paired.csv) contain 120 rows for three short groups. Each pair uses one warmed engine instance, with order alternating by input and pass. Divide the difference of the two totals by the number of cases. Section 28 reports the median of these per-pass differences across 20 passes.
- [Summary](../../solvers/scc/tests/backends/summary.csv) uses `original` for the original solver, `scc` for the Python checker and `fast` for the C++ option. The first three times are median milliseconds per group. The speed ratios divide original or Python time by compiled time. A positive `paired_delta_us` means the SCC solver took longer per call. The final column divides compiled time by original time in each follow-up pass before taking the median.

To verify the published calculations without repeating the timing runs, set `D=solvers/scc/tests/backends` and run the following commands.

```sh
D=solvers/scc/tests/backends
python3 -BS solvers/scc/tests/summarize_backends.py "$D/trials.csv" "$D/paired.csv" > local-summary.csv
cmp "$D/summary.csv" local-summary.csv
```

## Integrity

```sh
(cd research-papers/06 && sha256sum -c SHA256SUMS)
(cd solvers/scc && sha256sum -c SHA256SUMS)
```

The paper manifest excludes itself and its enclosing ZIP. The solver manifest covers the new entry points, graph routine, fixtures and tests. In the extracted ZIP, the top-level manifest also covers the original source files.
