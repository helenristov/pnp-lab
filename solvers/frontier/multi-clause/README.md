# Frontier · Multi-clause verification package

**31 December 2026 · Experimental results pending independent review**

[Verification package (ZIP)](LockLab-Frontier-Multi.zip) · [180 Mixed results](LockLab-Frontier-Multi-Mixed.csv) · [2,855 benchmark results](LockLab-Frontier-Multi-Benchmark.csv) · [23 families](../results/multi-families.csv) · [Checksums](SHA256SUMS)

**[Method 10](../PARITY-PLUS.md) now certifies all 80 Mixed records in the benchmark.** The direct pipeline added 55 SAT assignments and 25 UNSAT refutations while preserving every earlier decision. Overall direct coverage rose from 545 to **625 of 2,855** records, or **21.89%**. No adaptive search was used in this rerun.

> **[Follow-up · 180/180 Mixed records certified](../bounded-mixed/)**. The optional bounded backdoor produced its own evidence for all 60 direct declines. The table below preserves the original direct results and the independent reference counts.

## Which Mixed inputs did Frontier decide?

| Inputs | Frontier SAT | Frontier UNSAT | UNKNOWN | Independent SAT | Independent UNSAT |
|---|---:|---:|---:|---:|---:|
| Original 80 at 24–60 variables | 55 | 25 | 0 | 55 | 25 |
| Additional 40 at 72–84 variables | 24 | 16 | 0 | 24 | 16 |
| Additional 60 at 96–120 variables | 0 | 0 | 60 | 19 | 41 |
| **All 180** | **79** | **41** | **60** | **98** | **82** |

Only the original 80 overlap the main benchmark. The 160 [one-clause controls](../ten-methods/) are separate. The implementation retained all 160 control verdicts and certificates.

The method bounds the number of independent bits visible to the added clauses. All 120 records within the cutoff received a checked decision. Frontier declined the other 60. [The proof and per-size table](../PARITY-PLUS.md) explain why the guarantee depends on dimension and why the full Mixed family remains open.

## What was checked?

- Frontier’s [checker](../check.py) verifies SAT keys against the original clauses. The [projection checker](../projection_check.py) reconstructs the attainable patterns independently for the new UNSAT evidence.
- The benchmark produced 380 checked assignments, 148 RUP refutations, 72 XOR refutations and 25 projection refutations. Seven earlier SAT records changed methods. Four had different valid assignments.
- An independent Z3 run supplied reference answers for all 180 Mixed formulas. Every model passed direct evaluation. All 82 final refutations passed drat-trim in forward RUP-only mode. Three initial exports failed and were regenerated on the same inputs with seed 1. The ZIP documents each replacement.
- The audit rejected 120 deliberately damaged answers and 60 over-budget witnesses. The replay reproduced all verdicts and evidence, excluding time measurements.

## Reproduce the checks

From this folder, run `sha256sum -c SHA256SUMS`. Extract the ZIP outside the repository. From its LockLab-Frontier-Multi directory, use Linux or WSL and Python 3.12 with assertions enabled. Reference replay uses a C compiler named cc. The regression suite also needs g++.

```sh
sha256sum -c SHA256SUMS
python3 -B verify/audit.py
python3 -B reference/replay.py
python3 -B verify/controls.py
python3 -B verify/run.py --workers 4
sh verify/regression.sh
```

The release already contains the implementation. Use the [original patch](LockLab-Frontier-Multi.patch) only to reconstruct the tested build from [the previous revision](https://github.com/helenristov/pnp-lab/tree/ec60c4b042bf94a28e094323522b335370d0135b). The release also updates documentation and publishes the results.
