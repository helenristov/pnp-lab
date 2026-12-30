# Running Boolean Lock Lab

[Research report](README.md) · [Unified-SCC and Native-SCC](#unified-scc-and-native-scc) · [unified-256](#unified-256) · [Solver benchmarks](benchmarks/) · [Notes 01–03](#try-the-shortcut) · [04](#where-the-shortcut-breaks) · [05](#run-hidden-links) · [06](#run-the-safe-choice-experiments) · [07](#run-the-follow-up) · [08](#run-one-safe-turn) · [09](#run-the-adaptive-repair) · [10](#run-compact-repairs) · [11](#run-the-130-missed-repairs) · [12](#run-the-depth-experiment) · [13](#locklab-unified) · [14–17](#notes-14-to-17) · [18–19](#notes-18-and-19) · [20–22](#notes-20-to-22) · [Your own input](#try-your-own-lock) · [Website](#run-the-interactive-lab-locally)

## Setup

Install Python 3.12 and open a terminal. All examples in this guide run from the repository root. The nineteen short demos and the saved lab checks use the Python standard library. Solving new inputs with Unified requires Linux or WSL and a C++17 compiler supporting 128-bit integers. Running the five external solvers requires the [benchmark dependencies](benchmarks/requirements.txt). If you already have the repository open, skip cloning.

```sh
git clone https://github.com/helenristov/pnp-lab.git
cd pnp-lab
python --version
python demo.py
```

Use `python3.12` on systems where `python` selects a different version, or `py -3.12` on Windows. Keep Python assertions enabled. On the command line, do not use `-O`. If you see `ModuleNotFoundError`, run the named script by its path as shown below. Several studies have modules with the same filename.

## Unified-SCC and Native-SCC

[Solver comparison](README.md#solver-guide) · [SCC examples and certificates](solvers/scc/) · [Paper 06](research-papers/06/)

For 2-SAT and certified 3-SAT, use the Python standard library. Both solvers check the original clauses. The first two examples exercise pure 2-SAT. The next two demonstrate direct coverage and logical implication on three-literal inputs.

```sh
python3 -BS solvers/scc/unified_scc.py solvers/scc/examples/forced.cnf
python3 -BS solvers/scc/native_scc.py solvers/scc/examples/connected-w7-k16.cnf --json
python3 -BS solvers/scc/unified_scc.py solvers/scc/examples/chain16-strict.cnf --decision-only
python3 -BS solvers/scc/native_scc.py solvers/scc/examples/implication.cnf --json
```

Use `--json` to inspect the method, binary clauses and numbered source rows. Use `--decision-only` to avoid a full assignment and require the SCC path. If certification fails, this option exits with an error. Rerun without it to allow fallback.

For the [optional C++ checker](solvers/scc/#optional-c-backend), use CPython 3.12 with development headers and `g++` on Linux. Build once per interpreter. Later runs automatically select the local extension if available. Use `--backend python` for a reference run or `--backend cpp` to require the extension.

```sh
python3 -BS solvers/scc/build_backend.py
python3 -BS solvers/scc/unified_scc.py solvers/scc/examples/chain16-strict.cnf --backend cpp --json
python3 -BS solvers/scc/native_scc.py solvers/scc/examples/implication.cnf --backend cpp --decision-only
python3 -BS solvers/scc/tests/verify_selection.py
python3 -BS solvers/scc/tests/verify_backend.py
```

Pure 2-SAT and inputs beyond the extension limits still pass through Python. [Compare Python and C++ timings](research-papers/06/CHECKS.md#7-compare-the-python-and-c-backends).

Uncertified formulas need the original C++17 build environment. The fallback accepts up to 128 variables for Unified and 256 for Native, with at most 100,000 clauses. See the [solver guide](solvers/scc/) for input requirements.

## unified-256

[Source, inputs and results](benchmarks/unified-256/) · [Scaling benchmark](README.md#2-solver-benchmark-results) · [Ranking equations](benchmarks/unified-256/#ranking-rule)

The solver accepts DIMACS with 1–256 variables and up to 100,000 clauses of at most three distinct variable IDs. The example below connects the first and last 64-bit words through seven parity equations. A trace should report `SAT` with a 256-bit key and zero search splits. Replace the example path with your own input to solve another lock. Use `--policy baseline` to apply the old search policy to the same input.

```sh
./benchmarks/unified-256/unified-256 benchmarks/unified-256/examples/cross256.cnf --trace
./benchmarks/unified-256/unified-256 benchmarks/unified-256/examples/impossible.cnf
python -B benchmarks/unified-256/tests.py
python -B benchmarks/unified-256/regression.py
python -B benchmarks/unified-256/certify.py
```

To audit the saved runs, run a ten-formula smoke test or reproduce the full study, start in the repository root. The commands below require Linux or WSL. Use a new output directory for each timing run.

```sh
python -m venv .venv
.venv/bin/python -m pip install -r benchmarks/unified-256/requirements.txt
.venv/bin/python -B benchmarks/unified-256/analyze.py
.venv/bin/python -B benchmarks/unified-256/run.py --out benchmarks/unified-256/smoke --smoke --rounds 1
.venv/bin/python -B benchmarks/unified-256/run.py --out benchmarks/unified-256/rerun --workers 9 --rounds 3
.venv/bin/python -B benchmarks/unified-256/analyze.py --out benchmarks/unified-256/rerun
.venv/bin/python -B benchmarks/unified-256/report.py --base benchmarks/unified-256/rerun --output benchmarks/unified-256/rerun/scorecard.html
```

The full benchmark uses the original SATLIB archives and checks their hashes. The stored build uses three rounds on each of 999 cases. The 75–125 variable inputs are only used for regression tests. See the [proof generation and verification steps](benchmarks/unified-256/#6-run-it) for an independent replay.

## LockLab Unified

[Note 13](research-notes/LockLab-Note-13.pdf) connects the [combined solver](benchmarks/unified/), its [controlled comparisons](benchmarks/unified/results/summary.csv) and the [mathematical bound](benchmarks/unified/bound.md). Start here for the five-dial demo and the recorded results from six configurations, 720 historical inputs and 34 stress cases.

```sh
python demo.py 13
python -B benchmarks/unified/check.py
```

Use a C++17 compiler with 128-bit integer support for the solver and full replay. No external SAT solver is needed. From the repository root on Linux or WSL, run

```sh
python -B benchmarks/unified/locklab.py benchmarks/unified/examples/mixed.cnf --trace
python -B benchmarks/unified/locklab.py benchmarks/unified/examples/mixed.cnf --mode restart --trace
python -B benchmarks/unified/check.py --replay
```

The first command returns the key `101101001`. The last command builds the engine in a temporary directory, runs 5,262 truth-table checks, tests substitution on 600 more small formulas and replays the history and stress logs. The [stress experiment](benchmarks/unified/bounds.py) runs separately from the timed solver.

## Notes 14 to 17

Four separate experiments follow the complete Unified solver. **For mathematics**, read the assumptions and counterexamples in [rank](experiments/choices/PROOFS.md), [block size](experiments/repetition/PROOFS.md), [interface width](experiments/interfaces/PROOFS.md) and [resolution proofs](experiments/safe-moves/PROOFS.md). **For solver engineering**, start with [precision and coverage](experiments/combined/), [performance of the pilot](benchmarks/reuse/) and [fresh inputs](experiments/safe-moves/data/sizes.csv).

| Quick example | Check |
| --- | --- |
| `python -B demo.py 14` | A low-rank lock, its impossible counterpart at a smaller size and a grid outside the chosen cap |
| `python -B demo.py 15` | An impossible 1,076-dial grid takes 128 local trials with reuse and 2,048 without |
| `python -B demo.py 16` | Compare two verified reductions from 84 to 21 variables with a rejected rewrite |
| `python -B demo.py 17` | Verify the tree, 50 working keys and every first replacement on the 128-dial example |

To recompute Unified’s precision for each of the five rounds and count the distinct decisions across the newer methods, run the following from this checkout. The checker joins by benchmark ID, verifies input hashes and SAT keys, and compares four tables with the tracked results.

```sh
python -B experiments/combined/check.py
```

A full rerun of the new studies takes several minutes and uses Python 3.12 plus a C++17 compiler with 128-bit support on Linux or WSL. The command below also checks the 27,320 saved calls in the head-to-head comparison and tests fallback behavior. It does not repeat wall-clock measurements.

```sh
python -B experiments/combined/check.py --full --jobs 4
```

To rerun an individual study, use one of these commands. The checkout already contains the required pinned data and reference solver.

```sh
python -B experiments/choices/replay.py --repo .
python -B experiments/repetition/replay.py --repo .
python -B experiments/interfaces/replay.py
python -B experiments/safe-moves/replay.py --jobs 4
python -B benchmarks/reuse/audit.py --repo . --data benchmarks/reuse/results
```

To compare the proof-limited solver with Unified on the same 128-dial input, use

```sh
python -B experiments/safe-moves/solve.py experiments/safe-moves/examples/lock128.cnf --also-parity
python -B benchmarks/unified/locklab.py experiments/safe-moves/examples/lock128.cnf
```

Both limited attempts report `OPEN` on this input. Unified returns `SAT` and a checked key. The diagnostic proof and key set are excluded from those solver inputs.

The two offline demonstrations work without a server. Download [the loop](https://raw.githubusercontent.com/helenristov/pnp-lab/main/experiments/repetition/LockLab-Loop.html) and [the 128-dial example](https://raw.githubusercontent.com/helenristov/pnp-lab/main/experiments/safe-moves/LockLab-121.html) and open the HTML files in a browser. Optional browser tests require Python Playwright and Chromium.

```sh
python -B experiments/repetition/audit_demo.py --chromium /path/to/chromium
CHROMIUM=/path/to/chromium python -B experiments/safe-moves/test_demo.py
```

## Notes 18 and 19

Run the two new demonstrations from the repository root with the Python standard library. The third command checks file hashes, cross-study inputs, answer counts, budgets and the featured cases.

```sh
python -B demo.py 18
python -B demo.py 19
python -B experiments/check_frontier.py
```

[Note 18](experiments/exception-choices/) checks 128 settings of seven free dials against all 545 clauses and finds 50 keys. [Note 19](experiments/overlapping/) holds the parity equations fixed while changing individual literal signs. The checked key counts are 16, 12 and zero. The algebraic decoder says OPEN on the third formula. A full proof tree establishes that it is impossible. To export the inputs, pass a new folder name to `python -B experiments/overlapping/demo.py three-locks`.

For a full replay, use Linux or WSL, Python 3.12 and a C++17 compiler supporting unsigned 128-bit arithmetic. The following command rebuilds in temporary directories, checks proofs and compares the regenerated data. No external SAT packages are required.

```sh
python -B experiments/check_frontier.py --full --jobs 4
```

To run just one study, use its own replay command.

```sh
python -B experiments/exception-choices/replay.py --full --repo . --jobs 4
python -B experiments/overlapping/replay.py 4
```

Expect 19 matching output files from Note 18 and 27 from Note 19. Compressed outputs are compared after decompression. The timing summary uses the original timing logs. To collect new discovery timings separately, run `python -B experiments/overlapping/timing.py experiments/overlapping/rerun 2`. This times discovery in the research code, separately from the ten-solver benchmark.

## Notes 20 to 22

The root `demo.py` and `verify.py` cover Notes 1–19. The three later studies each include a separate checker and a complete replay. The [study index](research-notes/README.md#all-studies) links to the papers, original packages, offline proof pages and code. The checkout already contains the extracted files.

### Run small examples

These use the Python 3.12 standard library. Keep assertions enabled. Run each command from the repository root.

```sh
(cd experiments/concealed && python -B mini.py)
(cd experiments/reductions && python -B replay.py --quick)
(cd experiments/reductions && python -B method.py results/bridge/old-cycle-27.nae)
(cd experiments/screening && python -B replay.py --quick)
(cd experiments/screening && python -B cube.py old/weave-32.nae)
(cd experiments/screening && python -B solve.py results/earlier-miss.nae)
(cd experiments/screening && python -B solve.py results/no-support.nae)
```

- [Note 20](experiments/concealed/) checks the 1,074 common clauses and four completions. The free, equal, opposite and conflicting cases have 4, 2, 2 and 0 keys.
- [Note 21](experiments/reductions/) tests eight saved group cases. The 27-group ring has exactly 648 keys. A `.nae` file starts with the number of groups and number of triples. Each following line gives three distinct zero-based IDs. Every triple needs a 0 and a 1. Zero is a group ID, so omit DIMACS terminators.
- [Note 22](experiments/screening/) checks 1,200 tiny substitutions and the 960 free groups. The final examples yield `SAT` and `OPEN`. The second has a key the procedure misses. To check the interactive HTML with Node.js, run `(cd experiments/screening && node test-demo.cjs)`.

### Run the full studies

Follow the Linux or WSL setup and replay commands for [Note 20](experiments/concealed/README.md), [Note 21](experiments/reductions/README.md) and [Note 22](experiments/screening/README.md). All three ship the same NumPy pin. The large signed inputs take several minutes to regenerate and require space for millions of clauses in memory. The scripts compare decompressed gzip contents.

| Study | Smaller run | Full replay checks |
| --- | --- | --- |
| 20 | `(cd experiments/concealed && python -B demo.py residual-cycle-27)` checks one saved example. | 77 outputs including regenerated proofs. Use `replay.py 1` to reduce peak memory. |
| 21 | `(cd experiments/reductions && python -B replay.py --groups)` skips the full signed examples. | 63 outputs including the signed inputs’ group maps and checked keys. |
| 22 | `(cd experiments/screening && python -B replay.py --quick)` checks saved examples and finite cases. | 26 outputs including the walk, disjoint triples, stored witnesses and expansion to the original 248,832 dials. |

## Solver benchmark

For the current [unified-256 comparison](#unified-256), see the instructions above.

**Earlier ten-way comparison.** Use Python 3.12 on Linux. The first command verifies the original 108,000 timed calls and reproduces the tables and scorecard in a temporary directory. The second prints the ranking with and without the 40 impossible parity instances. No solver packages are required to verify the data.

```sh
python -B benchmarks/compare_unified.py
python -B benchmarks/unified/competition/sensitivity.py
```

For a fresh timed run, follow the [ten-way instructions](benchmarks/unified/competition/). To verify both new timed studies and the historical replay together, use `python -B benchmarks/unified/check.py --all-logs`.

**Earlier nine-way comparison**

Run `python -B benchmarks/verify.py` to check all 97,200 recorded calls and regenerate the tables and scorecard in a temporary directory. [LockLab: Parity + Direct](benchmarks/) appears as `xor-direct` in the CSV files. The [benchmark instructions](benchmarks/#run-the-benchmark) cover both a ten-problem test and the full comparison on Linux.

## Three ways to run the work

**1. Run the examples.** Call `python demo.py` for Notes 1–19 or pass a single number in that range. [Notes 20–22](#notes-20-to-22) have separate checks. The [newer examples](#notes-14-to-17) also run with the standard library.

```sh
python demo.py 4
python demo.py 7
python demo.py 8
python demo.py 9
python demo.py 10
python demo.py 11
python demo.py 12
python demo.py 13
```

The first demonstrates why a group of five succeeds where four fail. The second contrasts a 64-dial success with a five-dial stall. The third finds an 18-dial move and verifies the fixed 27-dial rule. The fourth discovers an adaptive 27-dial rule and recognizes a 101-dial construction. Notes 10 and 11 show how the four-dial obstruction can be repaired and prove two turns missed by the earlier search. Note 12 compares three proofs of the same turn on 50 dials. `SAT` means a verified key, `UNSAT` means no key exists, and `UNKNOWN` means the method could not decide.

**2. Check the records for Notes 1–19.** This checks the saved data without rerunning the expensive searches. It also exercises small formulas with known answers, replays proofs, matches the original inputs across studies, and verifies the keys.

```sh
python verify.py
```

Expected final line is `Saved results checked for all nineteen studies.`

**3. Regenerate the results.** Pick one of the next two commands. Both use temporary directories. They compare 35 files from Notes 01–06, nine from Note 07, either 26 or 28 from Note 08 and its supplement, 11 from Note 09, 11 from Note 10, 12 from Note 11 and 13 from Note 12 with the published data. They allow for platform line endings. This includes exact searches that can take exponential time.

On Linux or WSL with `c++` supporting C++17, use the accelerated option. It also compiles and checks both exhaustive C++ audits of the 27-dial example.

```sh
python verify.py --full --native
```

For a portable run with no compiler, use the Python option. This can be substantially slower.

```sh
python verify.py --full
```

For Notes 18–19 both modes check the cross-study results and hashes. Native mode also regenerates the covers and certificates. For Notes 14–17 both modes verify the combined CSVs. Native mode also replays those studies and the reuse pilot. For Note 13 both modes verify the saved records. Native mode also repeats deterministic history and stress tests. The following file totals count Notes 01–12. Python alone ends with `All 117 regenerated result files match.` The native run ends with `All 119 regenerated result files match.` For selected earlier studies, see [Note 10](#run-compact-repairs), [Note 11](#run-the-130-missed-repairs), [Note 12](#run-the-depth-experiment) and [Note 13](#locklab-unified). The [method notes](experiments/README.md) give sample sizes, seeds and limitations. The [PDF build](research-notes/source/) is separate.

## Try the shortcut

**Notes 01 and 02.** Compare the two 12-dial inputs and raise the algebraic degree limit on the harder one.

```sh
python experiments/algebraic/orientation.py --dimacs experiments/algebraic/results/lab.cnf -k 3
python experiments/algebraic/orientation.py --dimacs experiments/algebraic/results/twin.cnf -k 3
python experiments/algebraic/algebraic_lock.py experiments/algebraic/results/twin.cnf -d 3
python experiments/algebraic/algebraic_lock.py experiments/algebraic/results/twin.cnf -d 4
```

The local solver recovers `010110101101` on the demo and returns `UNKNOWN` on the twin. Degree three also stalls on the twin. Degree four recovers the same key and the mask `101001010010`.

**Note 03.** Try a three-dial test on two locks that differ by one sign.

```sh
python experiments/safe-dial/probe.py experiments/safe-dial/instances/S.cnf --panel 1 2 5 --strict
python experiments/safe-dial/probe.py experiments/safe-dial/instances/U.cnf --panel 1 2 5 --strict
```

[Lock S](experiments/safe-dial/instances/S.cnf) and [lock U](experiments/safe-dial/instances/U.cnf) differ in clause 3. Each command tests all eight settings of **dials 1, 2 and 5**. Each row represents 268,435,456 possible completions.

- **S** has one surviving row, `010`. It means dial 1 is 0, dial 2 is 1 and dial 5 is 0. Algebra forces the remaining 28 bits, giving `0110000011001111000010111001101`.
- **U** has a contradiction in every row, so no key exists.

Finding those three positions also took work. The strict search tried the empty set, all 31 single dials, all 465 pairs and three triples before it found this group. The [saved trace](experiments/safe-dial/results/examples.json) distinguishes that search from the automatic solver.

## Where the shortcut breaks

**Note 04.** Compare limits of four and five dials on the 28-dial puzzle.

```sh
python experiments/safe-groups/safe_groups.py experiments/safe-groups/instances/blocks28.cnf --cap 4
python experiments/safe-groups/safe_groups.py experiments/safe-groups/instances/blocks28.cnf --cap 5
```

The first run leaves all 76 clauses unresolved. The second finds `01000` on dials 5–9 and finishes in six moves. [Download the interactive walkthrough](https://raw.githubusercontent.com/helenristov/pnp-lab/main/experiments/safe-groups/Five-Dials.html) and open the saved HTML file in a browser. You can also open [the local walkthrough](http://127.0.0.1:8000/experiments/safe-groups/Five-Dials.html) using the server below. The search uses only the rules. Separate counts show how many complete keys survive each choice.

| Dials 5–9 | First block | Valid keys left | What happens to dial 10? |
| --- | --- | ---: | --- |
| `01000` | 18 of 18 rules settled | 7,546 | Either value works in the block. |
| `01010` | 17 of 18 rules settled | 3,773 | Dial 10 must be 1. |

Flip dial 8 from 0 to 1. In the rule `NOT x6 OR NOT x8 OR x10`, the first two alternatives now fail. This choice still preserves thousands of keys, but the group can no longer settle that last rule by itself. In **Trace the search**, a fresh search on all 76 rules stalls with a group limit of four and succeeds with five. [View the saved counts and moves](experiments/safe-groups/results/threshold.json).

**Try a ring with only two keys.** On the [six-dial ring](experiments/safe-groups/instances/equal6.cnf), each 1 requires the next dial to read 1, including the link from dial 6 back to dial 1. Only `000000` and `111111` work. A chosen 1 forces the pattern forward. A chosen 0 forces it backward. Every fixed group that settles all its own rules must reach all six dials.

```sh
python experiments/safe-groups/solve.py experiments/safe-groups/instances/equal6.cnf --cap 5
python experiments/safe-groups/solve.py experiments/safe-groups/instances/equal6.cnf --cap 6
```

The first run returns `UNKNOWN`. The second returns `SAT` with `000000`. [The saved control](experiments/safe-groups/results/controls.json) includes both runs and both valid keys. The next example solves the same ring by recognizing equalities.

## Run Hidden Links

**Note 05.** Find the 15 equalities on the ring, then replay the saved deductions in the three large examples using the independent checker.

```sh
python experiments/hidden-links/links.py experiments/hidden-links/instances/equal6.cnf --proof
python experiments/hidden-links/replay.py
```

The first command returns `SAT`, a verified key of `000000` and one group containing all six dials. The second checks 4,993 deductions against the original clauses and verifies both keys of the 255-dial example.

**Run the solver directly from Python.** Run this block in a fresh Python session from the repository root. It reads the clauses of the 1,152-dial lock without using the planted groups or a saved answer. The temporary accelerator used by the full check disappears when the check finishes. For this standalone example, you can first build the optional executable on Linux, macOS or WSL.

```sh
c++ -std=c++17 -O3 experiments/hidden-links/sweep.cpp -o experiments/hidden-links/sweep
```

```python
from pathlib import Path
import sys

lab = Path("experiments/hidden-links").resolve()
sys.path.insert(0, str(lab))
from links import read, solve, verified

n, clauses = read(lab / "instances" / "shuffled1152.cnf")
result = solve(n, clauses)
assert result["status"] == "SAT"
assert verified(clauses, result["key"])
print(n, len(clauses), len(result["groups"]), result["pairs"])
```

Expected output is `1152 11520 24 27072`. Each of the 24 groups of 48 contributes 1,128 pairs. A negative dial number in a group means its bit is reversed.

**Check the random sample.** This second Python block summarizes the [saved trials](experiments/hidden-links/results/trials.csv). The full check regenerates them from the fixed seeds.

```python
import csv
from collections import Counter

with open("experiments/hidden-links/results/trials.csv", newline="") as source:
    trials = list(csv.DictReader(source))

for rows in (trials, [row for row in trials if row["n"] == "64"]):
    totals = Counter(row["split_status"] for row in rows)
    found = sum(int(row["split_pairs"]) for row in rows)
    actual = sum(int(row["true_pairs"]) for row in rows)
    print(len(rows), totals["SAT"], totals["UNSAT"], totals["UNKNOWN"], found, actual)
```

| Formulas | SAT | UNSAT | UNKNOWN | Pairs found | Actual pairs |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1,500 | 999 | 251 | 250 | 4,682 | 9,826 |
| 100 at 64 dials | 1 | 0 | 99 | 0 | 2,229 |

A pair counts when both dials vary across working keys but their XOR stays constant. The [audit](experiments/hidden-links/audit.py) excludes fixed dials and impossible formulas from the pair counts.

## Run the safe choice experiments

**Note 06.** Run these commands from the repository root. The first two try the same eight-dial lock without and with the repair step.

```sh
python experiments/branch-repair/solver.py experiments/branch-repair/examples/ring6.cnf --mode control
python experiments/branch-repair/solver.py experiments/branch-repair/examples/ring6.cnf
python experiments/branch-repair/solver.py experiments/branch-repair/examples/case24-100.cnf
python experiments/branch-repair/solver.py experiments/branch-repair/examples/three.cnf
```

The control stalls. The next two runs return `00000001` and `101001010000000110000100`. The last run returns `UNKNOWN` on the three-dial counterexample. For the seven configurations, sample selection and exact audit, see the [Note 06 instructions](experiments/branch-repair/README.md#reproduce-the-comparisons). Those individual scripts regenerate local files. The full check above uses a temporary directory.

## Run the follow-up

Use the [ledger](experiments/proof-gaps/results/ledger.csv) to choose a case. Its ID contains the sample, dial count and original row number. `selected-64-65` means row 65 of the earlier 64-dial sample. The new study resumes the earlier commitments, shown as `prior_steps` in the output. This example happens to have none.

```sh
python experiments/proof-gaps/solve.py --case selected-64-65
python experiments/proof-gaps/solve.py --case selected-64-65 --direct
python experiments/proof-gaps/solve.py --case fresh-64-19
```

| Case and method | Status | What to check |
| --- | --- | --- |
| Earlier 65, repairs then pairs | `SAT` | Commits `[11]`, `[-42]`, `[59]`. Trial 3,194 uses `[-17, 21]`. Total of 5,139 P2 calls. |
| Earlier 65, direct search | `SAT` | A different 64-bit key passes all 256 clauses. Total of 14 P2 calls. |
| Later 19, repairs then pairs | `UNSAT` | The repair stage proves a contradiction. The pair stage runs zero trials. |

A positive number turns a dial on, a negative number turns it off. Keys read from dial 1 on the left. Import `key` and `direct_key` as text in spreadsheets to avoid losing leading zeros or precision.

Check the two sets of keys, replay the lock 65 proof and run the counterexample family.

```sh
python experiments/proof-gaps/verify_keys.py
python experiments/proof-gaps/demonstrate.py
python experiments/proof-gaps/family.py
```

To reproduce only Note 07 from the recorded inputs, use the next command. Add `--native` on Linux or WSL with a C++17 compiler to accelerate it. Expected final line is `All 9 result files match.`

```sh
python experiments/proof-gaps/reproduce.py --workers 4
```

The [study guide](experiments/proof-gaps/) maps the fields in the JSON Lines logs to the algorithms. The [41-key table](experiments/proof-gaps/results/41-Lock-Keys.csv) is a subset of the [120-row ledger](experiments/proof-gaps/results/ledger.csv). The solver does not read either table.

## Run One Safe Turn

These commands run from the repository root. Keep assertions enabled. [Read the paper](research-notes/LockLab-Note-08.pdf) or [browse the results](experiments/conditional-repairs/final/).

| Goal | Command | Expected result |
| --- | --- | --- |
| Discover a turn and verify a second one | `python demo.py 8` | The 18-dial key count falls from 92 to 60. All eight rows pass on 27 dials. |
| Check only the supplied three-guard table | `python experiments/conditional-repairs/verify27.py` | 188 contradictions and rejection of a damaged row |
| Compare saved totals and verify original keys and impossibilities | `python experiments/conditional-repairs/check.py` | 208 verified keys and 12 impossibilities across the two samples |
| Audit the minimum on 27 dials without a compiler | `python experiments/conditional-repairs/audit_masks.py` | Zero successes for 0, 1 and 2 readings. The table above supplies a working three-reading certificate. |
| Replay the 39-case partial repair comparison | `python experiments/conditional-repairs/partial.py --native --workers 4` | 164 and 70 certified trials across the two subsets. Omit `--native` without Linux and C++17. |
| Regenerate Python results | `python experiments/conditional-repairs/reproduce.py` | 26 files match |
| Include all guard-set sizes on Linux or WSL with C++17 | `python experiments/conditional-repairs/reproduce.py --native` | 28 files match |

The two reproduction commands use a temporary directory and default to four workers. Use `--workers 1` for one worker. A pure Python replay can take considerably longer. For individual programs and the two C++ implementations, follow the [Note 08 instructions](experiments/conditional-repairs/README.md).

The key-retention experiment reuses Note 07 from its recorded starting points. It also generates a separate sample of 100 formulas using seed 321947. Note 07’s original solver remains available to reproduce the earlier behavior. The [15 web tests](tests/) check the interactive lab’s JavaScript separately from these Python experiments.

## Run the adaptive repair

**Note 09.** The first two commands take the same 27-dial lock as Note 08. The adaptive search uses a different second question depending on the first answer.

| Goal | Run from the repository root | Expected result |
| --- | --- | --- |
| Show the rule and audit both grids | `python demo.py 9` | Read dial 1, then 21 or 27. Dial 18 on keeps 864 of 1,221 keys. |
| Inspect the four sets of flips | `python experiments/safe-turns/discover.py` | A tree with 113 affected clause checks |
| Recognize a 101-dial construction | `python experiments/safe-turns/safe_turn.py --blocks 20` | 40 inputs and 20 output equations |
| Regenerate all Note 09 results | `python experiments/safe-turns/check.py` | Five JSON records and six CNF files match |

The full Note 09 check uses only Python. [Study guide](experiments/safe-turns/) · [Paper](research-notes/LockLab-Note-09.pdf) · [Self-contained ZIP](downloads/Safe-Turn-Experiments.zip)

## Run compact repairs

**Note 10.** Try the four-dial example. The two keys `1011` and `1101` both become `0001`. Key `1110` becomes `0110`. Then try the construction with a known zero key, replay the checks or regenerate the study.

```sh
python demo.py 10
python experiments/compact-repairs/stretch.py
python experiments/compact-repairs/check.py
python experiments/compact-repairs/check.py --full
```

The full run compares 11 result files, including the original 300-formula survey. Two independent enumerators count 7,678,499 working keys. The search is run separately before this audit. The 130 cases missed by the depth-eight method are the starting point for Note 11.

[Study guide](experiments/compact-repairs/) · [Paper](research-notes/LockLab-Note-10.pdf) · [Mathematical supplement](experiments/compact-repairs/supplement.md) · [Standalone ZIP](downloads/Compact-Repair-Experiments.zip)

## Run the 130 missed repairs

**Note 11.** Compare the original and revised procedures on the first lock. Try the example with no forced dials, then examine a new case that exceeded the fixed depth limit.

```sh
python demo.py 11
python experiments/one-dial/example.py prior-001 --mode local --cap 8
python experiments/one-dial/example.py prior-001 --mode global --cap 8
python experiments/one-dial/example.py additional-027 --target -57
python experiments/one-dial/example.py holdout-090 --target 54 --cap 9
python experiments/one-dial/example.py holdout-090 --target 54 --cap 11
```

The final two commands test the same setting. The first is inconclusive, and the second proves the turn. The target and the depth-eleven run were chosen after the audit. This case remains one of the five misses in the fresh evaluation. A positive target means set the dial to 1. A negative target means set it to 0.

```sh
python experiments/one-dial/check.py
python experiments/one-dial/controls.py
python experiments/one-dial/check.py --full --workers 4
```

The quick check replays proof trees, validates witness keys and rebuilds three tables. The controls check all 500 first answers in the order that tries the fewest threatened clauses first, then test three deliberately damaged records. The full run regenerates all 12 data files in a temporary folder. Allow several minutes. Use fewer workers to reduce parallelism.

[Study guide](experiments/one-dial/) · [Paper](research-notes/LockLab-Note-11.pdf) · [130-case CSV](experiments/one-dial/data/missed-130.csv) · [Evaluation plan](experiments/one-dial/protocol.md) · [Standalone ZIP](downloads/One-Dial-Experiments.zip)

## Run the depth experiment

**Note 12.** Compare three proofs on a 50-dial lock. These commands run from the repository root using Python 3.12 and its standard library.

```sh
python demo.py 12
python experiments/depth/separator.py experiments/depth/data/chain50.cnf --target 1 --cap 4
python experiments/depth/separator.py experiments/depth/data/chain50.cnf --target 1 --cap 5
python experiments/depth/parity_proof.py experiments/depth/data/shuffled50.cnf
```

The first command verifies the 131,071-node proof, the 63-node proof and a sum of 32 equations. The two capped searches return `UNKNOWN` at four splits and certify the turn at five. The last command receives no target and certifies both settings for dial 12 in the shuffled example.

```sh
python experiments/depth/check.py
python experiments/depth/check.py --rerun --workers 4
```

The first check regenerates the constructed examples, tests damaged proofs and replays the saved evidence. The second regenerates all 13 result files in a temporary folder, including the 105 full comparisons and the fresh audit. Allow several minutes. Reduce the worker count if needed. Both end with `All checks passed.` The [experiment guide](experiments/depth/) explains the [case table](experiments/depth/data/comparison.csv), the [higher-cap comparison](experiments/depth/data/extra.csv) and the [independent verifier](experiments/depth/baseline/verify.py). The [standalone ZIP](downloads/Depth-Experiments.zip) includes the original paper and experiment scripts with separate instructions.

## Try your own lock

Use [five.cnf](experiments/proof-gaps/examples/five.cnf) as a template. The header specifies five dials and four clauses. A positive literal needs a one, a negative literal needs a zero, and the final zero ends each clause. On each of the two triples at least one bit must be on and one must be off.

```text
p cnf 5 4
1 2 3 0
-1 -2 -3 0
3 4 5 0
-3 -4 -5 0
```

```sh
python experiments/proof-gaps/solve.py --cnf experiments/proof-gaps/examples/five.cnf
python experiments/proof-gaps/solve.py --cnf experiments/proof-gaps/examples/five.cnf --direct
```

The first method returns `UNKNOWN` after 40 pair trials. The second returns `SAT` with `01001`. To solve your own file, replace the path after `--cnf`. This implementation accepts up to 64 dials and up to three distinct variables per clause. Direct search is complete within that input format and can take exponential time.

## Run the interactive lab locally

To run the [website source](site/) locally, start a server **from the repository root** so the PDF links resolve.

```sh
python -m http.server 8000 --bind 127.0.0.1
```

Open the [12-dial demo](http://127.0.0.1:8000/site/), the [five-dial walkthrough](http://127.0.0.1:8000/experiments/safe-groups/Five-Dials.html) or the [Hidden Links proof](http://127.0.0.1:8000/experiments/hidden-links/Follow-the-Link.html). The research solvers run in Python. In a second terminal at the repository root, test the lab and the five-dial walkthrough with Node.js 24 and Python 3.12.

```sh
node --test
python experiments/safe-groups/check_walkthrough.py
```
