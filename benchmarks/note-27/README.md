# Note 27 · Does the equality rewrite pay on fresh inputs?

**Keep the rewrite optional.** Both versions of Unified-256-Adaptive solved all 80 cases. The rewrite saved 0.13 ms per cycle on average and added 0.96 ms per coloring problem. It missed the preselected requirement of at least one extra completion and at most 10% additional mean time in each family.

| Generated family | Correct without / with rewrite | Mean ms without → with | Median ms without → with | Mean change |
|---|---:|---:|---:|---:|
| Sparse inconsistent cycles | 40 / 40 | 1.066 → 0.936 | 1.021 → 0.921 | −12.2% |
| Wheel coloring | 40 / 40 | 1.790 → 2.755 | 1.648 → 2.608 | +53.9% |

Each row contains 40 inputs per solver. This is an **internal pilot** using new synthetic inputs with mathematically determined answers. Outside replication is open. These easy families cannot measure how often the technique rescues difficult cases.

## Why the answers are known

- **Cycles.** Each binary pair enforces equality except one that requires opposite values. Following the ring forces a dial to disagree with itself. Adding random triples cannot restore satisfiability. All 40 formulas are UNSAT. The rewrite detects the contradictory cycle directly, so its zero merge count indicates an early contradiction.
- **Wheels.** The hub consumes one of three colors. Adjacent rim vertices must alternate the other two colors, which works exactly for an even rim. The 30–69 rim sizes give 20 SAT and 20 UNSAT cases. The adapter checks returned keys against the input. The wheel formulas have no matching equality pairs to collapse.

## Method and limitations

The [protocol](protocol.md) fixes seed 270031, input sizes, threshold and order. The [driver](run.py) uses the [Note 30 adapter](../unified-256-rewrite/) with the rewrite off and on. Each configuration gets one call per formula in a fresh fork with a one-second CPU watchdog. Order alternates. Times include preprocessing, solving and key checks, excluding compilation and process creation. A timeout would count as two seconds. None occurred.

A discarded CPU-timer pilot produced zero readings for some calls. The [reported run](results.csv) measures elapsed time with a monotonic clock. The pilot exposed the inputs. Treat these small differences as descriptive. Repeat on different machines and harder unseen families before drawing general conclusions. This comparison does not measure Adaptive pair selection in isolation or rank third-party solvers.

## Replay

From this directory on Linux with Python 3.12 and g++ supporting C++17, run

```sh
sha256sum -c protocol.sha256
python -B check.py
python -B run.py > fresh.csv
python -B check.py fresh.csv
```

The checker regenerates all formulas and checks their hashes, order, sizes and verdicts before summarizing. The recorded run used Python 3.12.16, g++ 14.2.0 and an AMD EPYC 9V74. Timings vary.

## Same-machine replay

The [verification run](repeat.csv) reproduced all 160 verdicts. Mean elapsed time fell 20.5% on cycles and rose 51.7% on wheels. The table above uses only the first corrected run. Run `python -B check.py repeat.csv` to inspect the second run separately.
