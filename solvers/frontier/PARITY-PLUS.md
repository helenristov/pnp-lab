# Method 10 · Parity plus multiple clauses

**31 December 2026 · Experimental implementation pending independent review**

[Recognizer](parity_plus.py) · [Projection checker](projection_check.py) · [Tests](tests/test_parity_plus.py) · [Original rule](PARITY-ONE.md) · [Results and verification package](multi-clause/)

Frontier decided **all 80 Mixed formulas in the main benchmark**. The additional 100 growth samples brought the total to **120 of 180**. The remaining 60 exceeded the fixed dimension cutoff. We obtained independently checked reference answers for all 180.

**[Follow-up · 180/180 Mixed records certified](bounded-mixed/).** The optional bounded backdoor produced 19 SAT assignments and 41 UNSAT refutations for the 60 direct declines below. This separate procedure uses the full graph dimension. The direct projection cutoff and benchmark results are unchanged.

## What changed in direct Frontier?

| Run | SAT | UNSAT | UNKNOWN | Decisions |
|---|---:|---:|---:|---:|
| Original method 10 | 325 | 220 | 2,310 | 545 / 2,855 |
| Extended method 10 | 380 | 245 | 2,230 | **625 / 2,855** |

All 545 earlier decisions were preserved. Each new decision was on a Mixed record. Seven previously decided repository records now use method 10 in place of bounded elimination. Four of the seven have a different valid satisfying assignment. These seven add no coverage. The 625 checked records represent 584 distinct ordered input hashes.

## Where the cutoff applies

Each row covers 20 Mixed inputs. Only the first four rows are included in the 2,855-record benchmark. The two rightmost columns use separate, independently checked Z3 evidence for all 180.

| Edge variables | Extra clauses | Rank | Cutoff | Frontier SAT | Frontier UNSAT | UNKNOWN | Reference SAT | Reference UNSAT |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 24 | 42 | 9 | 26 | 17 | 3 | 0 | 17 | 3 |
| 36 | 63 | 13 | 27 | 14 | 6 | 0 | 14 | 6 |
| 48 | 84 | 17 | 28 | 12 | 8 | 0 | 12 | 8 |
| 60 | 105 | 21 | 29 | 12 | 8 | 0 | 12 | 8 |
| 72 | 126 | 25 | 29 | 12 | 8 | 0 | 12 | 8 |
| 84 | 147 | 29 | 30 | 12 | 8 | 0 | 12 | 8 |
| 96 | 168 | 33 | 30 | 0 | 0 | 20 | 6 | 14 |
| 108 | 189 | 37 | 31 | 0 | 0 | 20 | 6 | 14 |
| 120 | 210 | 41 | 31 | 0 | 0 | 20 | 7 | 13 |
| **Total** | | | | **79** | **41** | **60** | **98** | **82** |

The projection bound is the test. Variable count alone cannot predict eligibility. A much larger graph whose extras mention only three edges has projection rank at most three. The results for 84 and 96 variables bracket the observed change in these samples only.

## Why the restricted rule works

The original graph rule handles one extra clause using the total charge and a spanning tree. The extended rule keeps that fast path. It then groups proper triples by their unsigned support, using each clause's signs to recover its forbidden assignment. Four distinct patterns excluding one parity give a signed XOR equation. We consume exactly one copy of each pattern, retaining every other occurrence. Any additional complete parity block is itself a valid equation.

The new path requires at least 18 proper triples, at least four recovered blocks, at least two block incidences per core variable, and no extra variables outside the core. Ordinary graph parity without additions stays with the affine method. These syntactic tests also admit some non-graph affine cores. The proof below uses only the checked equations and covers every admitted case.

1. If elimination produces a contradiction, trace its source equations and return an XOR refutation. This case needs no pattern enumeration.
2. Otherwise the core models form an affine space over GF(2). Compute a base point and a basis of differences. Let S contain exactly the variables touched by the remaining clauses. Keep full directions whose restrictions to S are linearly independent and span the projection. If their count is r, the projected affine space has exactly 2<sup>r</sup> patterns.
3. For the component, let N be its canonical DIMACS length in bits, using the declared variable count, one header and one newline-terminated row per clause. Accept enumeration only if r ≤ ⌊2 log₂ N⌋. Compute the integer cutoff as the bit length of N squared minus one. Above the cutoff the rule declines before examining a pattern. Other direct methods can still try the component.
4. Every pattern has a full lift because the retained directions came from the full core. Two lifts agree on all added clauses. Checking one representative per pattern therefore suffices. The solver uses packed Boolean columns for batches of up to 131,072 patterns. A surviving bit gives a full assignment. If none survives, the projection is exhausted.

The number of patterns is at most N². Each requires at most polynomial work, and elimination and projection are polynomial as well. The N² limit applies to the pattern count only. There is no quadratic runtime claim. As elsewhere in Frontier, materializing a key costs at least the declared variable count. For the graph family each variable is present in the input.

For k extra triples the rank is at most 3k. In particular, 3k ≤ ⌊2 log₂ N⌋ is sufficient for this fixed implementation, and smaller rank can admit many more clauses. Any fixed constant multiplying log N gives a polynomial enumeration bound in the mathematical argument. The release uses the specific factor 2. The unrestricted Mixed generator has no family-wide guarantee from this test.

## Evidence and independent verification

SAT keys must satisfy every original clause. For projection UNSAT, the solver provides signed source clauses as reverse unit propagation (RUP) lemmas, the block supports and charges, the added clauses, rank and pattern count. This handles residual components shortened by propagation. The checker verifies the RUP prefix against the original input and establishes membership of all required sources. A refuted subformula suffices.

The independent checker eliminates hidden variables first and derives affine forms for the visible variables. It checks the rank and original input budget before enumerating the resulting patterns in its own coordinate order and batches of up to 65,536 bits. It accepts only when no pattern survives. It imports no solver code. The adaptive tree accepts projection certificates at its root only. They cannot serve as ordinary clauses under branch assumptions.

A separate Z3 4.13.3 run produced the 98 SAT keys and 82 refutations in the reference columns. Every key satisfied its original input. All 82 final proof files passed drat-trim in forward RUP-only mode. Three initial proof exports failed replay. They were discarded and regenerated with seed 1 on unchanged formulas, with the same checker settings. The three affected records were mix-108-02, mix-108-06 and mix-120-12, all beyond Frontier's cutoff.

## Running the method

From the repository root, run the following commands with Python 3.12 and assertions enabled.

```sh
python3 -B solvers/frontier/tests/test_parity_plus.py
python3 -B solvers/frontier/tests/test_parity_one.py
python3 -B solvers/frontier/measure.py --workers 4
```

The default order replaces the one-clause slot with PARITY_PLUS immediately after affine recognition. Use ONE_CLAUSE_ORDER or the --one option for the earlier pipeline. To isolate the extended method use solve(n, rows, order=(PARITY_PLUS,), probing=False, autarky=False, decompose=False). Initial unit propagation still runs.
