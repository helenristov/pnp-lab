# How deletion backdoors grow

*Working research note · Pending independent review*

**All 2,091 qualifying records have a verified deletion set that leaves 2-CNF.** Of these, 2,000 come from 50-variable SATLIB inputs. At 75 variables, the deletion allowance grows by only one, from 28 to 29. None of the 3,399 larger SATLIB inputs pass.

[Read the four-page report](LockLab-Backdoor-Growth.pdf) · [Proofs and assumptions](structural-proofs.md) · [Results by size](summary.csv) · [All records](LockLab-Backdoor-Growth.csv) · [Reproduce the study](#reproduce-the-study)

## Which formulas qualify?

The study starts with the 2,312 additional answers supplied by Adaptive Frontier. The table counts records where removing at most $\lfloor 2\log_2 N\rfloor$ variables leaves the whole formula in 2-CNF, Horn or dual Horn. $N$ is the canonical DIMACS bit length. The constant two is a study choice.

| Source | Variables | SAT | UNSAT | Qualifying records |
|---|---:|---:|---:|---:|
| SATLIB UF50-218 | 50 | 1,000 | 0 | 1,000 |
| SATLIB UUF50-218 | 50 | 0 | 1,000 | 1,000 |
| Mixed parity and random triples | 24–60 | 55 | 25 | 80 |
| Copies of the projective pair S and U | 31 | 4 | 4 | 8 |
| Branch-repair example | 24 | 1 | 0 | 1 |
| Repository copies of two SATLIB inputs | 50 | 1 | 1 | 2 |
| **Total** | | **1,061** | **1,030** | **2,091** |

There are **2,083 distinct ordered inputs**. Of the other 221 records, 217 exceed the cutoff and four contain clauses too wide for the 3-CNF guarantee. The replay below verifies the 2,091 positive lists and the new comparisons. The earlier 2,312-record audit is included in the checks archive.

## What happens at larger sizes?

| Comparison | Variables | Qualified | What the evidence shows |
|---|---:|---:|---|
| Larger SATLIB archives | 75–250 | 0 / 3,399 | All three targets exceed the cutoff |
| Mixed generator, continued | 72–120 | 0 / 100 | At least one third of the variables must be deleted |
| Branch-repair draw 100 | 32, 48, 64 | 2 / 3 | The 32- and 48-variable draws pass |
| Projective extension of S and U | 63, 127, 255 | 2 / 6 | Both 63-variable inputs pass |
| Triangle expansions S496 and U496 | 496 | 0 / 2 | At least 166 deletions, with 42 allowed |
| **Total** | | **4 / 3,510** | **A separate comparison cohort** |

For **mixed formulas**, the parity blocks force at least $n/3$ deletions for 2-CNF and $2n/3$ for either Horn target. Every formula in this construction from 96 variables onward exceeds the study cutoff. The failures at 72 and 84 are observations at those sizes.

For **uniform random 3-SAT** with independent signed triples on distinct variables and a fixed clause-to-variable ratio of at least four, the probability of needing more than $n/12$ deletions approaches one. This statement also holds when conditioning only on SAT or only on UNSAT. Further filters, such as an earlier solver returning UNKNOWN, require separate analysis. See the [SATLIB sampling description](https://www.cs.ubc.ca/~hoos/SATLIB/Benchmarks/SAT/RND3SAT/descr.html).

### Projective triples

For the [S and U pattern](../../../experiments/algebraic/stress.py), deletion to 2-CNF requires exactly $(n-1)/2$ variables for every signing. Horn and dual Horn depend on the signs. The six larger signed examples use the same seed and one-literal flip. The labels S and U describe patterns and imply no verdict for the new cases. The [triangle expansion](../../../experiments/safe-groups/design.py) is a separate construction.

The [fixed-class guarantee](../BACKDOORS.md#exact-minimum-backdoors) still applies whenever the minimum deletion size grows at most logarithmically. These results place limits on this particular approach. They give no lower bound on the time needed by adaptive branching or any other SAT algorithm. [All 2,855 verified benchmark answers](../../../README.md#adaptive-results) stand.

## Reproduce the study

Download both archives into the same empty directory. Together they restore all 58 original files, including the internal manifest. Each ZIP extracts into a shared folder named `LockLab-Backdoor-Growth-Checks`.

1. [Checks and evidence (ZIP)](LockLab-Backdoor-Growth-Checks.zip) contains the replay, integer evidence, original audit, CSVs, report and proofs.
2. [Input snapshot (ZIP)](LockLab-Backdoor-Growth-Inputs.zip) contains the pinned generators, examples, labels and all 16 larger archives.

Use Linux with Python 3.12, GNU g++ with C++17 and 128-bit integer support, and unzip. The replay works offline with the Python standard library. It requires neither a SAT solver nor an optimization package.

```sh
unzip -q LockLab-Backdoor-Growth-Checks.zip
unzip -q LockLab-Backdoor-Growth-Inputs.zip
cd LockLab-Backdoor-Growth-Checks
sha256sum --quiet -c SHA256SUMS
python3 -BS verify.py snapshot
sha256sum --quiet -c SHA256SUMS
```

The replay checks all 2,091 original deletion lists, confirms 10,259 integer inequalities, independently enumerates 241 exclusions and checks nine positive target witnesses including the 24-variable control. It verifies the triangle and projective cases separately. Expect **5,601 rows** across the original and comparison cohorts and **5,593 distinct ordered inputs**. Both checksum commands succeed silently.

[Published file checksums](SHA256SUMS) · [Pinned source revision](https://github.com/helenristov/pnp-lab/tree/caa478d539175534c24bafdbe6b9146cd3a6cc41) · [Back to Section 4](../../../README.md#three-sat-families)
