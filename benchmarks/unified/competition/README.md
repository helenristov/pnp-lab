# LockLab Unified benchmark

[Overview](../../../README.md) · [Note 13](../../../research-notes/LockLab-Note-13.pdf) · [Download scorecard](https://raw.githubusercontent.com/helenristov/pnp-lab/main/benchmarks/unified/competition/results/Lock-Lab-Scorecard.html) · [Raw calls](results/runs.csv.gz) · [Run code](../../compare_unified.py) · [Six-configuration study](../README.md#timed-comparison)

**Unified ranked first of ten by mean PAR-2 on this run.** It solved **2,160 of 2,160 locks** in each of five shuffled rounds. Every round produced 1,095 verified keys and 1,065 correct impossibility decisions. All 10,800 Unified calls finished within the one-second limit.

**Why the ranking changes.** Glucose had the lower median time on **2,090 of 2,160** locks. On the 40 impossible parity locks, Unified averaged **0.201 ms** per call and Glucose averaged **10.900 ms**. Those 40 cases reverse the order of the means. Excluding them puts MiniSat first at 0.266 ms, Glucose second at 0.297 ms and Unified third at 0.476 ms. [Check the effect of the test mix](#sensitivity-to-the-test-mix).

The four earlier lab configurations, Unified and five external solvers each receive the original clauses independently. Unified uses LockLab methods alone. The substitution experiment in the [mathematical supplement](../bound.md) runs separately.

## Ranking

| Rank | Configuration | Solved all rounds | Unknown cases | Timeout cases | Mean PAR-2 |
| ---: | --- | ---: | ---: | ---: | ---: |
| **1** | **LockLab Unified** | **2,160** | **0** | **0** | **0.471 ms** |
| 2 | Glucose 4.2.1 | 2,160 | 0 | 0 | 0.493 ms |
| 3 | MiniSat 2.2 | 2,160 | 0 | 0 | 0.686 ms |
| 4 | LockLab: Parity + Direct | 2,160 | 0 | 0 | 1.114 ms |
| 5 | Kissat 4.0.4 | 2,160 | 0 | 0 | 2.062 ms |
| 6 | CaDiCaL 3.0.0 | 2,160 | 0 | 0 | 2.659 ms |
| 7 | CryptoMiniSat 5.18.1 | 2,160 | 0 | 0 | 6.831 ms |
| 8 | LockLab Parity + Repairs | 2,157 | 3 | 0 | 7.240 ms |
| 9 | LockLab Direct | 2,140 | 0 | 20 | 19.114 ms |
| 10 | LockLab Repairs | 2,077 | 83 | 0 | 80.853 ms |

Lower is better. Each timeout or unknown costs 2,000 ms under a one-second limit. Each failure column counts distinct locks affected at least once. A case counts as solved only if the configuration gave the correct answer in all five rounds. No incorrect answer was recorded.

## Time by input family

| Set | Locks | Unified median | Unified 90th percentile | Parity + Direct median | Fastest external median |
| --- | ---: | ---: | ---: | ---: | ---: |
| All inputs | 2,160 | 0.443 ms | 0.520 ms | 1.047 ms | MiniSat 2.2 · 0.248 ms |
| SATLIB random | 2,000 | 0.445 ms | 0.519 ms | 1.055 ms | MiniSat 2.2 · 0.248 ms |
| Solvable parity | 40 | 0.238 ms | 0.317 ms | 0.338 ms | MiniSat 2.2 · 0.121 ms |
| Impossible parity | 40 | 0.199 ms | 0.247 ms | 0.281 ms | Kissat 4.0.4 · 3.075 ms |
| Mixed | 80 | 0.446 ms | 0.738 ms | 0.999 ms | MiniSat 2.2 · 0.212 ms |

We take the median of five times on each fully solved case, then report the median and nearest-rank 90th percentile across cases. Each method shown here finished the full corresponding set. The [full table](results/summary.csv) includes methods that missed some cases. Compare raw times only on matching inputs.

## Sensitivity to the test mix

| Configuration | All 2,160 · mean PAR-2 | 40 impossible parity · mean | Other 2,120 · mean | All 2,160 · median |
| --- | ---: | ---: | ---: | ---: |
| LockLab Unified | 0.471 ms | 0.201 ms | 0.476 ms | 0.443 ms |
| Glucose 4.2.1 | 0.493 ms | 10.900 ms | 0.297 ms | 0.278 ms |
| MiniSat 2.2 | 0.686 ms | 22.923 ms | 0.266 ms | 0.248 ms |
| LockLab: Parity + Direct | 1.114 ms | 0.286 ms | 1.130 ms | 1.047 ms |

Lower is better. PAR-2 averages all five rounds, charging 2,000 ms per timeout or unknown. All four methods above finished every call. The last column takes the median of each lock’s five times and then the median across locks.

This follow-up calculation removes one input family from the recorded calls. It shows how 40 generated parity contradictions changed the ranking. Adding the parity equations modulo two cancels each dial and proves that zero equals one, an immediate contradiction. All 2,160 inputs remain in the original comparison.

[All ten configurations](results/sensitivity.csv) · [Recompute from raw timings](sensitivity.py)

## Paired results

| Other configuration | Both solved | Unified faster | Other faster | Ties |
| --- | ---: | ---: | ---: | ---: |
| Glucose 4.2.1 | 2,160 | 70 | 2,090 | 0 |
| MiniSat 2.2 | 2,160 | 45 | 2,115 | 0 |
| LockLab: Parity + Direct | 2,160 | 2,160 | 0 | 0 |
| Kissat 4.0.4 | 2,160 | 1,968 | 192 | 0 |
| CaDiCaL 3.0.0 | 2,160 | 1,985 | 175 | 0 |
| CryptoMiniSat 5.18.1 | 2,160 | 1,725 | 435 | 0 |
| LockLab Parity + Repairs | 2,157 | 2,157 | 0 | 0 |
| LockLab Direct | 2,140 | 2,085 | 55 | 0 |
| LockLab Repairs | 2,077 | 2,077 | 0 | 0 |

For each pair we compare the per-case medians only where both methods finished in all five rounds. [All pairs](results/paired.csv) · [Per-case numbers](results/by_case.csv) · [Environment and hashes](results/environment.json)

## What ran

The 2,160 inputs consist of 2,000 random SATLIB formulas with 50 variables, 80 graph parity formulas and 80 mixed formulas. The last two families use 24, 36, 48 and 60 variables. They are the [archived inputs](../../data/manifest.csv) from the [previous comparison](../../README.md#which-problems). The 100 additional linked controls, 720 history records and 34 stress records are outside this ranking.

The [new runner](../../compare_unified.py) adds one adapter to the [unchanged nine-way runner](../../bench.py). It runs one active solver at a time on a single pinned CPU core. Each worker has a 1 GiB address-space limit. The timeout is one second per call. Case order and method order are shuffled using the recorded seed. Warm-up and compiler work finish before trials. The timer includes conversion from in-memory clauses, preprocessing, solving and extracting a key. Unified also checks every returned key inside its timed wrapper. Independent grading happens outside timing. The worker watchdog permits 150 ms of transport slack, and measured calls over the one-second deadline count as timeouts.

The earlier [nine-way results](../../results/summary.csv) remain available. The [controlled feature study](../README.md#timed-comparison) uses uncapped medians and a different timing method. Compare times within the same study. This run uses small inputs already examined during development. The results are sensitive to interface costs and the choice of problems. Assessing general performance requires additional, unseen instances.

## Reproduce the results

Use CPython 3.12 on Linux. From the repository root, verify the saved run and print the sensitivity table without installing external solvers.

```sh
python -B benchmarks/compare_unified.py
python -B benchmarks/unified/competition/sensitivity.py
```

The first command verifies source and data hashes, 1,095 SAT witnesses, 1,025 contradiction proofs containing 67,600 reverse unit propagation steps and 40 parity contradictions. It checks the shuffled schedule, all 108,000 outcomes and every returned key. It regenerates the three CSV tables and the scorecard in a temporary directory for a byte comparison. The second prints the sensitivity table to standard output.

To time all ten methods, use a C++17 compiler and the pinned packages. Choose fresh output directories. A smoke run checks the interfaces on ten inputs. The full command writes and verifies its own summary, raw data and interactive scorecard. Runtime measurements vary by machine.

```sh
python -m venv .venv
.venv/bin/python -m pip install -r benchmarks/requirements.txt
.venv/bin/python -B benchmarks/compare_unified.py --run benchmarks/smoke --smoke --repeats 1
.venv/bin/python -B benchmarks/compare_unified.py --run benchmarks/unified/competition/rerun
```

To run Unified alone, use [the quick start](../../../RUNNING.md#locklab-unified). No SAT packages are needed.
