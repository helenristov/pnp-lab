# Six supplemental benchmark decisions

All **2,855 benchmark records** have checked verdicts when the original runs and this supplement are combined. This is a finite benchmark result. The released solvers, their limits and the original CSV files are unchanged.

| First source of an answer | SAT | UNSAT | Records |
|---|---:|---:|---:|
| Either flagship | 1,534 | 1,308 | 2,842 |
| Frontier only | 3 | 4 | 7 |
| Supplemental Glucose3 | 2 | 4 | 6 |
| **Total** | **1,539** | **1,316** | **2,855** |

The [flagship ledger](../results/flagships.csv) and [Frontier ledger](../results/runs.csv) were joined by group, family, name, variable count and clause count. Each record is counted once, even when multiple solvers agreed. The [prior proof reconciliation](../consolidated/) covers the historical UNSAT evidence. This supplement verifies the six remaining cases and reconciles the earlier ledgers without rerunning every earlier proof.

## What the original runs missed

Both flagship engines skipped the two hidden-link inputs because they exceeded the variable limits. They skipped the four pigeonhole inputs because their longest clauses exceeded three literals. Frontier returned `UNKNOWN` on all six. The supplemental run used Glucose3 via python-sat 1.9.dev28 with proof logging enabled.

| Input | Variables | Clauses | Decision | Evidence |
|---|---:|---:|---|---|
| [mixed1120.cnf](../../../experiments/hidden-links/instances/mixed1120.cnf) | 1,120 | 11,276 | SAT | All clauses satisfied |
| [shuffled1152.cnf](../../../experiments/hidden-links/instances/shuffled1152.cnf) | 1,152 | 11,520 | SAT | All clauses satisfied |
| php5 · 6 pigeons, 5 holes | 30 | 81 | UNSAT | 157 proof lines |
| php6 · 7 pigeons, 6 holes | 42 | 133 | UNSAT | 944 proof lines |
| php7 · 8 pigeons, 7 holes | 56 | 204 | UNSAT | 7,064 proof lines |
| php8 · 9 pigeons, 8 holes | 72 | 297 | UNSAT | 42,310 proof lines |

For the two SAT inputs, the [Frontier checker](../check.py) and a separate direct clause evaluation checked the full assignments. Each key starts with variable 1. A 1 means true.

For the four UNSAT inputs, the replay uses the original [long-clause generator](../families.py) and independently checks that each pigeon must occupy a hole and each hole can hold at most one pigeon. There is one more pigeon than holes. These are distinct from the 3-CNF symmetry experiments. Deletion lines were omitted from the Glucose3 proofs. The external checker verified each refutation in forward, RUP-only mode and rejected a bare empty clause on each input.

## Reproduce the checks

[Certificates](evidence.tar.xz) · [Replay script](replay.py) · [Recorded output](replay.log) · [Original benchmark revision](https://github.com/helenristov/pnp-lab/tree/4cebd7ed89c0dbca77eeec6eee155bccb5bd0bf6)

From the repository root, use Python 3.12 with assertions enabled and [drat-trim](https://github.com/marijnheule/drat-trim/blob/2e3b2dc0ecf938addbd779d42877b6ed69d9a985/drat-trim.c) compiled with GCC at `-O2`. Replay requires no solver installation.

```sh
python3 solvers/frontier/completion/replay.py --drat-trim /path/to/drat-trim
```

The archive contains two assignment files and four plain-text RUP proofs. Its SHA-256 is `360daab2173f5b07613d323f68b5f5e53bb40031d056db0961a264517507c925`.
