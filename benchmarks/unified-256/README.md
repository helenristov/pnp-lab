# unified-256

[LockLab](../../README.md) · SATLIB study of 15 December 2026 · [Download the interactive results](https://raw.githubusercontent.com/helenristov/pnp-lab/main/benchmarks/unified-256/LockLab-Scaling.html) · [Raw measurements](results/timings.csv) · [Proof index](results/proofs.csv)

**The larger SATLIB formulas gave the new search policy a bigger advantage.** Across 150-variable problems, unified-256 saved 40.0% of the original policy's CPU time. At 250 variables it saved 65.5%. At that largest size MiniSat used 4.38 times and Glucose used 5.53 times as much CPU time as unified-256.

This package implements a standalone solver for 1–256 Boolean variables and supplies the code, inputs, logs, witnesses and conflict trees to check the comparison. The results files use `improved` for unified-256, `baseline` for the original policy on the 256-variable engine, `m22` for MiniSat 2.2 and `g42` for Glucose 4.2. The [original Unified source](../unified/) remains available.

**Try the solver** from this directory with Python 3.12, Linux or WSL and a C++17 compiler.

```sh
./unified-256 examples/cross256.cnf --trace
```

The example connects dials 1, 64, 65, 127, 128, 129, 192, 193 and 256. It exercises all four words in the same key. The solver derives seven equations and returns a checked 256-bit assignment. [Full instructions](#6-run-it)

## 1. What was measured

All four solvers returned the right decision on every one of the 999 formulas in each of three runs. That is 11,988 completed calls with no timeout, 6,000 checked satisfying keys and 5,988 decisions of impossibility. The useful differences here are time and work per answer.

Times below are **mean milliseconds of process CPU time per formula**. First take the median of each solver's three runs on each formula. Then average those medians within a row. The old policy runs on the same new 256-variable kernel. Every ratio divides the comparison solver’s total time by unified-256’s total for the same formulas.

| Variables | Cases | Original policy | unified-256 | MiniSat 2.2 | Glucose 4.2 | Saved vs original | vs MiniSat | vs Glucose |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 150 | 200 | 18.44 | **11.07** | 11.99 | 23.08 | 40.0% | 1.08× | 2.09× |
| 175 | 200 | 53.09 | **28.84** | 38.09 | 85.35 | 45.7% | 1.32× | 2.96× |
| 200 | 199 | 161.90 | **73.16** | 137.05 | 312.17 | 54.8% | 1.87× | 4.27× |
| 225 | 200 | 459.01 | **186.99** | 555.22 | 1,016.29 | 59.3% | 2.97× | 5.43× |
| 250 | 200 | 1,458.54 | **503.45** | 2,202.77 | 2,781.78 | 65.5% | 4.38× | 5.53× |
| Pooled | 999 | 430.46 | **160.79** | 589.48 | 844.27 | 62.6% | 3.67× | 5.25× |

**How much stronger is the advantage?** Comparing the endpoints, the saving relative to the original policy grew by 25.5 percentage points (95% interval 22.1 to 29.0). Relative to MiniSat the change was 69.4 percentage points (95% interval 63.5 to 75.8). Relative to Glucose it was 29.8 percentage points (95% interval 26.2 to 34.0). The last step against Glucose, from 225 to 250, was small, with a change of +0.30 percentage points and a 95% interval from -1.59 to 2.24. That step is compatible with a plateau.

**Speed and consistency differ.** unified-256 beat MiniSat on 95 of 200 formulas at 150 variables and 175 of 200 at 250. Some early SAT discoveries favor a different search order. The pooled ratio weights long calls more heavily than a count of wins. [Paired comparisons](results/comparisons.csv) include median and geometric mean ratios, wins, losses, ties and intervals. [Changes by size](results/trends.csv) include adjacent comparisons.

## 2. Where the advantage appears

**unified-256 was the fastest of all four on every one of the 200 UNSAT formulas at 225 and 250 variables**, measured by median CPU time. On the 100 SAT formulas at 250 variables, MiniSat was quicker than unified-256 on 25 and Glucose was quicker on eight.

### 250 variables, by answer type

| Type | Compared with | Other solver, ms | Improved, ms | Speedup | 95% interval | Improved wins |
|---|---|---:|---:|---:|---:|---:|
| SAT | Original policy | 626.17 | 209.87 | 2.98× | 2.35–3.79× | 77/100 |
| SAT | MiniSat 2.2 | 787.83 | 209.87 | 3.75× | 2.76–5.09× | 75/100 |
| SAT | Glucose 4.2 | 1,604.74 | 209.87 | 7.65× | 6.12–9.57× | 92/100 |
| UNSAT | Original policy | 2,290.90 | 797.04 | 2.87× | 2.80–2.95× | 100/100 |
| UNSAT | MiniSat 2.2 | 3,617.70 | 797.04 | 4.54× | 4.25–4.82× | 100/100 |
| UNSAT | Glucose 4.2 | 3,958.82 | 797.04 | 4.97× | 4.76–5.17× | 100/100 |

SAT requires one valid key. On UNSAT, the solver must establish that every possible key fails. A lucky early key can affect SAT time. The 100 impossible locks at 250 variables are especially useful for testing whether the gain survives when finding a key early is impossible.

### 250 variables, long runs and throughput

| Solver | Median, ms | 95th percentile, ms | Maximum, ms | At most 1 second | Fastest of four |
|---|---:|---:|---:|---:|---:|
| Original policy | 1,399.49 | 3,438.82 | 5,366.78 | 79/200 | 20/200 |
| unified-256 | 484.37 | 1,191.18 | 1,540.74 | 182/200 | 155/200 |
| MiniSat 2.2 | 1,647.85 | 6,745.25 | 9,499.43 | 77/200 | 20/200 |
| Glucose 4.2 | 2,704.39 | 5,904.72 | 10,400.44 | 47/200 | 5/200 |

These are summaries of the 200 per-formula medians. Thresholds were applied after completion. The run had no timeout. A missed threshold still has a measured answer and time.

**Sensitivity.** The individual 250-variable rounds gave speedups of 2.87–2.93× against the original policy, 4.33–4.42× against MiniSat and 5.49–5.57× against Glucose. Using elapsed time instead of CPU time, the corresponding three-run ratios were 2.89×, 4.38× and 5.54×. The [per-round totals](results/rounds.csv) and [score table](results/scores.csv) cover both clocks, each size and both answer types.

## 3. How the solver changed

- **Width.** Four little-endian 64-bit words now carry each variable set, partial key, clause mask, graph row and parity row. The C interface reads eight words per clause and returns four for a key, followed by counters. Dial 1 is the lowest bit. For dial $i$, use word $\lfloor(i-1)/64\rfloor$ and bit $(i-1)\bmod 64$. Dial 129 starts the third word and dial 256 ends the fourth. Both policies use the same cached signed literals, propagation, parity elimination, repair logic and separator test.
- **Original policy.** Probe up to ten dials at the root and four in each subsequent lookahead pass. A score based on positive and negative occurrences ranks the choices.
- **Improved policy.** Keep the root budget. Below the root, probe one dial per pass, still considering both assignments. Take the best candidate directly when a sorted list is unnecessary. Use the previous pilot’s two-pass signed ranking in main search. A rank changes the order of exploration. It never certifies that a branch is impossible.
- **What stayed separate.** The sparse AIM pair pass and the group-recovery experiments were not part of the pilot's random 3-SAT comparison. This test uses its combined search policy. Neither external solver runs inside unified-256.

On the 250-variable cases, the new policy reduced trial assignments from **42,249,142 to 8,593,513** (79.7% fewer) and search nodes from **4,374,218 to 2,599,776** (40.6% fewer). A trial is a lookahead on one value of one variable. A node is a main search call. These counts take one deterministic replay per case. Neither Unified variant extracted a triple parity equation or a signed link on the 999 cases. The evidence here favors the search changes. The experiment measures them jointly and does not isolate their individual effects. [Search counters](results/work.csv)

### Ranking rule

For a signed literal $\ell$, let $b_\ell,t_\ell$ count its occurrences in the remaining binary and ternary clauses. Put $d_\ell=8b_\ell+t_\ell$, let $u$ count unassigned used variables and set $\mu=1+\lfloor\sum_\ell d_\ell/(2\max(1,u))\rfloor$. If $\bar a$ denotes the opposite sign of $a$, the second pass uses

$$
s_\ell=\mu^2+
\sum_{(\ell\lor a\lor b)}(1+d_{\bar a})(1+d_{\bar b})
+8\mu\sum_{(\ell\lor a)}(1+d_{\bar a}).
$$

Rank variable $i$ by $s_{x_i}s_{\neg x_i}$ in descending order, before the existing separator rule. The polarity vote retains the old weighting. A failed trial can rule out its tested value, and an implication seen under both values can be kept. Otherwise the solver branches.

## 4. Data and experimental design

The ten [SATLIB collections at UBC](https://www.cs.ubc.ca/~hoos/SATLIB/benchm.html) are [uniform random 3-SAT near the phase transition](https://www.cs.ubc.ca/~hoos/SATLIB/Benchmarks/SAT/RND3SAT/descr.html). Each clause contains three different variable IDs. Each solver saw the same original clause and literal order. We randomized the sequence of formulas and solvers. No formulas were generated for this comparison.

| Variables | Clauses | UF, satisfiable | UUF, impossible |
|---:|---:|---:|---:|
| 150 | 645 | 100 | 100 |
| 175 | 753 | 100 | 100 |
| 200 | 860 | 100 | 99 |
| 225 | 960 | 100 | 100 |
| 250 | 1,065 | 100 | 100 |

The catalog lists 100 UUF200 cases. The downloaded archive contains indices 01–99 only. Every available formula is included, with no replacement or padding. [Archive checksums](sources.sha256) and the [case manifest](results/manifest.csv) identify each archive, original path, expected answer, source byte digest and ordered formula digest. The archive directory also holds the six earlier sets used only for regression testing.

Each shuffled formula-round block uses one CPU core. Inside a block, the four solvers run sequentially in seeded random order with a fresh search state. Up to nine independent blocks run concurrently on an AMD EPYC 9V74 host. Each solver is single-threaded. Process CPU time is primary to reduce sensitivity to scheduling delays. Elapsed time is also logged. Compiler and wrapper differences, host load and memory contention can affect results. Some untimed regression tests and report checks ran concurrently. This is a comparison of the specified interfaces and builds.

The timer starts with clauses already parsed in memory. It covers conversion, solver initialization, solving and key extraction. Each Unified policy also checks its key internally. Compilation, file I/O, independent validation, proof production and reporting are excluded. The C++ build uses GCC 14.2, `-O3 -march=native` and C++17. MiniSat 2.2 and Glucose 4.2 use PySAT's `m22` and `g42` bindings with default parameters. [Configuration and build hashes](results/system.json)

For per-case medians $t_{m,i}$, the reported speedup and percentage saved against competitor $m$ are

$$
S_m=\frac{\sum_i t_{m,i}}{\sum_i t_{\mathrm{improved},i}},
\qquad G_m=100\left(1-\frac{1}{S_m}\right).
$$

The percentile bootstrap draws 10,000 paired samples with replacement within each size and label, retaining the same case indices for all methods. Endpoint differences use separate draws for different sizes. The three timings are repeated measures of one formula. The intervals describe formula-to-formula variability conditional on the family mixture, not systematic hardware effects. They are unadjusted exploratory intervals. The earlier 75–125 pilot used five wall-clock rounds. Its timings are excluded here.

## 5. How to check the answers

For SAT, `analyze.py` evaluates every saved key on the original signed clauses. For each UNSAT case a separate untimed pass produces a binary tree, using Unified's ranking and ordinary clause propagation with no algebra or repair shortcuts. This is a certificate of the input's impossibility, separate from any timed solver’s internal trace.

In the [certificate archive](results/unsat.zip), each byte in preorder is either a branching variable from 1 to 250 or zero for a conflict leaf. The false subtree precedes the true subtree. The [independent checker](proof_check.cpp) uses its own signed-literal representation. It checks each branch variable is unassigned, propagates forced values, requires a conflict at every leaf and consumes the entire tree. Branches exhaust the possible values and unit propagation preserves every model extending the branch. Induction up the tree therefore proves there is no model. This certificate format is specific to these ternary inputs.

All **499 trees**, with 5,496,709 branch nodes and 5,497,208 conflict leaves, were replayed. The checker also rejected eight negative controls, including a truncated proof and a proof applied to a satisfiable problem. The [index](results/proofs.csv) records every proof hash, depth and size.

Additional checks cover all widths from 1 through 256, cross-word equations and contradictions, 500 sparse relabelings and 5,262 truth-table cases in five modes per policy. On all 2,400 earlier SATLIB formulas, both wide policies matched the saved status, key and archived work counters from the respective 128-variable pilot versions. See [test log](results/tests.txt) and [regression log](results/regression.txt).

## 6. Run it

Use Linux, CPython 3.12 and a C++17 compiler with unsigned 128-bit scalar arithmetic for ranking. Start in `benchmarks/unified-256`. Standalone unified-256 and the certificate checker need no SAT package.

```bash
sha256sum --check SHA256SUMS.txt
./unified-256 examples/mixed.cnf --trace
./unified-256 examples/cross256.cnf --policy baseline
python3 tests.py
python3 regression.py
python3 certify.py
```

The solver accepts DIMACS with 1–256 variables and up to 100,000 clauses of width at most three. Repeated variable IDs within a clause are rejected. Each new CLI process compiles a temporary shared library. Reuse `Solver("improved")` in Python to compile once. The Python API accepts signed integer tuples and returns the status, key and work counters.

```python
from locklab import Solver

solver = Solver("improved")
print(solver.solve(256, [(1, -129, 256), (129,), (-1,)]))
```

To audit the archived measurements, rebuild the scorecard or repeat the benchmark, install the pinned Python packages. The archived inputs allow offline verification after software installation. Missing archives are fetched from UBC and checked against SHA-256.

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python analyze.py
python report.py --output checked.html

# Fresh results in a separate folder
python run.py --out rerun --workers 9 --rounds 3
python analyze.py --out rerun
python certify.py --generate --out rerun
python certify.py --out rerun
python report.py --base rerun --output rerun/scorecard.html
```

Use `python run.py --out smoke --smoke --rounds 1` for ten complete cases. The analysis script expects a full corpus. Reproduction should preserve answers, while CPU times can vary. [Per-case medians](results/medians.csv) and [all solver calls](results/timings.csv) preserve the original measurements.

## 7. Interpretation and provenance

unified-256's mean time itself grew by **45.5×** between 150 and 250 variables. This is a relative speed advantage on one distribution. Variable count is an imperfect indicator of difficulty. Five input sizes cannot establish the asymptotic curve or a polynomial worst-case bound for general 3-SAT. The experiment leaves P versus NP open.

- [LockLab source and research](https://github.com/helenristov/pnp-lab/tree/9b9df7edc9ac8ef5dff26697c79ca6541a21b6eb/benchmarks/unified). Original C++ SHA-256 `c6eea0fc3e2159e989cbefd6258c74bf14f62bff61553117bdf9d14655f3179b`. The new package is self-contained. Its low-level packed interface is wider.
- The earlier LockLab solver pilot supplied the `combined` policy and the first-round reference columns in [pilot_reference.csv](pilot_reference.csv). Its original SATLIB run log has SHA-256 `9e5e6ddab8f16a1e7a9c253052b182f671f64e7af71faf6b0de67ef6defd367d`.
- Holger H. Hoos and Thomas Stützle, [SATLIB — An Online Resource for Research on SAT](https://www.cs.ubc.ca/~hoos/Publ/sat2000-satlib.pdf), SAT 2000, pp. 283–292, IOS Press, 2000. [SATLIB](https://www.satlib.org/).
- [PySAT solver interfaces](https://pysathq.github.io/docs/html/api/solvers.html) for the two external baselines.
