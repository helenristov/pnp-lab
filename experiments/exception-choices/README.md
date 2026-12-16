# LockLab Note 18 · Many exceptions, few choices?

Research draft for review · 15 December 2026. The material here is separate from the published Unified solver. See [the research paper](../../papers/LockLab-Exception-Choices.pdf) and [the mathematical appendix](THEORY.md) or its [offline MathML edition](Proofs.html).

**On the featured lock, seven free dials determine the status of 545 parity equations.** Every one of the 50 working keys has 210–222 exceptions. A bounded search from the clauses found the seven dials before checking the final 128 candidates. That discovery took 1,939 nodes. The earlier direct method found one key in 221. The seven-bit description explains all solutions. The results supply no speed or complexity guarantee for general 3-SAT.

An exception means an even number of true literals in a clause. It is harmless if exactly two are true. Zero makes the clause false. Every candidate must be checked. The algebraic decoder is one-sided. OPEN never means impossible.

[Project overview](../../README.md) · [Note 19](../overlapping/) · [Reproduction guide](../../RUNNING.md#notes-18-and-19)

## Start with the 128-dial example

Use Linux, Python 3.11 or newer and a GNU C++17 compiler. No Python packages are required to run the experiments. Run from this study directory. Use one command per line.

~~~sh
python3 -B example.py
python3 -B algebra.py results/trial-marked.cnf
python3 -B algebra.py results/trial-unmarked.cnf
python3 -B audit.py
~~~

The first command recreates the [map](results/map.json) directly from seed 17012809 and overwrites only that generated map. The next two commands try the same mask rule on matching and displaced exceptions. They should return SAT and OPEN. The parser assumes one strict triple per line with a trailing zero. The cap is floor(log₂ N), with N the bit length of the file. On higher nullity, the shortcut tries just the zero-free-bit representative. On the full-rank planted trials the two settings of the cap have identical behavior.

## Verify without overwriting saved results

~~~sh
python3 -B replay.py --jobs 4
python3 -B replay.py --full --jobs 4
~~~

Default replay checks the stored search trees with a separate C++ verifier. It recalculates the counts, affine dimensions, candidate volumes and featured example. Full replay additionally regenerates the search certificates, cuts and controlled trials. Both use temporary directories. To include the [2,160 benchmark inputs](../../benchmarks/data/) in the comparison, pass the root of this checkout as shown below.

~~~sh
python3 -B replay.py --full --jobs 4 --repo ../..
~~~

This final command regenerated all 19 scientific outputs. Compare compressed files on their decompressed bytes. Use SHA256SUMS.txt to check the study files. The input file [note17-budget.csv](results/note17-budget.csv) comes unchanged from [Note 17](https://github.com/helenristov/pnp-lab/blob/8c4a30269f8fe97ae03b07d02e62ebfed6d62f82/experiments/safe-moves/data/budget.csv). Regeneration verifies all 328 DIMACS hashes before accepting their certificates. The archive input hash is also checked. The optional typesetting script uses ReportLab, Matplotlib, Inter Regular and Bold and DM Mono Regular. Set LOCKLAB_FONTS to their directory if necessary and run python3 -B paper.py. The published PDF is in the repository’s papers directory. The default rendering goes to build/. Open Proofs.html in a recent browser to read the equations offline. The optional proof_reader.py script rebuilds that file with Pandoc.

## What the two search procedures measure

The 280 random inputs at 32–128 variables and 48 at 160–256 variables recreate Note 17. Each row independently samples a triple of distinct variables and uniform signs. There are approximately 4.26 clauses per variable. These 328 instances are separate from the older ten-solver benchmark. The two new experiments on them answer different questions.

| Procedure | SAT | UNSAT | OPEN | What is counted |
| --- | ---: | ---: | ---: | --- |
| Bounded branches and partial assignments | 172 | 128 | 28 | At most n² discovery nodes plus the terminal candidate work |
| Larger diagnostic traversal | 186 | 142 | 0 | All models, using a cap of n³ tree nodes and a cache on small residuals |
| Structural mask, with or without two corrections | 0 | 0 | 328 | One-sided algebraic witness search |

These caps are implementation budgets. Exceeding them cannot be treated as UNSAT. The larger traversal completed on this finite set. Tree size alone omits work per node, cache handling and verification. An n³ node cap does not prove that future inputs will fit. The older direct test decided 319 within 2n² nodes per formula. No timings here are directly comparable with the Unified competition.

**Bounded cover.** cut.py runs frontier.cpp on each formula. It branches on a variable with the highest weighted occurrence count in unsatisfied clauses, with weights eight for current binary clauses and one for triples. It uses unit propagation and stops at q = floor(log₂ N) unset dials. It visits at most n² nodes. When necessary it splits a free dial to maintain uniform width even if all clauses are satisfied. An incomplete tree is discarded. reduce.py finishes deterministic propagation in each remaining cube. Disjoint pieces are enumerated via bit-parallel local truth tables. The full experiment reproduced all complete counts with and without this final propagation. Every finished answer agreed with the exact traversal. See [cuts](results/cuts.txt.gz), [shrunk pieces](results/pieces.txt.gz) and [final statistics](results/refined.csv).

**Exact diagnostic.** produce.py runs cover.cpp. The separate verifier verify.cpp tracks the number of non-false literal positions per clause and checks unit consequences. A zero tree token means a contradiction, −1 means every clause is satisfied, a positive token is a branch on that dial in true/false order, and −2−j reuses the completed residual from zero-based preorder position j. Reuse requires equality of the active signed literal sequences. Outside free variables contribute a power of two. The search and verifier have separate propagation code. The stored trees use this checker’s own format. Counts in the verifier use checked unsigned 128-bit arithmetic, with the verifier limited to 256 dials. It rejects overflow.

**Affine dimensions.** Each successful cube contributes one point and a unit vector per freely varying dial. Add the difference between its point and the first point to a binary basis. At a cache hit all directions on the active variables have already contributed. Their span was included previously because any changes within that residual can occur with the same outside assignment. The verifier therefore adds one representative at the new outside assignment and its independent free directions. analysis.py checks the rank of A and projects the basis through A. All 328 matrices have full column rank, so the count of valid exception patterns equals the key count, and both have the same affine dimension. The diagnostic computation is retrospective. It never supplies a hint to either discovery algorithm.

**Independent checks.** audit.py uses truth tables on all 256 subsets of the eight signed triples on three dials plus 256 further small formulas. It tests the rank, masks, minimum remaining discrepancy up to two, all key counts and certificate summaries, and rejects a deliberate false claim. It also tests the row gadget and six connected cycle sizes and checks the 128-row selector table. This automated cross-check is separate from mathematical peer review.

## Results and reproduction map

| Evidence | Where to inspect |
| --- | --- |
| Counts by size, exact results and input hashes | [counts.csv](results/counts.csv), [census.csv](results/census.csv) |
| Exact proofs and computed affine bases | [trees.txt.gz](results/trees.txt.gz), [hulls.jsonl.gz](results/hulls.jsonl.gz) |
| Seven selector bits, all 128 settings, all 545 equations | [Formula](results/lock128.cnf), [table](results/lock128.csv), [rows](results/lock128-rows.csv), [expressions](results/map.json) |
| Recognizable locations versus random locations | [controls.csv](results/controls.csv), [generator](controls.py), [decoder](algebra.py) |
| Two additional errors outside the mask | [leakage.csv](results/leakage.csv), [random-two.csv](results/random-two.csv), [implementation](stress.py) |
| Older benchmark, evaluated separately | [archive.csv](results/archive.csv) |

Of 186 solvable random formulas, 69 had affine dimension at most q and 141 had at most 2^q distinct patterns. The latter is a counting test. It gives no cheap indexing procedure. The bounded procedure obtained a single affine cover of dimension at most q on 52 and a possibly nonlinear union with at most 2^q candidates on 79. The rest may need a larger constant, a different representation or more work. These finite counts do not establish an asymptotic trend.

The nine previously unresolved formulas were 17025600, 17025601, 17025603, 17025604, 17025605, 17025607, 17025608, 17025610 and 17025611. All nine were proven impossible using 2,640,221 nodes in total. None of their proofs used a cache reference. All 28 cases that exceeded the smaller budget split evenly between SAT and UNSAT.

## Controls and interpretation

The 30 raw planted base instances have 32, 64, 128, 256 or 512 dials. Every base has four related variants, using the same signed relabeling, row and literal permutations. The mask is computed from unsigned incidence degrees. The positive arm deliberately places exceptions within that mask. The matched negative arm randomly chooses a disjoint collection with the same number of exceptional rows and no requirement to lie within the mask. A third control chooses uniform satisfying signs at the planted key. The all-odd arm tests the original consistency shortcut. Finite raw examples omit cycle deletion and do not establish the theoretical lower bound. No control instance was passed to the solver with its planted key or intended answer.

A separate 16-base experiment uses new seeds at 128 dials. Each pair of visible and hidden candidate sets is disjoint and each has 16 rows. Moving 0, 1, 2, 3, 4, 8 or 16 exceptions outside the mask yields seven presentations per base. The decoder checks one pattern with at most two discrepancies beyond the mask and one canonical lift. The original and extended solvers respectively recovered 16 and 48 of the 112 keys. The extended method recovered none on the 64 variants with three or more outside exceptions. This designed sensitivity check cannot estimate population accuracy.

**Follow-up.** [Note 19](../overlapping/) tests overlapping exception patterns and the effect of retaining individual signs. The 128-dial example already rules out every disjoint mask plus two errors. Any proposed method must also pass impossible inputs and the fixed-pattern hardness test in the [appendix](THEORY.md).
