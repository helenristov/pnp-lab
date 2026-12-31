# Frontier · Bounded backdoor for Mixed formulas

**31 December 2026 · Experimental extension pending independent review**

[Report (PDF)](LockLab-Mixed-60.pdf) · [180 results](LockLab-Mixed-180.csv) · [60 new certificates and verification scripts (ZIP)](LockLab-Mixed-60-Checks.zip) · [Source](../bounded_mixed.py) · [Checksums](SHA256SUMS)

> **[Follow-up · 220/220 certified](../mixed-144/)**. The [depth study](../mixed-depth/) extended these 180 results to 200 through 132 variables. A separate experimental budget certified the final 20 at 144 variables.

**Frontier certified 180/180 archived Mixed formulas.** [Direct method 10](../PARITY-PLUS.md) produced 120 certificates. The bounded backdoor produced another 19 satisfying assignments and 41 UNSAT refutations. Every verdict matched the independently checked reference for the same ordered input.

| Source of certificate | Variables | SAT | UNSAT | Total |
|---|---|---:|---:|---:|
| Direct method 10 · original benchmark | 24–60 | 55 | 25 | 80 |
| Direct method 10 · growth | 72–84 | 24 | 16 | 40 |
| Bounded backdoor · growth | 96–120 | 19 | 41 | 60 |
| **Combined** | | **98** | **82** | **180** |

Only the first 80 belong to the [main benchmark](../multi-clause/). Direct coverage there remains **625 of 2,855**. The default pipeline still returns `UNKNOWN` on the 60 larger records. The opt-in entry point uses the existing [fixed-backdoor routine](../backdoor.py) separately. In the combined CSV, `NOT_RUN` means the direct procedure already supplied the certificate.

## Polynomial-time guarantee

The wrapper accepts original signed triples, preserving repeated rows. It requires [the block recognizer](../parity_plus.py) to recover a simple, connected, bridgeless cubic graph with extra triples. Every declared variable must occur in exactly two recovered equations. Inputs that fail recognition or the size check receive `UNKNOWN` before branching.

1. Take a spanning tree. For $n$ edge variables, the graph has $2n/3$ vertices. Exactly $d=n/3+1$ edges lie outside the tree.
2. Let $N$ be the original canonical DIMACS length in bits, including the header and LF line endings. Require $2^d \leq N^3$ using integer arithmetic.
3. Branch on the non-tree edges in a fixed order, skipping forced values. Once these edges are fixed, a leaf vertex of the remaining tree has two known incident edges. Its parity clauses force the third edge or expose a contradiction. Repeating this process decides the branch. Extra clauses can close a branch earlier.

The tree has at most $2^d$ leaves and $2^{d+1}-1$ nodes. Each node takes polynomial work. The cubic bound applies to the **leaf count**. A satisfying assignment is checked against every original clause. For UNSAT, each leaf contributes a clause negating its branch decisions. Sibling clauses resolve to their parent, ending in the empty clause.

**Why the full Mixed family remains open.** Direct method 10 bounds the projected rank of the extra clauses by $\lfloor 2\log_2 N\rfloor$. The backdoor bounds the entire graph dimension by $\lfloor 3\log_2 N\rfloor$. For this generator the dimension grows linearly with $n$. In [40 additional structure checks](structure-only.csv), all 20 samples at 132 variables fit the backdoor budget and all 20 at 144 exceeded it. These samples received no SAT or UNSAT verdict in this study. The report derives the numerical boundary for the generator’s size progression.

## What was verified

| Variables | Projected rank and graph dimension | Direct cutoff | Backdoor cutoff | Deepest path | Most leaves |
|---:|---:|---:|---:|---:|---:|
| 96 | 33 | 30 | 46 | 22 | 8,973 |
| 108 | 37 | 31 | 46 | 23 | 16,814 |
| 120 | 41 | 31 | 47 | 26 | 32,804 |

The [per-record ledger](LockLab-Mixed-60.csv) separates actual depth from the dimension used to admit an input. The wrapper sets the leaf limit to $2^d$. Of the 60 runs, 34 exceeded the generic backdoor default of 4,096 leaves. The coefficient 3 was chosen after measuring the ranks. Pilot runs on a subset informed the fixed order. These results describe the same archive used for those choices.

- All 19 models passed direct evaluation. For the 41 refutations, a separate checker verified every leaf against the original clauses and reconstructed the resolution trees. DRAT-trim accepted the same proofs, totaling 652,961 lines, in forward RUP-only mode.
- All 60 deliberately damaged certificates were rejected. Separate replay verified the previous 120 direct certificates and all 180 reference answers.
- The reference answers were used only to check outcomes. No reference assignment or proof was supplied to the bounded solver.

## Use the optional procedure

From the repository root, use Python 3.12 with assertions enabled. The interface accepts the variable count and a sequence of original clauses. This example loads an archived SAT case directly from the ZIP.

```sh
cd solvers/frontier
python3 -B - <<'PY'
import gzip
import json
from zipfile import ZipFile
import bounded_mixed
from check import check

with ZipFile('bounded-mixed/LockLab-Mixed-60-Checks.zip') as archive:
    raw = archive.read('LockLab-Mixed-60-Checks/original/mixed.jsonl.gz')
case = next(c for c in map(json.loads, gzip.decompress(raw).splitlines())
            if c['name'] == 'mix-108-16')
answer = bounded_mixed.solve(case['n'], case['rows'])
assert answer['status'] == 'SAT'
check(case['n'], case['rows'], answer)
print(case['name'], answer['status'], answer['stats'])
PY
```

## Reproduce the checks

Start from the repository root. The first commands verify the published files, run regression tests and compare the graph orders, dimension checks and input identities with the archive. The final command regenerates all 60 answers using the repository implementation and compares every certificate and traversal count.

```sh
cd solvers/frontier/bounded-mixed
sha256sum -c SHA256SUMS
python3 -B ../tests/test_bounded_mixed.py
python3 -B verify_release.py
python3 -B verify_release.py --regenerate --workers 4
```

For independent verification, extract [the ZIP](LockLab-Mixed-60-Checks.zip) outside the repository. From the extracted `LockLab-Mixed-60-Checks` directory, run the following commands on Linux or WSL with Python 3.12 and a C compiler named `cc`. No solver installation or network access is required.

```sh
sha256sum -c SHA256SUMS
python3 -B verify/baseline.py
python3 -B reference/replay.py
python3 -B verify/replay.py --workers 4
python3 -B verify/sat_trace.py
python3 -B verify/summary.py
python3 -B verify/length_bounds.py
python3 -B verify/continuation.py
```

The archive preserves the original [03cc40d](https://github.com/helenristov/pnp-lab/tree/03cc40d5ac507f14d8020a8b5a6c6577e3ecd0a8) solver modules, the standalone experimental wrapper, all inputs, solver and reference evidence, verification scripts and run logs. The report describes that pre-publication experiment. The repository now exposes the same bounded procedure through [bounded_mixed.py](../bounded_mixed.py).
