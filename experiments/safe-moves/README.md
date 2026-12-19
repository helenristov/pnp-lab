# Boolean Lock Lab · A key before a safe turn

**Mathematics and solver improvements** · [Combined evidence](../combined/) · [All 19 papers](../../README.md#4-research-papers-by-focus-area) · [Run from the repository root](../../RUNNING.md#notes-14-to-17)

Research note 17 · 15 December 2026 · Draft for review

[Illustrated paper](../../research-notes/LockLab-Note-17.pdf) · [Try the 128-dial lock](LockLab-121.html) · [Full mathematical arguments and references](PROOFS.md) · [Archive results](data/summary.csv) · [Scale results](data/sizes.csv)

**There were 15,637 safe first replacements and the short proof test found zero.** That happened on a single 128-dial formula with exactly 50 keys. All of them agree on 121 dials. An independent search plus enumeration established that fact after the solver stopped. The distinction between a safe move and an efficiently discoverable proof of that move is the central result of the experiment.

The mathematical appendix proposes a related separation. On one family of strict 3-SAT formulas, Gaussian elimination finds a unique key in polynomial time while ordinary resolution needs exponential length to certify any first substitution on 1 through $\lfloor n/8\rfloor$ dials under the stated rules. A different family of impossible locks blocks every substitution size under those rules. These are restricted claims for review. P versus NP remains open.

## Start with the lock

Open `LockLab-121.html` locally. Everything runs offline. The 121 fixed values are supplied. The other seven dials control 128 settings. Click any cell or change a dial. Expand the proof section to check the four witness keys, replay the proof tree or export the original DIMACS formula.

In “Would this turn be safe for every key?” try dial 31 set to zero, then to one. One setting leaves all 50 outputs valid. The other breaks 30. Different starting keys can end at the same key. We count starting keys whose images pass, not distinct outputs. Then try either setting for dial 63. Both work on all 50 keys.

Each of 128 targets has 2 constant replacements and 254 signed copies of other dials. Of the 32,768 maps, 14,641 already hold on every key and another 996 change at least one key without breaking any. The other 17,131 fail on at least one key. [Every replacement](data/moves.csv) and [every setting](data/settings.csv) are included. A count of zero in the `legal` field of `data/spot.json` means no map passed the specified **proof test**. That audit uses no keys.

## Run the code

Open a terminal in `experiments/safe-moves`. The computations run offline with Python 3.12, the standard library and a C++17 compiler supporting 128-bit integers and shared objects. Tested on Linux with Python 3.12.16 and GCC 14.2. Set `CXX` to select the compiler. Keep Python assertions enabled. No packages are needed for the solver or experiments.

```sh
python -B replay.py --quick
python -B solve.py examples/sat.cnf --proof my-sat.json
python -B verify.py examples/sat.cnf my-sat.json
python -B solve.py examples/unsat.cnf
python -B solve.py examples/lock128.cnf --also-parity
python -B replay.py --jobs 6
```

The new proof path must be unused. The three example outcomes are SAT, UNSAT and OPEN. The last result is deliberate. OPEN means unresolved under the budget. For a separate complete result on the example run the stock solver.

```sh
python -B ../../benchmarks/unified/locklab.py examples/lock128.cnf --mode unified
```

Use dense, positive, one-based variable names with distinct variables per clause, width at most three and zero-terminated DIMACS clauses. `solve.py` compiles into a temporary directory. The partial algorithm takes `--stage 0` through `--stage 4`. Optional `--also-parity` separately tries a verified parity key. Neither experimental component replaces Unified. Unified in this snapshot supports up to 128 variables.

The quick replay checks all 256 subsets of the eight strict clauses on three variables and 750 other small formulas. It checks the projection identity by truth tables after 2,202 steps, rejects three damaged proofs, tests 756 small parity systems against exhaustive distance calculations and reproduces the interactive file. The full replay also regenerates all 32 result, example and demo files in a temporary folder, compares their contents to the included copies, and checks SHA-256 pins for the reference files. For gzip logs it compares decompressed content. Compiling and running the full replay takes several minutes on this machine. Worker count affects scheduling only.

Optional checks and rendering use additional packages.

* `python -B test_demo.py` needs Playwright and Chromium. Set `CHROMIUM` to a local executable if needed. It checks all 128 settings, every replacement score, the proof, the controls, five viewport widths and the exported file.
* `python -B paper.py` rebuilds the report under `build/` with ReportLab. See `typeset.py` for the Lora, IBM Plex Sans, DM Mono and DejaVu Sans font names. Set `PNP_FONTS` to a directory of those fonts if needed.

## What the experiments test

The [archived benchmarks and Unified](https://github.com/helenristov/pnp-lab/tree/a0ae5e7474a4bf48d20ac6577c2b7d2af68aa306/benchmarks) are pinned under [benchmarks](../../benchmarks/). This snapshot reuses the grouped SATLIB UF50-218 and UUF50-218 formulas, parity and mixed tests, and labels already in Lock Lab. [classification.csv](../interfaces/data/classification.csv) contains the prior Note 16 verdicts. The minimum-degree table routines and scalar checker come from that study. Its historical counts are imported rather than recomputed. The present run rechecks every fresh Unified result. Only clause data go into the experimental C++ solvers. This is a development benchmark with repeated use of the archive.

| Procedure | Archive, 2,160 | Previous 2,068 exclusions | Fresh, 280 at 32–128 |
|---|---:|---:|---:|
| Note 16 including alternative orders and exact diagnostic | 92 | 0 | — |
| Stage 4 direct, no table pass | 1,767 | 1,757 | 74 |
| Stage 4 plus capped greedy tables | 2,065 | 1,979 | 88 |
| Separate parity key test with up to two row corrections | 40 | 0 | 0 |
| Unified | 2,160 | 2,068 | 280 |

These columns overlap. The single greedy order missed six parity fits from the earlier study. Of the 1,979 new decisions, 969 were SAT and 1,010 were UNSAT. Of the 95 undecided archive cases, 52 were SATLIB, 37 mixed and six parity. The parity key test independently filled three of the six parity gaps. This measures coverage. There is no matched runtime claim.

### Rewrites and bounded tables

For a dial x and expression b in {0, 1, y, ¬y}, form $G=F[x\gets b]$. Check every changed, nontrivial image clause D by falsifying D and proving a contradiction. The resulting implication $F\Rightarrow G$ and automatic lift $G\Rightarrow\exists x\,F$ give exact projection. Save each replacement for reverse reconstruction. Safe moves can preserve extendibility even when some original keys change.

Start each iteration with unit propagation. Then try in order constants at depth zero, signed copies at depth zero, constants with one split, signed copies with one split, constants with two splits. Stage j enables the first j+1 classes. At a split try each free pivot, requiring both branches to fail recursively. At depth zero only propagation is used. A different pivot can work on each branch. Use increasing occurrence count, then dial ID for targets. Try 1 before 0 and positive before negative at each source. Accept the first certified move, rebuild and repeat. Returning OPEN leaves all other reasoning available.

If stuck, try the minimum-degree elimination order with fill. All outgoing neighbor counts must be at most $\lfloor\log_2 N\rfloor$ for N equal to the original normalized DIMACS length in bits. Only then compute the exact tables, recover a key or prove a contradiction. A failed order does not exclude other orders. A table of width k has $2^k$ outgoing entries.

`rewrite.cpp` generates JSON witnesses. Each step contains `[target, expression, depth, prior live count, prior clause count, preorder]`. Expressions ±(n+1) mean true or false. Other signed integers denote copies. Positive preorder nodes split on that variable, true branch first. A zero is a unit contradiction. At depth zero the checker recomputes the contradiction directly. `verify.py` checks the steps independently, validates the lifted key and regenerates the deterministic table proof. The scalar checker processes every table in the strongest run. The proofs certify accepted moves. The special second implementation `spotcheck.cpp` also checks every rejected first move on the featured example.

### Fresh instances, exact fixed values and search budgets

`growth.py` samples 40 inputs per size at 32, 50, 64, 80, 96, 112 and 128 variables. For index i from 0 through 39 use Python Random with seed $17000000+100n+i$. There are $\lfloor4.26n+0.5\rfloor$ clauses with three distinct uniform indices and independent signs. Sample rows with replacement. No filtering. The decision counts in order are 39, 39, 10, 0, 0, 0 and 0. At 80 through 128, 37 inputs changed before stalling and 123 had no certified first move.

`diagnostic.cpp` runs a separate unrestricted search. `diagnose.py` checks witness keys and a binary proof tree. Its zero leaves certify contradictions and its −1 leaves certify all candidate fixed settings by unit propagation. Both branches at an internal node cover every possible value of the pivot. This diagnoses the exact backbone, the dials fixed in every key. Of the 123, 62 had keys and all 62 had forced values. Their median fixed share was 53.02%. The other 61 were impossible. The search can take exponential time and never supplies hints to the partial solver.

`budget.cpp` compares a bounded search from the original formula with repeated trials of both settings for each dial. The former gets $2n^2$ nodes. The latter gets n nodes per trial per sweep, with at most n+1 sweeps. A full sweep may continue after finding a key to collect data. Both favor variables in open binary clauses with weight eight and triples with weight one, breaking ties by smaller ID, trying true first. All definite answers have checked keys or proofs. This is a comparison of two policies with different total allowances. Adding 12 inputs at each of 160, 192, 224 and 256 gives 319/328 for the first procedure and 256/328 for the second. Both left nine cases unresolved, all at 256. We did not assign labels to these nine.

### Parity as a sufficient condition

`odd.py` forces an odd number of true literals in each clause, then allows up to two equation errors. Given the binary variable incidence matrix A and requested parity b, elimination computes a matrix H spanning the left null space. Test $He=Hb$ for errors of weight 0, 1 or 2. Back-substitute one minimum pattern with free coordinates zero and verify the original clauses. A failure means OPEN, even if the linear system is inconsistent. A different candidate might work. These equations need not follow from the input, unlike the implied parity equations used by Unified.

The controlled experiment uses four base seeds $23000000+100n+i$ for i from 0 through 3 at each of 32, 64, 96, 128, 256 and 512 variables. Each base has 36n random rows from Section 3 of the appendix **before** short-cycle removal, followed by a common sign and ID scramble. At zero through three changes, the specified rows have exactly two true literals under the planted key. The algebraic search found all 72 keys with up to two changes, then zero of 24 with three. These are correlated controls. They carry no claim of proof hardness. Unified solved all 64 controls within its size limit. The appendix also shows that a different, uniformly planted satisfiable distribution typically needs linearly many parity exceptions.

## Results map

| File group | Contents |
|---|---|
| `data/cases0.csv` through `data/cases4.csv` and matching `proofs*.jsonl.gz` | Case results and proof records in archive order |
| `data/growth.csv` and `data/growth.jsonl.gz` | All 280 fresh outcomes, Unified keys, work counts and rewrite traces |
| `data/backbones.csv` and `data/diagnostic.jsonl.gz` | Forced values, witness keys and covering trees in seed order |
| `data/budget*.csv` and `data/budget.jsonl.gz` | Work allowances, outcomes and bounded certificates |
| `data/odd*.csv` | Linear-system tests, seed IDs, input hashes, discrepancy and checked keys |
| `examples/`, `data/settings.csv`, `data/moves.csv` and `data/spot.json` | Local SAT and UNSAT examples, featured formula, all settings, all replacements and the independent first-move audit |

[Read the numbered proof and literature appendix](PROOFS.md) for the exact model, existence argument, exception bound and remaining limitations.

[Compare all four studies](../combined/)
