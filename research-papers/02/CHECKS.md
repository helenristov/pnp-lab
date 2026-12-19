# Computational verification for Projective 3-SAT

These files accompany Helena Ristov’s LockLab working paper, pending review. The programs use Python 3.10 or newer and its standard library. They need no network access, external SAT solver, LaTeX installation or separate input file.

## Reproduce the results

Extract the complete archive. In the directory containing `verify.py`, run

```sh
python3 verify.py
```

On Windows, `py -3 verify.py` also works if the selected interpreter is at least Python 3.10. Run with assertions enabled. The command starts eight programs, checks their exit statuses and compares their complete standard output with the transcripts in `expected/`, ignoring platform line endings. A mismatch prints a difference and stops the run. The expected last line is

```text
All 8 verification programs matched the recorded output.
```

Each program can also run separately, for example `python3 check_mixed.py`. The mixed-clause enumeration can take several seconds without printing anything. No program needs to modify its inputs.

## What the checks establish

| Program | Scope |
| --- | --- |
| `audit.py` | Runs `geometric_check.py` and `hand_seed.py`. Checks normalization on all 67,341 ordered lists of zero, one or two clauses on three declared variables, including empty clauses and repeated or complementary literals. The 538,728 assignment comparisons use bit masks. Also checks zero-variable boundary cases and 18 structural examples for each block. |
| `check_examples.py` | Evaluates all lines on the consistently copied assignments in five original examples. Across 96 source assignments the respective model counts are 7, 6, 36, 1 and 0. |
| `check_layout.py` | Tests the fixed-size placement, signed copies and edit accounting. It checks rigid examples through 32 clauses, 64 signed pairs and 4,096 signed quadruples on a common support, 600 generated cases with seed 90210, and five boundary examples. For cases with at most nine occurring input variables it also checks every assignment on the induced active clauses. |
| `check_blocks.py` | Joins assignments on three hyperplanes, retaining 92 intact pairs on 51 shared patterns. It examines all 3,342,336 combinations of those patterns and 16-bit marker rows, verifies a preliminary cover estimate, and tests the single shared sign change. |
| `check_equality.py` | Verifies the shared deletion maxima, exceptional masks, inclusion chains, extra rows, offset differences and small numerical inequalities used in the strict and single-clause lower bounds. |
| `check_one_clause.py` | For each of eight source signings, checks all eight readout rows against all 43,435 lines in the 511-point construction. The intact blocks and remaining forces determine every other bit. |
| `check_capacity.py` | Checks least rows, optional offsets and all 5,400 single mixed deletions on the 45 retained patterns. Verifies the charge arithmetic and uses exact rational bounds on logarithms for the asymptotic coefficient and three rounded finite examples. |
| `check_mixed.py` | Verifies the mixed-clause cover estimate of at most `2^q` families for every feasible shared pattern and each edit count from 1 to 15. The intact case uses a least row. For 16 or more edits, singleton rows suffice. |

### Sign and mask conventions

The 155 digits in `geometric_check.py` give the original 31-point signing. The triples are sorted lexicographically as increasing integers whose XOR is zero. A digit records the negative positions with weights 1, 2 and 4. An assignment violates the clause exactly when the true positions on the line equal the negative positions. The shared point with label `a` uses bit `a-1`. Marker offset `a` uses bit `a` of a separate 16-bit mask. Mixed line positions are numbered from zero after extracting the 120 mixed lines in their original order.

The 31-point count checks 920 compatible triples of local rows and finds only zero. The alternative 63-point construction checks the 651 signed lines, rules out all 15,309 nonempty pair patterns for a putative true axis point and checks 1,792 individual fiber rows after fixing the axis to zero. The edit bounds use the 31-point construction throughout.

### Reading the mixed-clause transcript

The eight initially Horn patterns admit a direct argument by splitting each new constraint. The other 43 patterns give 645 trees for the 15 edit counts. Each `q` row in `expected/mixed.txt` reports visited nodes, leaves settled by residual weights, leaves settled by a chain partition, leaves needing explicit replacement checks, and the number of replacement lists tested at those last leaves.

There are 7,529 nodes total. Of the leaves, 3,689 close by weights, 374 by a joint chain partition and 24 by testing 980 replacement lists. Each list chooses an automatic clause or one of four forbidden binary assignments per selected position. The paper proves why these cases suffice for the full set of edit locations and signs.

### Scope and provenance

The scripts check finite claims and test example encodings. The general reductions, absence of other extensions, lower-bound case analysis, and the argument for arbitrary input sizes use the mathematical proofs in the paper. A passing transcript does not replace their review.

The original example data and signing derive from [LockLab’s original encoder](https://github.com/helenristov/pnp-lab/blob/ed2a99bb36a6c4acde42eabecb58add5ecf6db9e/experiments/safe-dial/geometry.py) and [Note 03](https://github.com/helenristov/pnp-lab/blob/ed2a99bb36a6c4acde42eabecb58add5ecf6db9e/papers/LockLab-Note-03.pdf). For an optional comparison, `audit.py --repo` accepts a path to that revision’s trusted `experiments/safe-dial` directory and imports its encoder. The optional `--note-text` flag accepts plain text extracted from Note 03 using `pdftotext -layout`. Neither option is used by the standard verification command.
