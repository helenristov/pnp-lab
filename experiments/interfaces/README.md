# Boolean Lock Lab • When many dials can move together

**Mathematics and solver improvements** · [Combined evidence](../combined/) · [All 19 papers](../../README.md#4-research-papers-by-focus-area) · [Run from the repository root](../../RUNNING.md#notes-14-to-17)

**Research note 16 · 15 December 2026 · Draft for review**

[Read the illustrated paper](../../papers/LockLab-Coordinated-Reductions.pdf) · [Proofs and limitations](PROOFS.md) · [2,160 case verdicts](data/classification.csv) · [Recorded timings](data/times.csv)

A lock is a 3-SAT formula. Its dials are Boolean variables. A working key satisfies every clause. Our starting question was whether groups sharing more than two dials can be solved efficiently. The answer depends on what information must survive a reduction.

**A useful change of question.** Do the dials always agree, or can we safely require some to agree while preserving the existence of a key? On a constructed family, every pair allows every setting and no nonconstant linear equation holds across all keys. A simultaneous, verified substitution still reduces the seven-layer example from 672 to 21 dials and 83,328 to 84 distinct clauses. There is a second construction where the smallest partial key satisfying everything it touches has exactly half the dials. A polynomial-time pattern test discovers such a key. An arbitrary 3-SAT formula can remain afterward.

**Keep Unified as the default.** On the fixed archive Unified answered every case. The exact table method can handle certain difficult examples very efficiently. We found a precise ceiling for the chosen cap and rules. This is neither a polynomial algorithm for general SAT nor a proof of a general lower bound.

## Start with the example

In `experiments/interfaces` use Python 3.12. The example commands use only the standard library. Keep assertions enabled. These files run offline.

```sh
python -B -S solver.py examples/free.cnf --trace free-trial.json
python -B -S check_table.py examples/free.cnf free-trial.json
python -B -S solver.py examples/free.cnf --raw
python -B -S solver.py examples/twist.cnf --trace twist-trial.json
python -B -S check_table.py examples/twist.cnf twist-trial.json
python -B -S solver.py examples/defect.cnf
```

| Input or switch | Expected result |
| --- | --- |
| `free.cnf` | SAT, a checked 84-bit key from a 21-dial instance of width 8 |
| `free.cnf --raw` | OUTSIDE, initial minimum degree 20 exceeds the chosen cap of 16 |
| `twist.cnf` | UNSAT, a closed cycle requires a state to equal its complement |
| `defect.cnf` | OUTSIDE, a single reversed connection invalidates the proposed rewrite |
| `cycle-yes.cnf` and `cycle-no.cnf` | The older 1,076-dial loop and its impossible partner, both handled at width 8 |
| `linked-69-unsat.cnf` and `cross-89-unsat.cnf` | Earlier impossible stress examples at widths 4 and 5 |

The command-line solver runs the first pass only. It normalizes clauses, proposes a signed retraction, verifies all mapped clauses, then plans a lowest-degree order. A failed guess leaves the original problem intact. A finished plan produces exact Boolean tables and, on SAT, reconstructs a full key. **OUTSIDE means this pass abstained.** It is never a decision about the existence of a key. The trace option writes a file only when a decision is available. The verifier reevaluates each truth-table entry independently and checks every original clause on a SAT key.

Use positive dense variable IDs starting at 1, one DIMACS header and zero-terminated clauses with distinct IDs. The table solver accepts widths zero through three. Structural theorems concern strict triples. The default cap is the integer part of the base-two logarithm of the normalized DIMACS length in bits. The `--cap K` option changes that budget. Large values may use exponential memory. The width records the maximum number of surviving neighbors before eliminating one variable.

## What the archive shows

| Method or diagnostic | SAT | UNSAT | Decided | Outside |
| --- | ---: | ---: | ---: | ---: |
| Earlier Note 15 block method | 1 | 1 | 2 | 2,158 |
| New minimum-degree pass | 43 | 38 | 81 | 2,079 |
| Including alternative orders | 49 | 42 | 91 | 2,069 |
| Including exact threshold analysis | 50 | 42 | 92 | 2,068 |
| Stock Unified | 1,095 | 1,065 | 2,160 | 0 |

The two notes limit different quantities. Note 15 limits private block size while allowing two neighbors. Note 16 limits the table boundary while eliminating one dial. No actual archive fit needed the ring retraction. The gain on these cases came from wider tables. The exact diagnostic is potentially exponential and is separate from the command-line solver. The 92 fits comprise all 80 parity inputs and 12 mixed inputs.

For every other input, signed consistency tests and, where necessary, a last-variable check prove that no strict retraction can reduce it. Contraction certificates exclude all orders for 2,060 cases. Exhaustive prefix tests exclude the remaining eight. Of these 2,068 structurally excluded inputs, 1,045 have keys. A second pass removing small autarkies simplified 245 inputs and produced zero additional fits. See [the mathematical scope](PROOFS.md).

## Timing and interpretation

Medians in milliseconds across seven calls on the same input. These examples were selected in the previous exploratory study. One warm-up call preceded each series. We randomized solver order within each pair. The run used Python 3.12.16, GCC 14.2 and one CPU affinity slot on an AMD EPYC 9V74. Measurements cover in-memory calls including conversion, solving and key production. Compilation, generation, file access and external verification are excluded.

| Example | Unified | New table pass |
| --- | ---: | ---: |
| Linked, 69 dials, impossible | 279.075 | 1.426 |
| Linked, 69 dials, solvable | 0.504 | 1.539 |
| Cross-group, 89 dials, impossible | 172.816 | 2.002 |
| Cross-group, 89 dials, solvable | 1.191 | 2.927 |
| Flexible ring, 84 dials | 2.258 | 8.515 |
| Twisted ring, 84 dials | 2.060 | 10.960 |

The earlier stress examples needed no retraction. Stock Unified was faster on all nine timed rings, covering 63, 84 and 126 dials. Unified uses compiled C++ with a Python wrapper. The table pass uses Python. The 672-dial example exceeds Unified's 128-dial implementation limit. No direct timing ratio is supported for that example. All 210 measured calls are recorded in [times.csv](data/times.csv).

## Reproduce and verify

```sh
python -B -S replay.py --quick
python -B -S replay.py
```

The quick run covers the generated rings, past examples, truth tables, key witnesses, corruption checks and recorded timing design. The full run also requires a C++17 compiler with 128-bit integers on Linux or WSL. It regenerates 28 deterministic files in a temporary directory and checks each byte against the supplied results. Allow several minutes. The script checks the archived timing design and keys separately because elapsed times vary. SHA-256 checks cover the four pinned input and Unified files.

For a fresh timing run or separate audit, use

```sh
python -B -S unified.py --repo ../.. --timing --out rerun
python -B -S verify_rigid.py --repo ../.. --out data
python -B -S algebra.py --repo ../.. --out rerun
python -B -S guards.py --repo ../.. --out rerun
```

To build a large signed instance locally and inspect it, run

```sh
python -B -S -c "from pathlib import Path; from rings import ring,scramble; from cnf import dimacs; Path('large.cnf').write_bytes(dimacs(*scramble(*ring(7,32),seed=16071)))"
python -B -S solver.py large.cnf --trace large.json
python -B -S check_table.py large.cnf large.json
```

## Experiment guide

| Files | Purpose |
| --- | --- |
| `solver.py`, `identify.py`, `check_table.py` | Checked simultaneous substitution, exact bit-vector tables, scalar certificate verifier |
| `rings.py`, `study.py`, `audit.py` | Constructions, 52 ring presentations, 265 earlier examples via the archive runner, 256 relations, 2,000 small random checks and nine corrupted traces |
| `algebra.py` | Truth table and one round of the quadratic rule on the rings and archive |
| `archive.py`, `bounds.py`, `rigid.py` | Paired baseline, width certificates, strict-map logs |
| `retry.py`, `exact.py`, `classify.py`, `verify_rigid.py` | Alternative orders, exhaustive diagnostic, scalar table replay and independent signed-set checker |
| `partial.py`, `strength.py`, `guards.py` | Size-capped autarkies, fresh residual checks, guard family and 48 recovery tests |
| `unified.py`, `replay.py` | Unmodified Unified comparison and portable replay |
| `data/` and `examples/` | Per-case results including keys, width evidence, raw timings, CNF examples and JSON proof traces |
| `paper.py` and `typeset.py` | Optional PDF source using ReportLab, Lora, IBM Plex Sans, DM Mono and DejaVu Sans. Set `PNP_FONTS` to a local font directory and run `python paper.py`. |

## Provenance

The code reuses [Note 15](../repetition/) and verifies the hashes of the four local files from [the pinned pnp-lab benchmark](https://github.com/helenristov/pnp-lab/tree/a0ae5e7474a4bf48d20ac6577c2b7d2af68aa306/benchmarks). The source includes normalized [SATLIB UF50-218 and UUF50-218](https://www.cs.ubc.ca/~hoos/SATLIB/benchm.html) and the LockLab parity and mixed formulas. The historical labels are comparison data. This study reran Unified and independently verified the decisions of the table method. It did not produce new SAT refutations for every excluded input.

[Full arguments, related work and references](PROOFS.md) · [Case verdicts](data/classification.csv) · [Guard trials](data/recovered.csv)
