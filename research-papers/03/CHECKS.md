# Paper 03 verification

This test compares four existing LockLab configurations with truth tables on twelve small, fixed examples. It checks answers and the recorded structural counters. It makes no timing comparison. The script includes the examples. The solver sources are obtained separately from a trusted checkout.

## Requirements

The full test ran on Linux x86-64, CPython 3.12.16 with matching development headers and GNU C++ 14.2.0. The repository wrappers expect a C++17 compiler, `g++` and `c++` on the path, and a temporary directory that permits loading shared libraries. No external Python packages or comparison solvers are needed.

Use the [pinned pnp-lab revision](https://github.com/helenristov/pnp-lab/tree/ed2a99bb36a6c4acde42eabecb58add5ecf6db9e). Run the following from the directory containing `verify.py` and `sources.sha256`. Replace the example path with the checkout root containing `benchmarks` and `solvers`.

```sh
python3 -B verify.py --repo /path/to/pnp-lab
```

The harness verifies the SHA-256 digests of the 16 required files after converting CRLF line endings to LF. Only those files are copied to a temporary tree. The original wrappers compile their own configurations there or in their own temporary directories. Native+ uses the repository's existing variant builder. Nothing is written to the checkout. Keep Python assertions enabled.

A full run should match `expected.txt`. To check only the example truth tables without a checkout or compiler, run

```sh
python3 -B verify.py --truth-only
```

## Tested configurations

| Name | Repository entry point |
| --- | --- |
| Unified (original) | `benchmarks/unified/locklab.py` with `Solver()` in its default unified mode |
| Unified-256 Improved | `benchmarks/unified-256/locklab.py` with `Solver("improved")` in unified mode |
| Native | `solvers/fast.py` with `Fast(Adapter())` |
| Native+ | `solvers/candidate.py` with `candidate()` |

The original Unified wrapper has no improved-policy switch. Each configuration receives the same lists of normalized signed integer tuples. The test exercises the Python interfaces. It does not test the file parser or the full variable limits.

## Reading the output

The first table enumerates 154 assignments across six satisfiable and six unsatisfiable formulas. The empty formula has four assignments on two declared variables. A formula containing an empty clause has none. The other tests cover units, an implication chain, opposite-value constraints around a square and a triangle, signs on one triple, and a pair of linked parity examples.

Each returned SAT model must belong to the corresponding truth table. The harness also evaluates each original clause directly against the returned signed assignment. It accepts an UNSAT result only if the table is empty and the implementation returns no model. Across the four configurations these checks cover 48 decisions, 24 returned assignments and 24 UNSAT results.

The final two examples each contain 16 three-literal clauses. Two groups of four clauses express the equations

- `x1 XOR x2 XOR x3 = 0`
- `x1 XOR x2 XOR x4 = 1`

The equations imply that `x3` and `x4` differ. Four clauses enforce `x3 = x5`. The last four require either `x4 != x5` in the opposite-link case or `x4 = x5` in the same-link case. This gives four models and zero models respectively. In each padded pair, the last literal occurs with opposite signs.

The six counters reported on those two examples, in order, are the number of extracted parity equations, derived binary clauses, signed links, the initial algebra completion flag, algebra conflicts and main search splits. The programs report `2 4 2 1 0 0` and `2 4 2 1 1 0` respectively. The examples terminate before the search policies diverge. They illustrate shared behavior and do not measure the effect of a wider probe budget.

These selected examples check specific behavior. They provide neither a general correctness proof nor an UNSAT certificate for other inputs. A counter value describes an instrumented event in the corresponding implementation.
