# Frontier · Ten-method verification package

**31 December 2026 · Experimental results pending independent review**

[Download the verification package](LockLab-Frontier-10.zip) · [Method and proof](../PARITY-ONE.md) · [160 controls](LockLab-Frontier-10-Controls.csv) · [2,855 benchmark records](LockLab-Frontier-10-Benchmark.csv) · [23 families](../results/ten-families.csv) · [Checksums](SHA256SUMS)

## What changed?

**Frontier certified all 160 one-clause controls.** The new method recovered 38 SAT assignments and 38 UNSAT refutations. The largest gain came at 60 variables, where the direct solver went from 2 to 40 decisions out of 40.

| Inputs | Direct methods | SAT | UNSAT | UNKNOWN | Certified |
|---|---:|---:|---:|---:|---:|
| One-clause controls | 9 | 42 | 42 | 76 | 84 / 160 |
| One-clause controls | 10 | 80 | 80 | 0 | **160 / 160** |
| Main benchmark | 9 | 325 | 220 | 2,310 | 545 / 2,855 |
| Main benchmark | 10 | 325 | 220 | 2,310 | **545 / 2,855** |

The 80 Mixed graphs each supplied two controls. We kept the first extra clause and paired the original even-charge core with an odd-charge version obtained by flipping one vertex charge. We reran both direct solver orders on the same controls. Method 10 alone produced the same assignments and refutations as the full ten-method pipeline.

On the original benchmark we reran the ten-method pipeline and compared each record with the [nine-method ledger](../nine-methods/LockLab-Frontier-9-Audit.csv). All 2,855 verdicts matched. None of the original inputs has the required shape. The Parity inputs have zero extra clauses and the Mixed inputs have 42, 63, 84 or 105. The benchmark contains 2,804 distinct ordered input hashes and shares none with the controls. Adaptive search and the flagship solvers were outside this rerun.

## What was verified?

The independent checker reads only the formulas and saved evidence. It tests every SAT assignment against the original clauses. For UNSAT it verifies reverse unit propagation (RUP) and checks the source clauses and cancellation of each XOR refutation. On the benchmark it accepted **325 assignments, 148 RUP refutations and 72 XOR refutations**. An `UNKNOWN` result counts as a decline.

For the controls, the checker reconstructs the graph by trying each possible omitted clause and checks connectivity after deleting each edge. It accepted all 80 assignments and 80 XOR refutations and rejected all 160 damaged certificates. The test suite also includes signed permutations, duplicated rows, all 320 signed extra-clause and charge combinations on a four-vertex complete graph, and a bridge check over 33,866 small graphs.

## Reproduce the checks

From this folder, `sha256sum -c SHA256SUMS` checks the published downloads. Extract [LockLab-Frontier-10.zip](LockLab-Frontier-10.zip) outside the repository. Run the following from its extracted `LockLab-Frontier-10` directory with Python 3.12 and assertions enabled. The offline checks use only the standard library.

```sh
sha256sum -c SHA256SUMS
python3 -B verify/audit.py
python3 -B verify/bridges.py
python3 -B verify/replay.py --full --workers 4
```

The audit verifies saved certificates without importing Frontier. The full replay recomputes the answers and compares the complete evidence after removing elapsed times. The archive also contains the source snapshot, raw inputs, regression logs and instructions for replaying the original test build.

From the repository root, run `python3 -B solvers/frontier/tests/test_parity_one.py` for the [method-specific tests](../tests/test_parity_one.py). The [implementation](../parity_one.py) runs immediately after ordinary affine recognition in the [default pipeline](../pipeline.py).
