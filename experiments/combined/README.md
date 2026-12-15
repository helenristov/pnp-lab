# What can the four approaches decide together?

[Main report](../../README.md) · [Accuracy by round](precision.csv) · [Coverage by family](coverage.csv) · [All decisions](cases.csv) · [72 remaining cases](remaining.csv) · [Run guide](../../RUNNING.md#notes-14-to-17)

**Unified answered all 2,160 formulas in every round.** The narrower methods together cover 2,074 distinct cases with their first-pass budgets. Including the follow-up searches produces decisions on 2,088. These totals combine evidence from separate runs. There is no newly timed solver here.

## Solver performance

The same 1,095 solvable and 1,065 impossible locks were shuffled five times. Each round produced 1,095 true SAT decisions, 1,065 true UNSAT decisions, zero false positives, zero false negatives and zero abstentions. Counting SAT as positive,

$$
\mathrm{precision}=\frac{TP}{TP+FP}=\frac{1095}{1095+0}=1,\qquad
\mathrm{accuracy}=\frac{TP+TN}{2160}=1.
$$

The combined check reads the [ten-way log](../../benchmarks/unified/competition/results/runs.csv.gz), validates every Unified key against the original clauses and checks each outcome against the benchmark labels. The [benchmark verifier](../../benchmarks/compare_unified.py) additionally checks each reference certificate, including the 1,025 resolution-based refutations and 40 parity contradictions. These certificates are the grading evidence. The timed solver was required to make an accurate decision and supply a key for SAT.

| Distinct inputs | SATLIB | Mixed | Parity | Total |
| --- | ---: | ---: | ---: | ---: |
| Available | 2,000 | 80 | 80 | 2,160 |
| [Note 14, first pass](../choices/) | 0 | 42 | 60 | 102 |
| [Note 15](../repetition/) | 0 | 0 | 2 | 2 |
| [Note 16, first order](../interfaces/) | 0 | 7 | 74 | 81 |
| [Note 17, rewrites with tables](../safe-moves/) | 1,948 | 43 | 74 | 2,065 |
| [Note 17, parity keys](../safe-moves/odd.py) | 0 | 0 | 40 | 40 |
| Union of these passes | 1,948 | 46 | 80 | **2,074** |
| Including follow-ups | 1,948 | 60 | 80 | **2,088** |
| [Unified](../../benchmarks/unified/) | 2,000 | 80 | 80 | **2,160** |

### Where the nine additional decisions came from

Relative to the 2,065 rewrite-and-table decisions, Note 14’s initial pass contributes six additional decisions. Three are mixed locks and three are impossible parity locks. The parity-key procedure supplies three more solvable parity cases. The first-order table and repeated-block results overlap these decisions entirely. This explains why adding the individual row totals would overcount.

Note 14’s exact rank follow-up and Note 16’s alternative order diagnostics take those studies from 102 to 130 and from 81 to 92 decisions respectively. Together they add 14 distinct decisions beyond the first-pass union. The Note 16 order search can be exponential. Its results have a separate column so that a diagnostic result never becomes a claim about a polynomial-time algorithm.

### Which engineering change merits a closer look?

The [separate pilot comparison](../../benchmarks/reuse/) tried a repeated-block pass after 128 main splits. It preserved all 2,440 decisions and switched methods on ten inputs. Seven impossible variants of one 89-dial family favored this switch. A single clause change made the family solvable and the advantage mostly disappeared. The 2,160 archived inputs never crossed the threshold. The next test for a routing rule is a preselected, unseen set of solvable and impossible pairs with matching size. Measure all discovery and fallback costs.

## Mathematical formulation

[Note 14](../choices/PROOFS.md) measures **rank**. [Note 15](../repetition/PROOFS.md) measures **private block size**, limiting each block to two external neighbors. [Note 16](../interfaces/PROOFS.md) measures **interface width**. [Note 17](../safe-moves/PROOFS.md) asks how difficult it is to **prove a replacement safe**. Each has a different condition under which it can make progress.

The common question is whether some discoverable representation permits a decision in $\mathrm{poly}(N)2^r$ time with $r\le c\log_2N$ on every input of length $N$. This bound would imply polynomial time including impossible instances. The counterexamples concern specific representations or proof rules. None gives a lower bound on all algorithms.

**An example of the distinction.** On the [128-dial lock](../safe-moves/examples/lock128.cnf), a search found one key in 221 nodes. A different search identified 121 forced values. Given all 50 verified keys, an exhaustive check found 15,637 safe replacements, of which 996 change at least one key. The limited proof method certified zero from the clauses. Finding one key, recognizing a value common to all keys and proving a proposed rewrite safe are different computational tasks.

## The remaining 72

The [remaining cases](remaining.csv) contain 52 SATLIB and 20 mixed formulas. The archived labels establish that 63 have keys and nine are impossible. This is a targeted development set selected after inspecting outcomes. It would be biased as an unseen benchmark. An `OPEN` or `OUTSIDE` entry means the particular procedure gave no answer. `proved above cap` concerns the Note 16 representation and budget. Every row has a Unified decision.

## Reproduce

Run from the repository root with Python 3.12, assertions enabled. No external SAT library is needed.

```sh
python -B experiments/combined/check.py
python -B benchmarks/compare_unified.py
python -B demo.py 17
```

The first command recomputes the four CSVs in memory and compares their exact contents with the tracked files. The second verifies the full ten-way log, checks the reference evidence and reconstructs the original benchmark tables. The third checks the 128-dial proof, all 128 settings and all 32,768 maps from the example. To rebuild the entire deterministic follow-up and audit the separate pilot on Linux or WSL with a C++17 compiler supporting 128-bit integers, run

```sh
python -B experiments/combined/check.py --full --jobs 4
```

The replays use temporary directories and leave archived timings intact. To intentionally refresh only the four joined CSVs from the checked records, pass `--write` to the combined checker. Its scope is limited to the 2,160 shared IDs. It excludes the extra controls in Note 14, the larger constructed tests, the new random samples and the extra pilot formulas.

## Column guide

Each record in [cases.csv](cases.csv) uses the same ID as the [input manifest](../../benchmarks/data/manifest.csv). The checker validates each normalized input against its SHA-256 digest, compares labels and dimensions, checks coverage of all IDs and verifies available keys. The two follow-up columns retain the first answer for cases that required no additional work.

| Fields | Source |
| --- | --- |
| `expected`, `unified` | [Labels](../../benchmarks/data/labels.csv), [independent rerun of Unified](../interfaces/data/unified.csv) and [timing log](../../benchmarks/unified/competition/results/runs.csv.gz) |
| `rank`, `rank_followup` | [First pass](../choices/data/archive.csv) and [58 follow-ups](../choices/data/followup.csv) |
| `blocks` | [Block elimination](../repetition/data/archive.csv) |
| `tables`, `table_diagnostic` | [Initial order](../interfaces/data/archive.csv) and [order analysis](../interfaces/data/classification.csv) |
| `rewrite_tables`, `parity_key` | [Strongest local pass](../safe-moves/data/cases4.csv) and [parity candidate search](../safe-moves/data/odd.csv) |
| `capped_union`, `expanded_union` | Earliest definite answer among the listed passes, then including the follow-ups. All returned answers must agree. |
