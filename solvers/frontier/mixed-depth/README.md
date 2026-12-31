# Frontier · Search depth on 220 Mixed formulas

**31 December 2026 · Working study pending independent review**

[Report (PDF)](LockLab-Mixed-Depth.pdf) · [Full verification package (ZIP)](LockLab-Mixed-Depth-Checks.zip) · [Results by size](by-size.csv) · [All 220 records](LockLab-Mixed-Depth.csv) · [Checksums](SHA256SUMS)

> **[Follow-up · 220/220 certified](../mixed-144/)**. A separate trial with twice the leaf budget resolved the 20 cases that the released procedure declined. It added 9 SAT assignments and 11 UNSAT refutations. The table and chart below preserve the original run.

**Frontier’s released bounded backdoor certified 200 of 220 formulas.** The 105 SAT assignments and 95 UNSAT refutations cover every input tested through 132 variables. All 20 inputs at 144 variables returned `UNKNOWN` before search in this run. Those rows have no measured depth.

![Median search depth rose from 6 to 25 and maximum depth from 7 to 28 over the 24–132-variable batches. At 144 variables the solver did not search.](depth-chart.png)

Each point represents 20 inputs. The orange line uses the numerical cutoff for [direct method 10’s projected rank](../PARITY-PLUS.md) as a comparison. **Every measured search stayed below this line.** That observation applies to these 200 inputs. The bounded backdoor enforces the separate limit described below.

## Depth guarantee

Let $N$ be the canonical DIMACS length in bits. The [released bounded procedure](https://github.com/helenristov/pnp-lab/blob/47ec0f8b08f7813c78b8303018795e262140b673/solvers/frontier/bounded_mixed.py) counts the $d$ edges outside a spanning tree of the recognized graph. It starts only when $2^d \leq N^3$. Each branch makes a choice on a previously unset non-tree edge. Once these edges are fixed, unit propagation determines the remaining edges or detects a contradiction.

For every admitted input, the maximum visited depth $h$ satisfies

$$h \leq d \leq \lfloor 3\log_2 N\rfloor.$$

The tree has at most $N^3$ leaves, with polynomial work at each node. The cubic bound counts leaves. The full Mixed generator has $d=n/3+1$ for $n$ edge variables. This dimension eventually exceeds the logarithmic limit, so the procedure provides **no polynomial-time decision guarantee for the full family**.

| Edge variables | Graph dimension | Admission limit | Median depth | Max depth | Median leaves | Result |
|---:|---:|---:|---:|---:|---:|---|
| 96 | 33 | 46 | 19 | 22 | 2,872 | 6 SAT, 14 UNSAT |
| 108 | 37 | 46 | 21.5 | 23 | 5,422 | 6 SAT, 14 UNSAT |
| 120 | 41 | 47 | 23 | 26 | 10,589 | 7 SAT, 13 UNSAT |
| 132 | 45 | 47 | 25 | 28 | 22,823.5 | 7 SAT, 13 UNSAT |
| 144 | 49 | 48 | — | — | — | 20 UNKNOWN |

Depth counts explicit decisions on the longest path visited, including failed branches. Forced assignments add no levels. SAT runs stop at the first satisfying assignment. UNSAT runs close the entire pruned tree. From 120 to 132 variables, median depth rose by two decisions while the median number of leaves more than doubled.

## How the study relates to the benchmark

The [earlier study](../bounded-mixed/) combined 120 direct decisions and 60 backdoor decisions. To measure depth consistently, this study ran the first 120 through the same bounded procedure, replayed the 60 archived runs, and checked two further batches of 20. The 132-variable batch added 20 certified answers. Only 80 of the 220 inputs overlap the main benchmark, where direct Frontier remains at **625 of 2,855**.

The original study used earlier samples to select its coefficient and traversal order. The depth study kept both fixed. This seeded sequence cannot establish the growth rate of unrestricted search.

## Reproduce the checks

Download the [verification package](LockLab-Mixed-Depth-Checks.zip) and extract it. In the extracted `LockLab-Mixed-Depth-Checks` folder, use Linux or WSL, Python 3.12 with assertions enabled and a C compiler named `cc`.

```sh
sha256sum -c SHA256SUMS
python3 -B replay.py --workers 4
```

The replay reconstructs all 220 ordered inputs and checks their hashes. It evaluates every SAT key against the original clauses and replays the visited prefix to check its counters. An independent checker validates each UNSAT tree and reconstructs its counters, and DRAT-trim replays each refutation in forward RUP-only mode. A guard confirms that none of the 20 declined records called the search routine. Both CSVs must match byte for byte.

To also regenerate all admitted answers with the pinned solver, run the longer check from the same extracted folder.

```sh
python3 -B replay.py --workers 4 --regenerate
```

The [checksums beside this README](SHA256SUMS) cover the public downloads and chart. The archive has its own manifest for the included solver modules, verification code, reference tables, evidence and report.
