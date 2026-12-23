# Snapshot ownership regression and performance comparison

23 December 2026 · LockLab implementation update · Working research pending independent review.

The three callers incorporate the archived S04–S06 changes without changing the certification or search algorithms. The entire previous checkout is preserved on [archive/pre-snapshot-20261223](https://github.com/helenristov/pnp-lab/tree/archive/pre-snapshot-20261223), at commit `7c5cbdcec292effe2f6a905e33349ed1f6cf6798`.

| Caller | Previous SHA-256 | Snapshot SHA-256 |
|---|---|---|
| `solvers/fast.py` | `9dc87ec43b6cc7abcb5f4ec9c6a7974035c63b437d3cf349042e844448a511e1` | `5494757ab44cdda6606a29c5bfa33a5dcdc8fbfe4d4ecabf5f26138b2d2609aa` |
| `solvers/scc/native_scc.py` | `22a4cf02fdc747bb09dd24545d24d927032d4429dc7bad5cbe1ffb88cbaf7d09` | `26cf1e0213b5eeab302e4f273d2ec26880b212a5d8fea8b4143f19bae68cd173` |
| `solvers/scc/unified_scc.py` | `4d01d842dac1f1387439bdce3b00ebefd02dbddf0afc4aa011194c4171c8e51a` | `c78676111c0f3d069081ac2d5b7e682c61872714306d5ea19df1c0b5a2b3ae46` |

## Scope and regression

The snapshot begins before either checker in the SCC entry points, and before packing in the standalone Fast caller. Exact built-in containers and integer literals are required; a capture is private but copying is not atomic. The original formula must remain stable during capture if a result must refer to the entry state. Native direct fallback snapshots twice, once in Native-SCC and again in Fast. Direct Native+ calls also use the revised Fast caller. No additional polynomial-time guarantee or universal production-code proof follows from this update.

| Check | Observed result |
|---|---|
| Existing full C++ regression | 262,144 binary subsets per configuration, plus 408 replays, 532 independent and 512 wider cases per configuration; existing CLI and boundaries passed. |
| Existing coverage regression | Per configuration, 4,303 direct, 6 mixed, 6,624 implication and 608 declined controls passed. |
| Existing backend parity | 30,521 results matched per backend, plus six boundary cases in both modes; selection and import/CLI checks passed. |
| New public snapshot regression | 672 deliberately mutated solve calls, including 336 actual fallbacks; 504 decision helper calls. |
| New Fast regression | 40 deliberately mutated list/tuple pack and solve calls. |
| Python backend | Existing quick regression passed on the updated callers. |
| Standalone CLI | Native and Native+ passed both example SAT and UNSAT files. |
| Baseline | Existing quick C++ suite passed at the archived revision. |

Counts concern the named finite panels and can overlap. The mutation test changes the source synchronously at an explicit hook after capture. It checks results and SAT keys against independently saved rows, and checks packed words. This is not a concurrency proof.

## Paired warm-call timing

Measured on Linux x86-64, Intel Xeon Platinum 8573C, CPython 3.12.16, GCC/G++ 14.2.0. The C++ checker extension was built once from unchanged source and the resulting binary copied to the baseline checkout. Two persistent workers warm their relevant route and width before timing; both inherited CPU affinity to CPU 0. Workers ran alternately, with the first version reversed on successive trials. Five trials per group; each trial measures whole solve calls including copying, certification, packing, fallback and response. Startup compilation is excluded. The oracle and key validation outside the timed loop check each batch's final result; timed calls also assert the expected status. Each pair agrees on status, route and node count. The earlier unrestricted-affinity pilot was discarded from the reported timings because of systematic process-placement differences. These are machine-specific observations, not pass/fail thresholds.

The [raw observations](trials.csv) and [medians](summary.csv) cover 71 fixture/configuration/backend combinations, 355 paired trials and 114,960 timed calls per version. The reported number is the median of five per-call wall-clock batch means. Lower is faster.

| Selected case | Baseline | Snapshot | Change |
|---|---:|---:|---:|
| Unified-SCC, tiny binary SAT (cpp config.) | 9.74 µs | 10.36 µs | +6.4% |
| Native-SCC, tiny binary SAT (cpp config.) | 10.52 µs | 10.59 µs | +0.7% |
| Unified-SCC, 69-variable direct certificate | 56.91 µs | 127.53 µs | +124.1% |
| Native-SCC, 69-variable direct certificate | 61.20 µs | 130.51 µs | +113.3% |
| Unified-SCC, 100,000 binary rows | 105.09 ms | 118.29 ms | +12.6% |
| Native-SCC, 100,000 binary rows | 100.65 ms | 113.74 ms | +13.0% |
| Unified-SCC, 1,000-row declined case | 735.87 µs | 819.13 µs | +11.3% |
| Native-SCC, 1,000-row declined case | 163.81 µs | 444.30 µs | +171.2% |
| Standalone Fast, tiny fallback SAT | 9.69 µs | 10.29 µs | +6.2% |
| Standalone Fast, 1,000-row case | 120.44 µs | 275.90 µs | +129.1% |

Most groups slowed (69 of 71). The largest relative overhead occurs on inexpensive compiled paths; absolute increases may remain small. Native direct fallback pays for two snapshots; standalone Fast's extra copy also carries overhead. The code is kept as studied for proof traceability. Future changes could eliminate repeated capture through a separately verified private-owned-input API. The established polynomial-time bounds for 2-SAT and certified equivalent families still hold because the added work is linear.

## Replay

From the current checkout:

```sh
python3 -BS solvers/scc/build_backend.py
python3 -BS solvers/scc/tests/verify.py --backend cpp
python3 -BS solvers/scc/tests/verify_coverage.py --backend cpp
python3 -BS solvers/scc/tests/verify_backend.py
python3 -BS solvers/scc/tests/verify_selection.py
python3 -BS solvers/scc/tests/verify_snapshots.py
python3 -BS solvers/scc/tests/verify.py --quick --backend python
```

To compare with the preserved code, create a separate worktree and build its checker.

```sh
git fetch origin archive/pre-snapshot-20261223
git worktree add --detach ../locklab-pre-snapshot 7c5cbdcec292effe2f6a905e33349ed1f6cf6798
(cd ../locklab-pre-snapshot && python3 -BS solvers/scc/build_backend.py)
python3 -BS solvers/scc/tests/compare_snapshots.py --baseline ../locklab-pre-snapshot --trials 5 > snapshot-trials.csv
```

See [regression output](checks.txt) for the run record. The subsequent [Paper 09 release](../../../../research-papers/09/) includes the consolidated manuscript and all 29 study reports and verification packages.
