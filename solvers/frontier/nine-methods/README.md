# Frontier · Nine-method verification package

**31 December 2026 · Experimental results pending independent review**

[Download the full verification package](LockLab-Frontier-9.zip) · [Inspect all 2,855 decisions](LockLab-Frontier-9-Audit.csv) · [Compare 23 families](../results/nine-families.csv) · [Check file hashes](SHA256SUMS)

## What the replay established

| Procedure | SAT | UNSAT | UNKNOWN | Checked decisions |
|---|---:|---:|---:|---:|
| [Seven methods](../results/runs.csv) | 323 | 220 | 2,312 | 543 |
| [Nine methods](../NINE-METHODS.md) | 325 | 220 | 2,310 | 545 |
| Archived adaptive certificates, including retries | 1,539 | 1,316 | 0 | 2,855 |

Both direct runs used the same 2,855 records, representing 2,804 distinct ordered inputs. We matched the names, dimensions and ordered clause hashes. Repeating the nine-method run from the packaged snapshot reproduced the result ledger and compressed evidence byte for byte. The new assignments are records 2203 and 2204. We rechecked the existing adaptive evidence without repeating adaptive search.

The audit CSV gives the seven- and nine-method verdicts alongside the verified reference answer. The two isolated tests use original clauses. A method in a row marked `UNKNOWN` may have solved one component while leaving another unresolved.

## Where the new methods helped

| Separate pilot | Seven methods | New test alone | Nine methods | Added |
|---|---:|---:|---:|---:|
| [140 satisfiable samples](pilot_sat.csv) | 87 | 51 | 105 SAT | 18 |
| [90 uniform random samples](pilot_spectral.csv) | 26 | 27 | 30 UNSAT | 4 |

The SAT file also records 120 vote-only scaling cases, of which 75 passed. Their integrated columns are empty. Ten uniform fixed-ratio controls overlap the benchmark. The pilot counts stay separate from main benchmark totals.

[Majority guarantee and proof](SAT-guarantee.md) · [Spectral inequality and proof](../NINE-METHODS.md#method-9--spectral-refutation) · [Regression tests](../tests/test_dense.py)

## Reproduce the checks

Keep the extracted copy **outside the repository**. The benchmark loader discovers CNFs recursively. Extracting a second copy under the checkout would change the input set.

From the extracted `LockLab-Frontier-9` directory on Linux or WSL with Python 3.12, leave assertions enabled and run the following commands.

```sh
sha256sum -c SHA256SUMS
python3 -B controls.py
python3 -B audit.py
python3 -B replay.py --workers 4 --output fresh
cmp fresh/LockLab-Frontier-9-2855.csv rerun/LockLab-Frontier-9-2855.csv
```

The archive includes the input snapshot, solver, both dense pilots, independent checker, full certificates, negative controls, logs and a patch against [the original revision](https://github.com/helenristov/pnp-lab/tree/7b1d1050777be4afd0aebb1cb1ebc4900b4046dd). Its README records the local build before publication. The published solver already includes that patch. The archive README also gives commands for replaying the two pilots and checking the historical adaptive evidence, including compilation of the bundled DRAT-trim source for the two largest RUP proofs.

The ordinary spectral checker rebuilds the matrices separately but shares the producer’s integer bound test. The independent verifier uses a different exact elimination algorithm. The SAT verifier evaluates all original clauses. These checks establish individual answers and leave the general running time of adaptive search open.
