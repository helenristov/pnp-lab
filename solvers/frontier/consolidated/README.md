# Frontier UNSAT proof reconciliation

All **1,092** records marked unverified for both flagship solvers now have supporting UNSAT proof evidence. The original [flagship data](../results/flagships.csv) remain unchanged. This comparison uses the [benchmark revision](https://github.com/helenristov/pnp-lab/tree/9f9425d4e008f9ba53fb81b05a5da99482f8a3c1). The count treats one input tested by both solvers as one benchmark record.

| Source | Records covered | Evidence |
|---|---:|---|
| Paper 11, SATLIB | 1,000 | Direct case matches |
| Paper 11, mixed parity | 25 | Direct case matches |
| Repository example | 1 | The safe-moves example unsat.cnf matches SATLIB uuf50-01 |
| Random 3-SAT, ratio 4.26 | 21 | 21 new proofs, 14,160 lines |
| Random 3-SAT, ratio 5.0 | 40 | 40 new proofs, 12,640 lines |
| Repository U.cnf | 4 | One new proof, 49 lines, covering four identical files |
| Repository conflict.cnf | 1 | One new proof, 56 lines |
| **Total** | **1,092** | **1,026 prior matches and 66 records covered by 63 new proofs** |

The [Paper 11 proof ledger](../../../research-notes/repair-proofs/proofs.csv) and [two-checker records](../../../research-notes/repair-proofs/crosscheck.csv) were cross-referenced by case, family and variable count. Clause counts were checked against the common benchmark archive. The [frontier loader](../measure.py) and [Paper 11 loader](../../../research-notes/repair-proofs/bench_proofs.py) read the same inputs. The earlier proofs were not replayed here. Formula comparison sorts literals and clauses, preserving multiplicities and the variable count. The 1,092 records represent 1,088 distinct formulas under this comparison.

## Verified answers by solver

| Solver | SAT witnesses checked | UNSAT with proof in original comparison | UNSAT covered later | Total correct answers with evidence | Skipped |
|---|---:|---:|---:|---:|---:|
| Native-SCC | 1,534 | 216 | 1,092 | **2,842 / 2,842** | 13 |
| Unified-SCC | 1,402 | 67 | 1,092 | **2,561 / 2,561** | 294 |
| Combined calls | 2,936 | 283 | 2,184 | **5,403 / 5,403** | 307 |

There were 2,842 distinct answered benchmark records across the two solvers. Unified-SCC answered a subset of Native-SCC's cases. The separate frontier pipeline returned 323 checked SAT answers, 220 checked UNSAT answers and 2,312 UNKNOWN results. It is excluded from the combined count. SAT evidence is a checked assignment. UNSAT evidence comes from proofs checked against the corresponding input. The released flagship engines did not emit the external proofs. These checks establish the recorded verdicts and leave the full production execution question open.

## Replay the new proofs

[Input and proof archive](certificates.zip) · [Per-case manifest](manifest.csv) · [Verification log](replay.log) · [Replay script](replay.py)

From the repository root, with Python 3.12 and assertions enabled, run

```sh
python3 solvers/frontier/consolidated/replay.py
```

The script reconstructs the 61 random inputs from the frontier seeds, reads the six repository files, checks aliases, and compares every archived DIMACS input against its reconstruction. It validates each proof with [the frontier checker](../check.py) and [Paper 11's checker](../../../research-notes/repair-proofs/check_dpr.py), requires an explicit empty clause, and checks the manifest hashes. Both checkers must reject a proof containing only an unsupported empty clause on every input.

An additional external verification used [drat-trim](https://github.com/marijnheule/drat-trim/blob/2e3b2dc0ecf938addbd779d42877b6ed69d9a985/drat-trim.c) compiled with GCC at -O2. To repeat that pass, supply the executable path.

```sh
python3 solvers/frontier/consolidated/replay.py --drat-trim /path/to/drat-trim
```

All three checkers accepted all 63 refutations. Each file contains only reverse unit propagation (RUP) additions. Glucose3 through python-sat 1.9.dev28 generated the proofs with proof logging enabled, using the archived clauses in order. Deletion lines were omitted. The two Python checkers verified every one of the 26,905 additions. The external checker ran in forward mode. No SAT solver is required for replay.

Archive SHA-256: `8fe801a481ba346ad5871f43dd2fe7a3f8d367c9fe04783a763203e0aa9edb7d`
