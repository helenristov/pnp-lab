# Solver benchmarks

[Project overview](../README.md) · [Note 13](../research-notes/LockLab-Note-13.pdf) · [Unified code](unified/) · [Ten-way results](unified/competition/) · [Earlier nine-way benchmark](#earlier-comparison) · [Run guide](../RUNNING.md#solver-benchmark)

[Unified precision by round](../experiments/combined/precision.csv) · [Combined coverage of Notes 14–17](../experiments/combined/) · [Head-to-head pilot with Note 15](reuse/)

## unified-256

[Current solver and study](unified-256/) · [Results by size](../README.md#2-solver-benchmark-results) · [Run instructions](../RUNNING.md#unified-256) · [Median times](unified-256/results/medians.csv) · [Independent proof index](unified-256/results/proofs.csv)

The 256-variable engine runs both the original policy and the new two-pass ranking with fewer trials. They were compared with MiniSat 2.2 and Glucose 4.2 on 999 random SATLIB formulas at 150, 175, 200, 225 and 250 variables. All four configurations answered correctly in all three rounds. At 250 variables, unified-256 averaged **503.45 ms** of CPU time, versus **1,458.54 ms** for the original policy, **2,202.77 ms** for MiniSat and **2,781.78 ms** for Glucose.

The older comparisons below use other inputs and timeout rules. Their PAR-2 scores are kept separate from these mean CPU times.

## LockLab Unified

**Unified ranked first of ten by mean PAR-2 on this run.** It solved **2,160 of 2,160 locks** in each of five shuffled rounds. Every round produced 1,095 verified keys and 1,065 correct impossibility decisions. All 10,800 Unified calls finished within the one-second limit.

**Why the ranking changes.** Glucose had the lower median time on **2,090 of 2,160** locks. On the 40 impossible parity locks, Unified averaged **0.201 ms** per call and Glucose averaged **10.900 ms**. Those 40 cases reverse the order of the means. Excluding them puts MiniSat first at 0.266 ms, Glucose second at 0.297 ms and Unified third at 0.476 ms.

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

Lower is better. Each timeout or unknown costs 2,000 ms under a one-second limit. Each failure column counts distinct locks affected at least once. A case counts as solved only if the configuration gave the correct answer in all five rounds. No incorrect answer was recorded. The [full results](unified/competition/) include head-to-head comparisons, input families and the [effect of excluding the 40 parity contradictions](unified/competition/results/sensitivity.csv).

All ten configurations ran one at a time on a single core. Unified combines LockLab’s own algebra, link detection, local reasoning, repairs and complete search. Other SAT solvers ran independently. The times include per-call wrapper overhead.

| Experiment | Question | Data |
| --- | --- | --- |
| [Ten-way benchmark](unified/competition/) | How did the new solver compare with other configurations? | 108,000 calls · [Offline scorecard](https://raw.githubusercontent.com/helenristov/pnp-lab/main/benchmarks/unified/competition/results/Lock-Lab-Scorecard.html) · [CSV](unified/competition/results/summary.csv) |
| [Six configurations](unified/#timed-comparison) | Which parts saved work within the new implementation? | 67,800 uncapped calls on the 2,160 and 100 linked controls |
| [Historical replay](unified/#historical-replay) | Did earlier decisions agree? | 720 records from Notes 7, 11 and 12 |
| [Stress test](unified/bound.md) | Can substitution remove repeated work? | Two layouts, 17 sizes each, separate from timing |

### Reproduce the ten-way comparison

From the repository root, use Python 3.12 on Linux to verify the recorded decisions and regenerate the scorecard in a temporary folder. The second command prints the sensitivity table. No solver packages are needed to verify the recorded calls.

```sh
python -B benchmarks/compare_unified.py
python -B benchmarks/unified/competition/sensitivity.py
```

[Run a fresh benchmark](unified/competition/#reproduce-the-results) · [Runner](compare_unified.py) · [Raw calls](unified/competition/results/runs.csv.gz) · [Machine and versions](unified/competition/results/environment.json)

## Earlier comparison

The original nine-way run below predates Unified. Its results, inputs and runner remain available. Use the ten-way results above for comparisons with Unified.

### LockLab: Parity + Direct

[Project overview](../README.md) · [Run the benchmark](#run-the-benchmark) · [Verify the results](#verify-the-results) · [Source](bench.py) · [Download the scorecard](https://raw.githubusercontent.com/helenristov/pnp-lab/main/benchmarks/results/Lock-Lab-Scorecard.html)

**14 December 2026** · 2,160 distinct 3-CNF formulas · 9 configurations · 5 shuffled rounds · 97,200 calls

The solver looks for groups of clauses that mean an even or odd number of three dials must be on. It combines those equations to prove a contradiction or produce a candidate key. If the candidate fails or the equations give no answer, it starts direct search on the original formula. Look for `xor-direct` in the code and CSV files.

## Overall results

LockLab: Parity + Direct solved **2,160/2,160** locks every round. It returned 1,095 valid keys and 1,065 correct impossibility decisions per round, with zero errors, unknown results or timeouts. The parity step resolved 80 cases. Direct search finished 2,080. All five external solvers also achieved complete coverage.

| Rank | Configuration | Solved in all rounds | Unknown cases | Timeout cases | Mean PAR-2 |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | Glucose 4.2.1 | 2,160 | 0 | 0 | 0.514 ms |
| 2 | MiniSat 2.2 | 2,160 | 0 | 0 | 0.716 ms |
| **3** | **LockLab: Parity + Direct** | **2,160** | **0** | **0** | **1.148 ms** |
| 4 | Kissat 4.0.4 | 2,160 | 0 | 0 | 2.119 ms |
| 5 | CaDiCaL 3.0.0 | 2,160 | 0 | 0 | 2.740 ms |
| 6 | CryptoMiniSat 5.18.1 | 2,160 | 0 | 0 | 6.995 ms |
| 7 | LockLab Parity + Repairs | 2,157 | 3 | 0 | 7.386 ms |
| 8 | LockLab Direct | 2,140 | 0 | 20 | 19.322 ms |
| 9 | LockLab Repairs | 2,077 | 83 | 0 | 80.961 ms |

Lower PAR-2 is better. It averages all attempts, charging 2,000 ms for each timeout or unknown. A problem counts once in the timeout column if any round exceeded the one-second limit. Across all methods, 97,200 calls produced 49,055 valid keys, 47,617 correct impossibility decisions, 430 unknowns and 98 timeouts. No method returned an incorrect answer.

[All timings](results/summary.csv) · [Head-to-head results](results/paired.csv) · [Per-case medians](results/by_case.csv) · [Raw CSV log, compressed](results/runs.csv.gz) · [Environment](results/environment.json)

## Where parity helped

On **each of the 40 impossible parity locks**, LockLab: Parity + Direct had a lower five-round median time than all five external solvers. Each dial occurs in two equations. Adding all the equations modulo two cancels the dials. An odd total on the right leaves $0=1$, proving no key exists.

| Dials | Impossible locks | Parity + Direct median | Fastest external median | Ratio of medians |
| ---: | ---: | ---: | ---: | ---: |
| 24 | 10 | 0.160 ms | MiniSat · 0.340 ms | 2.1× |
| 36 | 10 | 0.232 ms | MiniSat · 1.567 ms | 6.8× |
| 48 | 10 | 0.294 ms | Kissat · 3.955 ms | 13.4× |
| 60 | 10 | **0.407 ms** | CaDiCaL · 19.955 ms | **49.1×** |

The ratios divide the lowest external group median by the LockLab group median before rounding. The comparison solver can change with size. Both lab parity modes used the same shortcut and skipped their search routines on all 80 pure parity locks.

## Where the shortcut cost time

| Set | Locks | LockLab Direct | LockLab: Parity + Direct | Fastest external median |
| --- | ---: | ---: | ---: | ---: |
| SATLIB, 50 dials | 2,000 | 0.583 ms | 1.089 ms | MiniSat · 0.250 ms |
| Solvable parity | 40 | 0.626 ms | 0.347 ms | Kissat · 0.122 ms |
| Impossible parity | 40 | 20 timed out at least once | 0.277 ms | Kissat · 3.053 ms |
| Mixed | 80 | 0.568 ms | 1.047 ms | MiniSat · 0.214 ms |

In head-to-head comparisons by median time, LockLab: Parity + Direct was faster than Glucose on exactly the 40 impossible parity locks. Glucose was faster on the other 2,120.

The table reports medians only when the method solved every problem in that row in all five rounds. SATLIB and mixed inputs all needed fallback, so checking for parity added work. The two repair configurations left the same three mixed locks unresolved. Two have keys (`mix-60-01` and `mix-60-15`) and one is impossible (`mix-60-08`).

These are small cases, including deliberately constructed examples. The results show when this implementation benefited from parity. They give no polynomial worst-case bound for 3-SAT.

## Methods

| Configuration | Work included in each timed call |
|---|---|
| LockLab Direct | Note 07 direct depth-first search with the repository's native propagation kernel. It may take exponential time. |
| LockLab Repairs | Note 07 repairs with two extra levels per proof, then pair trials if needed. It can return UNKNOWN. |
| LockLab: Parity + Direct | Try the experimental parity step, then run direct search on the original formula if needed. |
| LockLab Parity + Repairs | Try the same parity step, then use repairs on the original formula if needed. This can still return UNKNOWN. |
| MiniSat 2.2, Glucose 4.2.1, CaDiCaL 3.0.0, Kissat 4.0.4 | Fresh solver objects from the pinned PySAT package. Each receives the same clauses in the same order. |
| CryptoMiniSat | The pycryptosat 5.18.1 binding, single thread, with ordinary clauses only. |

The two parity configurations are experimental adapters. They use Note 12's equation extraction and elimination plus the candidate completion step from the earlier pilot. Four clauses ruling out all words of a given parity on a triple imply a linear equation over the two-element field. Combining equations can prove an inconsistency. For consistent equations the adapter sets free bits to zero, solves for the pivot bits, and checks the candidate against **all** original clauses. A failed candidate leaves open whether another key exists, so the backend receives the entire input. A contradiction or valid candidate ends the run before either backend is invoked. Small timing differences between the two adapters on these early exits are measurement variation.

The benchmark covers the methods listed above. Other research notes explore separate approaches. The earlier 100-formula pilot used pure Python for the lab methods. This comparison enables the repository's unmodified C++ propagation accelerator, changes the inputs and uses a new common cutoff. Compare methods within this study.

## Which problems?

- **SATLIB** uses every problem in [UF50-218 and UUF50-218](https://www.cs.ubc.ca/~hoos/SATLIB/benchm.html). Each of the 1,000 satisfiable and 1,000 unsatisfiable formulas has 50 variables and 218 clauses. Filenames and SHA-256 hashes are in [the manifest](data/manifest.csv). Import preserves literal order, clause order and any repeated clauses. Only headers, comments and whitespace are normalized. The original archives stay at SATLIB. Small timing and interface checks used a subset before measurement. The entire collection was then timed, with no filtering or tuning of solver parameters.
- **Parity** uses 10 graph pairs each at 24, 36, 48 and 60 dials. A cycle and a random perfect matching form a connected cubic graph. Each edge is a variable and each vertex supplies a ternary parity equation, translated into four clauses. Each pair toggles one vertex's right-hand side. One member has a key. In the other, XOR of the equations gives zero equal to one. These deliberately structured problems test the mechanism directly.
- **Mixed** uses 20 new graphs per size, always starting with consistent parity equations. Each receives 7n/4 extra independent random clauses. There are 55 satisfiable and 25 impossible formulas. The extra clauses can invalidate the first candidate even when some other candidate works.

No original pilot case was reused. No variable names, graphs, parity hints, dataset labels, correct outcomes, keys or timing histories were sent to the solvers. A worker gets just the variable count and signed triples. Both control families use the fixed generator in [cases.py](cases.py), seed 502186014.

## Measurement and interpretation

The host was a shared Linux x86-64 system with an AMD EPYC 9V74 CPU. All timed workers were pinned to the same logical core, with one active at a time. Each worker had a 1 GiB virtual address-space limit. Every timed call used a fresh solve state after imports and unrelated warm-up instances. Each of five rounds shuffled the problems, then independently shuffled the order of solvers for every problem. Repeats measure timing variation and do not add independent problems.

The clock covers in-memory API calls including clause conversion, fresh solver setup, internal checks, preprocessing, fallback, search, model extraction and normal disposal. Process creation, file reading, interprocess transfer, compilation and independent answer checks are excluded. The one-second wall-clock limit is applied to the recorded call. The parent allows 150 ms for communication before it restarts an unresponsive worker. Watchdog kills have no measured duration. These are Python API measurements, with different native and Python costs. The machine was shared. Rankings on tiny inputs can be especially sensitive to setup overhead and wrapper defaults. No claim is made about native executable rankings or large industrial instances.

A case counts as solved only if all five calls return the correct status on time and every returned key is valid. A quick UNKNOWN never receives credit as a solve. For each fully solved case, take its median time. Columns report the median, mean or nearest-rank 90th percentile of those case medians. Comparisons of raw times should use identical case sets. [Pairwise metrics](results/paired.csv) use only cases both configurations solved in every round. The median of per-case ratios can differ from the ratio of the group medians. The PAR-2 mean instead uses all calls, substituting two seconds for each timeout or UNKNOWN. Wrong answers invalidate a run. Scores are in milliseconds except for the raw log's integer nanoseconds.

## Verify the results

Run all commands from the **repository root** with CPython 3.12 and assertions enabled. Verification needs only the standard library and works offline.

```sh
python -B benchmarks/verify.py
```

[The checker](verify.py) checks each input hash and its truth certificate, then checks the order of calls, deadlines, answers and returned keys. It rebuilds all three tables and the HTML scorecard in a temporary directory and compares them byte for byte with the published files.

- 1,095 satisfiable formulas have explicit keys checked against every clause.
- For 1,025 impossible formulas, the checker replays 67,600 reverse unit propagation proof steps from Glucose. Negating each proposed clause forces a contradiction. The final clause is empty.
- For the remaining 40 impossible formulas, the checker tests all eight assignments per triple and confirms cancellation to an odd right-hand side.

Each impossibility verdict is compared with one independently verified proof for that instance. Generating and verifying these proofs took place outside the timed runs.

To inspect the ranking, download [the standalone scorecard](https://raw.githubusercontent.com/helenristov/pnp-lab/main/benchmarks/results/Lock-Lab-Scorecard.html) and open the saved HTML file in a browser. It starts on **All** with **PAR-2 mean** selected. Use the 60-dial shortcut to see the largest difference. Under **Parity**, switch between **Opens** and **Impossible** to compare the two outcomes.

## Run the benchmark

Use Linux or a Linux environment such as WSL, CPython 3.12, and a C++17 compiler named `c++`. Install the pinned packages in a virtual environment. The timing runner compiles the propagation kernel in a temporary directory. It reads the problem data already in this checkout.

```sh
python -m venv .venv
.venv/bin/python -m pip install -r benchmarks/requirements.txt
.venv/bin/python -B benchmarks/bench.py --repo . --out benchmarks/smoke --smoke --repeats 1
```

The smoke test runs all nine configurations on ten inputs. For the full comparison, use a new output folder. The next commands run five rounds, check the results and build a new scorecard.

```sh
.venv/bin/python -B benchmarks/bench.py --repo . --out benchmarks/rerun --repeats 5
.venv/bin/python -B benchmarks/verify.py --results benchmarks/rerun
.venv/bin/python -B benchmarks/summarize.py benchmarks/rerun
```

Open `benchmarks/rerun/Lock-Lab-Scorecard.html` locally. A fresh run writes `runs.csv`. The stored log is compressed as `runs.csv.gz`. Both readers support either format. If repeating the commands, select a new output path throughout to preserve earlier runs.

The [recorded environment](results/environment.json) pins the [lab revision](https://github.com/helenristov/pnp-lab/tree/db30dd9bfb4ad1af097cf0f7d6a07a75da54368d), source hashes, package versions and compiler flags. The runner records the original baseline revision in `rev`. Compare `source_sha256` with the published file to detect source changes in a later checkout. Timing values depend on the machine.

## Inspect or rebuild the data

The first command exports all 2,160 DIMACS files. The next two rebuild inputs from the original SATLIB archives and compare their normalized hashes. The archive download requires network access on first use. The final two commands regenerate and verify the proof records.

```sh
python -B benchmarks/cases.py --dimacs benchmarks/cnf
python -B benchmarks/cases.py --archives benchmarks/archives --rebuild benchmarks/rebuilt
cmp benchmarks/data/manifest.csv benchmarks/rebuilt/manifest.csv
.venv/bin/python -B benchmarks/certify.py benchmarks/new-certs
python -B benchmarks/verify.py --certs benchmarks/new-certs --truth-only
```

On Linux, `(cd benchmarks && sha256sum -c SHA256SUMS.txt --quiet)` checks the saved data, code and reports.

## Sources

- [SATLIB, University of British Columbia](https://www.cs.ubc.ca/~hoos/SATLIB/benchm.html) · [UF50 archive](https://www.cs.ubc.ca/~hoos/SATLIB/Benchmarks/SAT/RND3SAT/uf50-218.tar.gz) · [UUF50 archive](https://www.cs.ubc.ca/~hoos/SATLIB/Benchmarks/SAT/RND3SAT/uuf50-218.tar.gz)
- [Note 07 solver](https://github.com/helenristov/pnp-lab/blob/db30dd9bfb4ad1af097cf0f7d6a07a75da54368d/experiments/proof-gaps/solve.py) · [Note 12 parity code](https://github.com/helenristov/pnp-lab/blob/db30dd9bfb4ad1af097cf0f7d6a07a75da54368d/experiments/depth/parity_proof.py)
- [PySAT](https://pysathq.github.io/docs/api/solvers.html) · [CryptoMiniSat](https://github.com/msoos/cryptominisat)
