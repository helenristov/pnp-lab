# LockLab · How many bits must we branch on?

**Mathematical formulation** · [Combined evidence](../combined/) · [All 19 papers](../../README.md#4-research-papers-by-focus-area) · [Run from the repository root](../../RUNNING.md#notes-14-to-17)

**Research note 14 · 15 December 2026 · Exploratory draft for review**

[Illustrated paper](../../papers/LockLab-Logarithmic-Choices.pdf) · [Full proofs and literature](PROOFS.md) · [Earlier Unified study](https://github.com/helenristov/pnp-lab/tree/a0ae5e7474a4bf48d20ac6577c2b7d2af68aa306)

Can we decide every 3-SAT formula by searching only $O(\log N)$ bits, including the work of finding the reduction? In full generality, this question is equivalent to P = NP. This study proves a guarantee and a limitation for one concrete method. It leaves the general question open.

## Try three locks

Run these commands inside `experiments/choices` with Python 3.12. No installation or network access is needed for these examples.

```sh
python -B choices.py examples/rank-2-no.cnf
python -B choices.py examples/rank-10-yes.cnf
python -B choices.py examples/two-by-two.cnf
python -B -S summarize.py
```

| Example | What to look for |
| --- | --- |
| `rank-2-no.cnf` | Two bits give four failed trials. `UNSAT` proves this lock impossible. |
| `rank-10-yes.cnf` | Ten bits fix 1,023 switches on 3,102 dials. `SAT` includes a checked key, printed in dial order. |
| `two-by-two.cnf` | This solvable 116-dial grid gives `OUTSIDE`. The first pass selected rank 60 against a cap of 13. Even the lower bound of 16 in the proof exceeds this cap. |

`OUTSIDE` means this capped attempt made no SAT decision. A first-pass refusal alone does not exclude a better cover. The exact follow-up searches for a cover under the same cap on a specified set of archived cases. **The prototype reports UNSAT only after a linear contradiction or after every setting of a valid cover fails its 2-SAT check.**

For your own input, use a DIMACS `p cnf` header, one-based densely numbered variables and clauses of width zero through three with distinct variable IDs per clause. End each clause with zero. Remove unused IDs first. The solver recomputes $N$ from the canonical ASCII serialization including its header, single spaces and LF line endings. The default cap is $h=\lfloor\log_2 N\rfloor$. Use `--cap 8` to request a different limit. `--uncapped` may require exponentially many trials. Avoid using that option on the grid example. Keep Python assertions enabled for all experiments.

## What the algorithm counts

1. Detect necessary XOR equations from groups of signs on a triple, opposite padded literals, complementary binary clauses and units. A linear contradiction ends the computation.
2. Use elimination over the binary field to express each dial in free coordinates. Cover every three-literal clause by at least one fixed dial. The rank of the selected coordinate vectors is the number of independent bits to enumerate.
3. For each setting of these bits, restrict the original formula and solve its remaining 2-SAT instance by strongly connected components. Check every returned key against the original clauses.

Let $\kappa$ be the minimum such rank for the chosen equations. The polynomial construction finds a rank $r$ satisfying

$$
\kappa\le r\le3\kappa,
\qquad T(N)\le\mathrm{poly}(N)\,2^{3\kappa}.
$$

Thus $\kappa\le c\log_2N$ suffices on any family where this holds for fixed $c$. The grid construction in [the proof](PROOFS.md) forces linear rank in the original dial count, even granting all valid affine equations on solvable inputs. A rewrite preserving only whether a key exists can bypass this restriction.

## Evidence and limits

| Archived family | Inputs | First pass decided | Additional by exact search | Outside |
| --- | ---: | ---: | ---: | ---: |
| Parity | 80 | 60 | 10 | 10 |
| Mixed | 80 | 42 | 18 | 20 |
| SATLIB | 2,000 | 0 | 0 | 2,000 |
| **All** | **2,160** | **102** | **28** | **2,030** |

The 130 decisions agree with the archived labels. There are 73 checked keys, 40 direct linear contradictions and 17 other impossibility decisions. Finding the qualifying covers or ruling them out took 142,654,431 states across the 58 exact follow-ups. Every SATLIB case has a recorded packing of 15 disjoint clause supports, exceeding its cap of 14 for this extractor. This measures coverage at $c=1$. The general limitation comes from the growing counterexample, independently of this sample. The full Unified solver used additional rules and search in its earlier benchmark. This experiment changes neither Unified nor its published timings.

The 50 constructed runs include renamings and reordered variants of related cases. The 3,260 small tests compare with exhaustive truth tables. Of these, 2,755 allowed a separate brute-force check of minimum rank. The others had inconsistent extracted equations. The square test checked all 307,286 pairs across 256 solvable grids, with four assignments per pair. Those 1,229,144 checks may reuse assignments. The square witnesses use known source keys to verify the proof construction. The solver gets only the formula.

## Reproduce the results

For the self-contained tests, run

```sh
python -B -S replay.py
```

This regenerates the five examples and compares them and the three portable result files byte for byte. `summarize.py` separately checks totals in the supplied tables. For the archived inputs and the native Unified cross-check, use Linux or WSL, Python 3.12 and a C++17 compiler called `c++` with 128-bit integer support. Point to this checkout. The replay verifies the required hashes without using the network.

```sh
python -B -S replay.py --repo ../..
```

Full replay checks four source hashes in `data/provenance.txt`, uses a temporary build directory and compares all eight result files and five examples. To verify just the packing certificates or rerun the structured follow-up separately, use

```sh
python -B -S packing.py --repo ../..
python -B -S followup.py --repo ../..
```

The latter runs 539 small threshold cross-checks before the archive search and writes `rerun/followup.csv`. The C++ threshold helper is limited to 63 variables. The separate Unified check supports at most 128. Neither limit is part of the mathematical result.

## Guide to the files

| File | Contents |
| --- | --- |
| `choices.py` | Extractor, affine coordinates, greedy cover, optional second cover from XOR rows, 2-SAT completion and command line |
| `study.py` | Small truth-table tests, exact small optima, constructed examples and first archive pass |
| `packing.py` | Generator and verifier for 15 disjoint supports on each random formula |
| `followup.py` and `rank.cpp` | Exact threshold search for a cover. Python checks successful spans and decides their trials |
| `faces.py` | Grid constructor, verification of all 32 local truth patterns, shared backgrounds for pairs, optional Unified check |
| `data/small.json` and `data/growing.csv` | Exhaustive test counts and 25 solvable plus 25 impossible structured runs |
| `data/archive.csv` | First pass on 2,160 cases followed by 100 bridge and 34 stress controls. The controls are excluded from the main table |
| `data/followup.csv` | Replacement outcomes keyed by `case` for the 58 structured refusals. `nodes` counts discovery states, `selected` gives basis dial IDs |
| `data/packings.csv` | Triples of unsigned dial IDs verifiable against each formula |
| `data/faces.csv` | Solvable grids, pair counts and SHA-256 of the concatenated 11-corner witnesses in lexicographic pair order. `degree2_dimension` counts multilinear monomials through degree two |
| `data/unified.csv` | Separate Unified cross-check on 256 grids within the native size limit, including one impossible case |

In the trial files, `eq` counts extracted rows before elimination, `nullity` counts free coordinates, `rounds` is the greedy lower bound, `basic` is the greedy rank, `rank` counts bits selected, `pinned` counts dials they fix and `attempts` counts binary trials. `certificate` in `archive.csv` applies only to the first pass. The value `proved above` means the greedy lower bound already exceeds the cap. In `followup.csv` a refusal retains the initial candidate rank because no cover under the cap exists. It does not report the optimum.

## Rebuild the paper

The PDF and its sources are included. Only rebuilding the illustrated note needs ReportLab and fonts. The renderer was tested with ReportLab 4.4.10 and the [static fonts listed for the earlier notes](https://github.com/helenristov/pnp-lab/blob/a0ae5e7474a4bf48d20ac6577c2b7d2af68aa306/papers/source/README.md). Set `PNP_FONTS` to their directory or install them under `fonts/`. See `typeset.py` for filenames. Run `python -B paper.py` to write `build/LockLab-Logarithmic-Choices.pdf`. The layout and font loader adapt the previous LockLab note.

The analytical results are presented for independent review. No claim of novelty or resolution of P versus NP is made.
