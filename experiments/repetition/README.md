# LockLab · Repeated subproblems

**Mathematics and solver improvements** · [Combined evidence](../combined/) · [All 19 papers](../../README.md#4-research-papers-by-focus-area) · [Run from the repository root](../../RUNNING.md#notes-14-to-17)

**Research note 15 · 15 December 2026 · Draft for review**

[Read the illustrated paper](../../papers/LockLab-Repeated-Subproblems.pdf) · [Try the offline loop](LockLab-Loop.html) · [Read the formal proofs and references](PROOFS.md)

This experiment asks whether a solver seeing only a scrambled formula can recognize the repeated work in Note 14's counterexample. On the tested 68,640-dial grid, it solved one seven-dial problem and checked 1,023 renamings. Matching cost more than it saved on the timed seven-dial examples. It helped on the larger twelve-dial source. The experiment identifies a tractable class and leaves P versus NP open.

## Try it in a browser

Open `LockLab-Loop.html` locally. Flip the bottom rule and select `0110`. The page reconstructs a 1,076-bit key and checks it against all 1,440 clauses. Save the complete formula and key if desired. The loop is an explanation using the layout before scrambling. The Python solver below gets only the scrambled clauses. The HTML is entirely offline.

## Run the solver

Inside `experiments/repetition` use Python 3.12 with assertions enabled. The solver and experiment scripts use only the standard library. These examples need no network connection.

```sh
python -B -S fold.py examples/grid-no.cnf --width
python -B -S fold.py examples/grid-no.cnf --no-cache
python -B -S fold.py examples/cycle-yes.cnf --key key.txt
python -B -S fold.py examples/cycle-no.cnf --trace trial.json
python -B -S check_trace.py examples/cycle-no.cnf trial.json
python -B -S fold.py examples/grid-yes.cnf --cap 6
```

| Example | Expected result |
| --- | --- |
| `grid-no.cnf` | UNSAT. Optimum group size 7. The 16 copies take 128 local assignment trials with reuse and 2,048 without it. |
| `cycle-yes.cnf` | SAT. Four equality relations around a loop. The solver verifies a full key in the scrambled variable order. |
| `cycle-no.cnf` | UNSAT. Three equalities and one disequality yield a contradiction despite locally feasible groups. The supplied `cycle-no.json` is also checkable. |
| `grid-yes.cnf --cap 6` | OUTSIDE. The same instance succeeds with `--cap 7`. |
| `outside.cnf --cap 6 --width` | OUTSIDE. All positive triples on nine dials have an all-ones key, yet the optimum structural limit is seven. |

`SAT` means a checked key exists. `UNSAT` means an exact projection and binary decision rule out every key. **OUTSIDE is a budget refusal.** Unlike the earlier Unified benchmark, this prototype has no general fallback. Capped runs plan before solving. A refusal may leave untested blocks, and its `largest` field describes only the partial plan. The earlier solver is unchanged.

For new inputs use normalized DIMACS with a `p cnf` header, positive dense variable IDs starting at 1, zero-terminated clauses of length at most three and distinct variable IDs per clause. Drop unused variables. Solver options include `--cap K`, `--width` for the exact structural optimum, `--no-cache`, `--no-contraction` to skip helper elimination, and `--trace PATH` for a full table log. Large caps can require exponential enumeration. The trace checker expects default contraction and a decided input. It verifies the decision, including fresh impossibility checks, and leaves timing and optimality to the separate audits.

## The guarantee

A pass through opposite-sign two-occurrence dials recovers the guard clauses. The planner then searches for connected groups that have at most two outside neighbors. Each group's feasible settings are summarized by at most four rows and its local witnesses are kept for reconstruction. A cache match must supply a signed bijection of all clauses. If this fails, the solver enumerates the local bits again. The solver uses no target assignment or source labels.

Write $\lambda$ for the smallest possible largest group in a successful plan, under the fixed projection and graph-fill rules. A greedy exchange argument gives an exact polynomial-time threshold test. Using the optimum plan,

$$
T(N)\le\mathrm{poly}(N)\cdot2^\lambda.
$$

The default cap is $\lfloor\log_2N\rfloor$, with $N$ equal to the canonical ASCII DIMACS bit length including the header and LF line endings. This is a bound on local private group sizes. All matching, output checks and discovery work still count. Large groups or nonbinary interactions can defeat the method. See the [proof of the three-dial obstruction](PROOFS.md#6-a-barrier-at-three-shared-variables).

## Reproduce the experiments

```sh
python -B -S replay.py
```

The portable replay regenerates 14 deterministic files in a temporary directory and checks their bytes, including example formulas and the negative trace. It also checks the original timing experiment's input digests and paired run design. To repeat the archived study, use the benchmark data in this checkout.

```sh
python -B -S replay.py --repo ../..
```

The full replay adds the 15th deterministic file. It verifies two SHA-256 input hashes recorded in `archive.py`. Once the data are available the replay uses no network. The complete archive contains 2,160 inputs, of which two 24-variable parity cases fit this cap. The 2,158 refusals are retained. A second width implementation checks every threshold outcome.

To regenerate one large input with the same seed used for the timed impossible seven-dial example, run

```sh
python -B -S -c "from pathlib import Path; from fixtures import pair, grid, scrambled; from cnf import dimacs; h=pair()[0]; Path('large.cnf').write_bytes(dimacs(*scrambled(*grid(16,lambda *_: h),151600)))"
python -B -S fold.py large.cnf
```

For a new timing run use

```sh
python -B -S timing.py --rounds 6
```

The script alternates the order of each pair, warms up each mode, and records every measured call in `rerun/timing.csv`. Each call starts with an empty cache. Measurements include input normalization, planning, table construction, matching, binary decision and any key reconstruction, excluding generation, file I/O and independent audit. The previously recorded times are machine-specific. Six paired rounds on each of four selected examples describe these specific runs. A broader sample would be needed to estimate typical SAT performance. The 12-dial source was selected from seeded random formulas for unsatisfiability and 60 distinct clauses. A solver allowed to stop after a partial contradiction might do less work than either version, which completes every summary.

## Guide to the files

| Source | Purpose |
| --- | --- |
| `fold.py` and `cnf.py` | Projection, table construction, key lifting, DIMACS and iterative 2-SAT adapted from Note 14 |
| `blocks.py` | Complete block finder and optimum threshold test, with a checked frequency-based fast path |
| `reuse.py` | Bounded proposals, exact signed formula comparison, witness transfer and direct enumeration |
| `fixtures.py` and `study.py` | Ground-truth sources, grids, deliberate collisions, signed scrambling and truth-table checks |
| `check_trace.py` and `audit_traces.py` | Separate verification by resolution, explicit assignments, signed maps and implication reachability |
| `audit_graph.py` and `archive.py` | Exhaustive small-graph checks and independent width computation by cut enumeration |
| `timing.py` and `replay.py` | New timings and deterministic reproduction |
| `audit_demo.py` | Optional Playwright test of the offline example, exports and responsive layouts |
| `paper.py` and `typeset.py` | Illustrated paper and font loader, adapted from the previous LockLab note |

| Data file | Contents |
| --- | --- |
| `prior.csv` | All 255 nonempty sign subsets on three variables plus two larger grids from Note 14, each scrambled |
| `mixed.csv` | All 16 single-cell masks, 16 cycles and 80 seeded three-by-three cases. A mask bit at index $2a+d$ marks the feasible corner. Ground truth exhausts the selectors after independently checking the small sources. |
| `growth.csv` | Five grid sizes, both answers, two signed scrambles and two cache settings. SHA-256 digests of the canonical input and returned keys allow replay. |
| `archive.csv` | All 2,160 original cases, labels, decisions, exact minimum block limits and the independent smallest-first move sizes |
| `graphs.csv` | For each vertex count, labeled graphs, legal moves, unordered move pairs and finder checks. The last column counts graph/cap combinations exhaustively explored through five vertices. |
| `tiny.json` and `traces.json` | Audit counts. The two modes of each tiny test count separately for SAT and UNSAT. The two test sets overlap other studies. |
| `timing.csv` | 48 raw measurements in nanoseconds, including host model and Python version |

In result tables `contracted` counts eliminated two-occurrence variables, `projected` is the number of remaining normalized clauses, `rows` counts boundary settings, `trivial` counts immediate answers, `queries` counts other requests, `fresh` counts fresh searches, `hits` counts verified matches, `rejected` counts failed candidate comparisons, `mapping_nodes` counts refinement states, and `local_trials` counts only complete private assignments enumerated. `forbidden` counts false table rows before deduplication. `residual` counts final binary or shorter clauses. A reused SAT witness can differ from the first witness found by enumeration.

## Optional rendering and browser checks

The PDF is already included. To rebuild, install ReportLab 4.4.10 and supply the static TrueType fonts listed in `typeset.py` under `fonts/` or set `PNP_FONTS` to their parent directory. The fonts are Lora, IBM Plex Sans, DM Mono and DejaVu Sans. The browser check requires Playwright and Chromium. Run these optional steps separately from the standard library experiments.

```sh
python -B paper.py
python -B audit_demo.py
```

The paper is written under `build/`. For a system Chromium installation use `python -B audit_demo.py --chromium /path/to/chromium`. The test checks all 256 combinations of four rules and four dial settings, all 16 successful key reconstructions, a downloaded model against the Python-generated clauses and eight viewport widths.
