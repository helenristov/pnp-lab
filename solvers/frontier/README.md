# Testing the flagship solvers on known 3-SAT families

**Experimental · December 2026 · pending independent review**

**[Mixed · 220/220 certified](mixed-144/)** · 114 SAT and 106 UNSAT. The [released bounded backdoor](bounded_mixed.py) certified 200 inputs through 132 variables. A separate trial with twice the leaf budget certified all 20 at 144 variables. The guarantee covers admitted graphs. A polynomial-time decision guarantee for [every permitted Mixed formula](../../README.md#mixed-scope) would imply **P = NP**.

[144-variable report](mixed-144/LockLab-Mixed-144.pdf) · [Combined results](mixed-144/combined-220.csv) · [Verification ZIP](mixed-144/LockLab-Mixed-144-Checks.zip) · [Original depth study](mixed-depth/)

**[Earlier Mixed study · 180/180 certified](bounded-mixed/)** · Direct method 10 certified 120 inputs. The bounded backdoor supplied the remaining 19 SAT assignments and 41 UNSAT refutations. The depth study rechecked these inputs and added 40 larger ones.

**[Method 10 with multiple clauses](PARITY-PLUS.md)** certified 120 of the 180 Mixed formulas directly. These include all 80 original Mixed inputs, which raised direct benchmark coverage from 545 to **625 of 2,855**. The 60 additional backdoor cases are outside that benchmark. [Compare all 23 families](results/multi-families.csv) · [Reproduce the direct results](multi-clause/)

**[Original one-clause release](PARITY-ONE.md).** Parity plus one clause decided **160 of 160** controlled formulas, up from 84. The full benchmark contains no raw instances of this family. The direct pipeline retained all **545 of 2,855** checked decisions. [Compare all 23 families](results/ten-families.csv) · [Verify the controls and benchmark](ten-methods/)

**[Nine-method baseline](NINE-METHODS.md).** Majority voting added two SAT assignments to the 2,855-record benchmark. Direct coverage rose from 543 to **545 checked decisions** with no losses. Spectral refutation added four UNSAT decisions in a separate 90-input dense experiment. [Compare all 23 families](results/nine-families.csv) · [Download and reproduce the checks](nine-methods/)

Native-SCC and Unified-SCC, including their search engines, were run on
2,855 formulas from 23 families, with a 10-second limit per call.

**Combined coverage reached 2,855 of 2,855 records (1,539 SAT and 1,316 UNSAT).** The flagships answered 2,842, and the Frontier pipeline added seven cases both flagships skipped. A [separate Glucose3 run](completion/) resolved the six remaining inputs with two checked assignments and four verified refutations. The historical seven-method Frontier run produced 543 decisions and 2,312 `UNKNOWN` outcomes. The historical tables below preserve each solver’s original results.

**All 5,403 flagship answers were correct and supported by checked evidence** across 2,842 of the 2,855 benchmark records. Both solvers answered 2,561 of those records and agreed on every one. Neither timed out or crashed. Skipped inputs are excluded from the accuracy totals.

| Solver | Checked SAT witnesses | Proof-backed UNSAT | Correct / answered | Skipped |
|---|---:|---:|---:|---:|
| Native-SCC | 1,534 | 1,308 | **2,842 / 2,842** | 13 |
| Unified-SCC | 1,402 | 1,159 | **2,561 / 2,561** | 294 |
| **Combined calls** | **2,936** | **2,467** | **5,403 / 5,403** | **307** |

The original comparison matched 216 Native-SCC and 67 Unified-SCC UNSAT answers to checked proofs. The [consolidated review](consolidated/) covered the remaining 1,092 shared records. Independent proofs establish the answers on these inputs, without certifying every step of the released engines.

* **No timeouts or crashes.** Median times were 0.4–7.3 ms per family. The
  slowest single call took 0.24 seconds.
* **Formulas outside the engine limits were skipped.** Native-SCC accepts up
  to 256 variables and Unified-SCC up to 128, with at most three literals per
  clause. Native-SCC skipped 13 formulas and Unified-SCC skipped 294.
* **Random 3-SAT at ratio 4.26.** Native-SCC median search nodes rose from 10.5 to 11,277 over 50–250 variables. An exponential fit to the nine medians doubles every 19.8 variables. [Investigation and verification package](ratio-4.26/) · [Corrected backdoor measurements](BACKDOORS.md)

## Matching archived and current inputs

The ordered JSON encoding of `[n, clauses]` with compact separators is hashed with SHA-256.
The digest column in `results/runs.csv` was added retrospectively after replaying all
2,855 records and checking all decided cases. The original timing fields are unchanged.
These hashes bind future comparisons to this reconstruction. They cannot establish
what bytes a historical run read. Regenerate older, digest-free ledgers with
`python3 solvers/frontier/measure.py --legacy` before using them with the flagship runner.
The join assumes a trusted results file. A digest alone does not authenticate a verdict.

## How answers were checked

* **SAT ("here is a solution"):** the returned assignment is checked against
  every clause of the original formula with [`check.py`](check.py).
* **UNSAT ("no solution exists"):** there is nothing to plug in, so a proof
  is needed. The flagships do not produce one. Where the
  [frontier pipeline](#the-frontier-pipeline) found a proof that `check.py`
  verified, the flagship answer was compared with it. Otherwise the answer
  is listed as unverified in the original CSV.

## The formula families

**Already in LockLab**

* **SATLIB uf50 / uuf50** (2,000 formulas). Standard random 3-SAT
  benchmarks, 50 variables, half satisfiable and half not, from LockLab's
  benchmark set.
* **Parity** (80). Parity equations on cubic graphs of 24–60 variables, each
  written as four 3-clauses. In each pair, one formula has a solution and in
  the other the equations add up to `0 = 1`.
* **Mixed** (80). The same kind of parity equations plus `7n/4` random
  3-clauses, which hide the parity structure.
* **Repository CNF files** (130). Of 132 non-archive CNFs, the loader admits 130. Both rank-10 inputs have 3,102 variables and exceed the 2,000-variable limit.

**New families added for these tests**

Each new family is generated from a fixed seed by [`families.py`](families.py).
Variable names are shuffled, and in most families signs are flipped at random
too, so the structure is not visible in the input.

* **Random 3-SAT at seven densities** (280 formulas, 100 variables). Clause
  to variable ratios 0.5, 1.0, 2.0, 3.0, 3.5, 4.26 and 5.0, forty formulas
  each. The ratio is clauses divided by variables. The [4.26 study](ratio-4.26/)
  samples near the transition from mostly SAT to mostly UNSAT. The hardest
  sampled density varied with size.
* **Hidden Horn** (40 formulas, 200 variables). Horn clauses, which have at
  most one positive literal, plus a few forcing facts, with signs flipped at
  random to disguise them. Horn formulas are solvable in linear time once the
  flips are undone, and finding the flips is itself a 2-SAT problem
  (Lewis 1978).
* **Random 3-XOR** (80 formulas, 150 variables). Random parity equations
  `x ⊕ y ⊕ z = b`, each written as four 3-clauses. Gaussian elimination solves
  them in polynomial time, but clause-based search often struggles.
  Densities of 0.6 and 0.95 equations per variable, the second near the
  satisfiability threshold.
* **Banded 3-SAT** (120 formulas, 200 variables). Random clauses whose
  variables all lie within a narrow window, 8 or 14 positions wide. Such
  formulas have small treewidth, so variable elimination solves them in
  polynomial time even at ratio 4.26. One satisfiable-leaning set at ratio
  3.0 and two unsatisfiable sets at 4.26.
* **Mixtures** (40 formulas, 180 variables). One hidden Horn, one XOR and one
  banded block, combined and shuffled, so no single method recognizes the
  whole formula.
* **Pigeonhole** (5 formulas). Placing `h + 1` pigeons in `h` holes,
  `h = 4` to `8`. Always unsatisfiable, and proven to need exponentially long
  resolution proofs (Haken 1985). Its clauses have up to eight literals.

## Results

The table preserves the original run. “Unverified” counts cases awaiting proof at that time. [All 1,092 now have proof evidence](consolidated/).

"Answered" is SAT / UNSAT. "Checked" counts solutions verified plus "no
solution" answers that match a checked proof. Times are per call for
answered formulas, median / maximum.

| Family | Formulas | Native-SCC answered | Checked | Unverified | Skipped | Native ms | Unified-SCC answered | Checked | Unverified | Skipped | Unified ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| SATLIB uf50 / uuf50 | 2,000 | 1,000 / 1,000 | 1,000 | 1,000 | 0 | 1.3 / 4.5 | 1,000 / 1,000 | 1,000 | 1,000 | 0 | 1.4 / 3.1 |
| Parity | 80 | 40 / 40 | 80 | 0 | 0 | 0.6 / 1.3 | 40 / 40 | 80 | 0 | 0 | 0.7 / 1.3 |
| Mixed | 80 | 55 / 25 | 55 | 25 | 0 | 1.1 / 3.1 | 55 / 25 | 55 | 25 | 0 | 1.3 / 3.3 |
| Repository CNF files | 130 | 90 / 32 | 116 | 6 | 8 | 0.4 / 233 | 88 / 32 | 114 | 6 | 10 | 0.4 / 242 |
| Random, ratio 0.5–3.5 | 200 | 200 / 0 | 200 | 0 | 0 | 1.0–2.9 | 200 / 0 | 200 | 0 | 0 | 0.7–2.8 |
| Random, ratio 4.26 | 40 | 19 / 21 | 19 | 21 | 0 | 3.6 / 6.2 | 19 / 21 | 19 | 21 | 0 | 4.1 / 7.5 |
| Random, ratio 5.0 | 40 | 0 / 40 | 0 | 40 | 0 | 3.6 / 5.9 | 0 / 40 | 0 | 40 | 0 | 4.2 / 5.4 |
| Hidden Horn | 40 | 38 / 2 | 40 | 0 | 0 | 7.3 / 10.5 | – | – | – | 40 | – |
| 3-XOR, density 0.6 | 40 | 40 / 0 | 40 | 0 | 0 | 2.2 / 3.0 | – | – | – | 40 | – |
| 3-XOR, density 0.95 | 40 | 10 / 30 | 40 | 0 | 0 | 2.9 / 4.1 | – | – | – | 40 | – |
| Banded, ratio 3.0, band 8 | 40 | 34 / 6 | 40 | 0 | 0 | 5.0 / 7.7 | – | – | – | 40 | – |
| Banded, ratio 4.26, band 8 | 40 | 0 / 40 | 40 | 0 | 0 | 5.3 / 7.4 | – | – | – | 40 | – |
| Banded, ratio 4.26, band 14 | 40 | 0 / 40 | 40 | 0 | 0 | 5.5 / 8.3 | – | – | – | 40 | – |
| Mixture | 40 | 8 / 32 | 40 | 0 | 0 | 4.0 / 38.9 | 0 / 1 | 1 | 0 | 39 | 3.0 |
| Pigeonhole 5→4 to 9→8 | 5 | – | – | – | 5 | – | – | – | – | 5 | – |
| **Total** | **2,855** | **1,534 / 1,308** | **1,750** | **1,092** | **13** | | **1,402 / 1,159** | **1,469** | **1,092** | **294** | |

For random ratios 0.5–3.5 the time column gives the range of the five
family medians. Unified-SCC skipped the generated families of 150 or more
variables because of its 128-variable limit; it answered one mixture formula
through the certification step, which has no size limit. The 8 files Native-SCC
skipped have 1,076 or more variables. Pigeonhole has clauses longer than three
literals. Per-formula data: [flagships.csv](results/flagships.csv).

## What these results show and do not show

* **Correct wherever checkable.** Over 2,842 Native-SCC answers and 2,561
  Unified-SCC answers, none was shown wrong.
* **Fast at these sizes.** Returned answers were within the time limit, including random 3-SAT at ratio 4.26. Both flagships skipped all five long-clause pigeonhole records.
* **Not evidence of polynomial time on its own.** This table runs each family
  at one size. The scaling test below measures growth.
* **Follow-up completed.** Paper 11 covered 1,026 records including an alias. Three checkers accepted 63 new refutations covering the remaining 66 records. [Proof archive and replay](consolidated/)

Timing note: each worker builds every C++ engine variant before timing
starts. An earlier run warmed up on a formula that skipped search, so its
first search calls included compile time and showed maxima of 2–3 seconds.
The answers in that run were identical.

## Scaling test

[`scale.py`](scale.py) runs four families at 50, 75, …, 250 variables, 20
seeded formulas per size, with a 30-second limit per call. Unified-SCC runs
up to its 128-variable limit. Every solution was checked; there were no
timeouts, no errors and no disagreements between the solvers. Results:
[scaling.csv](results/scaling.csv) ·
[summary with every size](results/scaling-summary.md).

**Native-SCC, medians over 20 formulas per size**

| Variables | 50 | 100 | 150 | 200 | 250 |
|---|---:|---:|---:|---:|---:|
| Random 3-SAT, ratio 4.26: search nodes | 10.5 | 84 | 302 | 2,024.5 | 11,277 |
| Random 3-SAT, ratio 4.26: ms | 1.6 | 3.2 | 10.0 | 57.8 | 349.8 |
| Hidden Horn: search nodes | 13.5 | 37 | 56 | 75 | 102 |
| Hidden Horn: ms | 1.5 | 3.4 | 5.0 | 7.0 | 10.4 |
| 3-XOR, density 0.95: ms (0 search nodes) | 1.0 | 2.2 | 3.3 | 4.6 | 5.4 |
| Banded, band 8: ms (1 search node) | 1.3 | 2.6 | 4.5 | 5.5 | 7.9 |

**Fitted growth over all nine sizes.** Each series of medians was fitted
both as `c · 2^(n/d)` (exponential, doubling every `d` variables) and as
`c · n^k` (polynomial). R² closer to 1 means a better fit.

| Native-SCC series | Doubles every | Polynomial exponent | R² exponential | R² polynomial |
|---|---:|---:|---:|---:|
| Random 3-SAT, search nodes | 19.8 variables | 4.36 | **0.996** | 0.949 |
| Random 3-SAT, ms | 24.6 variables | 3.39 | **0.974** | 0.863 |
| Hidden Horn, ms | 76.0 variables | 1.18 | 0.970 | **0.992** |
| 3-XOR, ms | 89.2 variables | 1.02 | 0.924 | **0.984** |
| Banded, ms | 83.7 variables | 1.08 | 0.955 | **0.993** |

**What it shows**

* **Random 3-SAT near the transition.** The median node count rose about 1,000-fold as the variable count grew fivefold. Across all 20 inputs per size, total nodes rose 35.2× from 150 to 250 variables, with roughly 30 microseconds per node at both endpoints. The [depth traces](ratio-4.26/) show more branches surviving to deeper levels.

* **Structured families: about linear growth at these sizes.** Native-SCC
  needed no search on XOR (its parity reasoning settles them) and a single
  node on banded formulas. On hidden Horn, nodes grew about in proportion to
  size. Time grew close to linearly in all three.
* **Unified-SCC** ran from 50 to 125 variables. Its random 3-SAT median grew from eight to 129 nodes. Across these four sizes a power law fit slightly better than the exponential curve (log-scale R² of 0.983 and 0.978 respectively).
* **Limits.** Fitted curves describe the tested sizes. They cannot establish a polynomial or exponential runtime bound.

### Kissat on the same random formulas

[`kissat_scale.py`](kissat_scale.py) runs Kissat 4.0.3 (Ubuntu package) on
random 3-SAT at ratio 4.26 from 50 to 325 variables, 20 formulas per size,
with a 10-minute limit per run. Up to 250 variables the formulas are exactly
those of the scaling test above. Every Kissat model was checked; there were
no wrong answers and no timeouts. Results:
[kissat-scaling.csv](results/kissat-scaling.csv) ·
[summary](results/kissat-scaling-summary.md).

| Variables | 100 | 150 | 200 | 250 | 275 | 300 | 325 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Kissat median conflicts | 692 | 2,124 | 16,222 | 46,692 | 184,809 | 546,096 | 1,389,900 |
| Kissat median seconds | 0.024 | 0.063 | 0.43 | 1.7 | 11.4 | 53.0 | 191.0 |
| Native-SCC median seconds, same formulas | 0.003 | 0.010 | 0.058 | 0.35 | – | – | – |

* **Kissat conflict counts also fit an exponential curve.** From 100 to 325 variables its median
  conflicts double about every 20 variables (R² 0.987, against 0.937 for a
  polynomial), nearly the same rate as Native-SCC's search nodes. Each 25
  extra variables near the top multiplied its time about 4-fold. At that
  rate 1,000 variables is far out of reach, so the run stopped at 325. The
  variables-per-doubling figures leave out n = 50, where most runs needed no
  conflicts at all.
* **Native-SCC was faster on these formulas.** On the 100 identical formulas
  from 50 to 250 variables it was faster on 96, with medians 4.8–7.5 times
  lower from 100 variables up. Kissat's times include starting a process and
  reading a file, a few milliseconds that matter only at the smallest sizes.
  Kissat is tuned for large industrial formulas; on small random formulas
  near the threshold, lookahead-style solvers, which probe many variables as
  Native-SCC does, are known to do well.
* **Every answer agreed.** Native-SCC and Kissat agreed on all 100 formulas,
  and Unified-SCC agreed on all 40 it shares with Kissat (50 and 100
  variables). For these formulas, an independent, widely used solver now
  confirms the flagships' "no solution" answers, although neither gives a
  checked proof.
* The fits use different work measures and ranges. They do not establish asymptotic bounds for either implementation.

## The frontier pipeline

Running alongside the flagships, this folder adds a pure-Python pipeline that
decides a formula only when it recognizes known polynomial-time structure.
Every answer comes with a proof that [`check.py`](check.py) verifies. When it
recognizes nothing, it says UNKNOWN instead of searching. It supplied the
proofs used to check 216 Native-SCC and 67 Unified-SCC "no solution"
answers. The recognized families are well known; the new part is combining
them with one checkable proof format.

**Stages.** Unit propagation, failed-literal probing, common consequences and propagation autarkies precede component splitting. The methods below run in order. Spectral refutation uses the original triples globally and runs at most once per direct solve.

| Recognizer | Family | Reference |
|---|---|---|
| 2-SAT | at most two literals per clause | Aspvall, Plass & Tarjan 1979 |
| Horn / dual Horn | at most one positive (negative) literal | Dowling & Gallier 1984 |
| Renamable Horn | Horn after flipping some variables | Lewis 1978 |
| LockLab binary coverage | equivalent to the complementary-pair 2-CNF | Paper 06 |
| Affine (XOR) | every clause group is a parity constraint | Schaefer 1978 |
| [Parity plus clauses](PARITY-PLUS.md) | graph parity with one clause, or recognized parity blocks with bounded projected dimension | Spanning tree or at most N² projected patterns |
| Matched | each clause gets its own variable | Franco & Van Gelder 2003 |
| Bounded elimination | Davis–Putnam elimination stays narrow | Davis & Putnam 1960 |
| [Majority voting](NINE-METHODS.md#method-8--majority-voting) | SAT when the majority assignment passes | Occurrence counts and model checking |
| [Spectral refutation](NINE-METHODS.md#method-9--spectral-refutation) | UNSAT when the exact spectral inequality holds | Feige & Ofek 2007, Theorem 5.2 |

The direct stages run in polynomial time. Bounded
elimination stops once a clause would exceed 10 literals, the clause set
grows past `3m + 500`, or 400,000 resolution steps have been tried.

**Proofs.** SAT answers carry a full assignment. UNSAT answers carry clauses
that each follow from earlier ones by unit propagation, ending in the empty
clause, or, for XOR refutations, parity equations that add up to `0 = 1`.
Projection certificates establish that every attainable pattern violates an added clause. The checker reconstructs these patterns independently. A separate proof format carries exact spectral bounds. The checker reconstructs both matrices from the input. It shares the integer matrix test with the producer. The verification package also checks the spectral evidence with a separate arithmetic implementation.

**Historical seven-method coverage.** Formulas decided with a checked proof. "Paper 06" is the
flagship certification step alone, without search.

| Family | Formulas | Paper 06 | Frontier | Main method |
|---|---:|---:|---:|---|
| SATLIB uf50 / uuf50 | 2,000 | 0 | 0 | – |
| Parity | 80 | 0 | 80 | affine |
| Mixed | 80 | 0 | 0 | – |
| Repository CNF files | 130 | 13 | 102 | bounded elimination |
| Random, ratio 0.5 and 1.0 | 80 | 0 | 80 | autarkies |
| Random, ratio 2.0 to 5.0 | 200 | 0 | 0 | – |
| Hidden Horn | 40 | 0 | 40 | renamable Horn |
| 3-XOR | 80 | 0 | 80 | affine |
| Banded | 120 | 0 | 120 | bounded elimination |
| Mixture | 40 | 1 | 40 | splitting, then several |
| Pigeonhole | 5 | 0 | 1 | bounded elimination |

The frontier decided 7 formulas that both flagships skip: six repository
files with 1,076 variables, and pigeonhole 5→4. It is much slower than the
flagships, with family medians of 0.3–150 ms against 0.4–7.3 ms, and it decides
nothing in random 3-SAT from ratio 2.0 upward. Per-formula data:
[runs.csv](results/runs.csv).

**Possible next families.** q-Horn (Boros, Crama, Hammer & Saks 1994);
linear autarkies by linear programming (Kullmann 2000); small backdoors to
tractable classes (Williams, Gomes & Selman 2003); cardinality reasoning for
pigeonhole, which needs a proof system stronger than resolution.

## Reproduce

**[Start with the 14 worked examples](worked-examples/)** to replay the SAT and UNSAT cases from the main README. Run `python3 -BS solvers/frontier/worked-examples/verify.py` from the repository root. The [standalone truth tables](worked-examples/truth_tables.py) check every assignment independently.

Flagship run, on Linux or WSL with `g++` and Python development headers,
under a minute on 6 workers:

```
python3 solvers/frontier/run_flagships.py
```

It reads the archived seven-method `results/runs.csv` to compare UNSAT answers. The scaling test also runs on Linux or WSL:

```
python3 solvers/frontier/scale.py
```
The default measurement writes `results/runs-multi.csv` and its summary. Use `--one`, `--nine` or `--legacy` to reproduce the earlier one-clause, nine-method or seven-method runs.

```
python solvers/frontier/measure.py
python solvers/frontier/tests/test_frontier.py 4000
python solvers/frontier/tests/test_dense.py
python solvers/frontier/tests/test_parity_one.py
```

`test_frontier.py` compares verdicts with full truth tables on 4,000 formulas of up to 12 variables and confirms that `check.py` rejects corrupted solutions and proofs.

## Do model repairs help on pigeonhole?

[`pigeonhole_repairs.py`](pigeonhole_repairs.py) builds "h + 1 pigeons in
h holes" for 2 to 11 holes, splitting each pigeon's long clause into
3-clauses. These formulas are always unsatisfiable and need exponentially
long resolution proofs, but have short proofs once satisfiability-preserving
repairs are allowed (PR, Heule, Kiesl & Biere 2017). Both engines were built
with their repair budget ("fuel") at 0 (repairs off), 32 (the released
setting), 1,024 and 32,768. Every answer was UNSAT. Results:
[pigeonhole.csv](results/pigeonhole.csv) ·
[summary](results/pigeonhole-summary.md).

| Holes | 5 | 6 | 7 | 8 | 9 | 10 | 11 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Native nodes, repairs off | 125 | 765 | 5,919 | 61,401 | 738,955 | 9,834,227 | timeout |
| Native nodes, any fuel | 125 | 765 | 5,919 | 61,401 | 738,955 | 9,834,227 | timeout |
| Unified nodes, repairs off | 147 | 1,181 | 11,859 | 140,087 | – | – | – |
| Unified nodes, any fuel | 147 | 1,181 | 11,859 | 140,087 | – | – | – |
| Kissat conflicts | 97 | 494 | 3,201 | 13,579 | 32,604 | 193,809 | 1,531,456 |

* **The repairs made no difference.** From 5 holes up, the node counts are
  identical with repairs off and at every budget. Each engine attempted 11
  repair proofs, all unsuccessful, and then searched as without repairs.
  The only repairs found were at 3 and 4 holes (one each), saving at most 6
  nodes.
* **More fuel did not help** because the budget was never the limit: only
  11 of the 32 released attempts were used. The engines try repairs only at
  the root of the search, and the repair checks look only one or two steps
  deep, so they cannot find the multi-variable witnesses that pigeonhole
  needs.
* **Search grows about 12-fold per extra hole**, as expected for
  resolution-style search. Kissat grows more slowly here but still
  exponentially. (Unified's 2 s at 7 holes is a one-off compile of its
  wide engine for more than 64 variables.)
* **The released engines' repairs, as built, do not help here.** That
  does not show that repair reasoning in general cannot help; the test-only
  variants below go further.

### Repairs at every node, with deeper checks

`pigeonhole_repairs.py --variants` builds test-only versions of both
engines (the released solvers are unchanged): **deep** lets each repair
check split on up to 4 guard variables instead of 2 and refute 3 levels deep
instead of 1; **everywhere** tries a repair at every search node, not only
the root. Each variant had a budget of 1,000,000 repair checks. Every answer
was still UNSAT. Results:
[pigeonhole-variants.csv](results/pigeonhole-variants.csv) ·
[summary](results/pigeonhole-variants-summary.md). The last Native row is a
separate run with no budget limit.

| Holes | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---:|---:|---:|---:|---:|---:|
| Native, released | 125 | 765 | 5,919 | 61,401 | 738,955 | 9,834,227 |
| Native, deep, root only | 125 | 765 | 5,919 | 61,401 | 738,955 | 9,834,227 |
| Native, everywhere | 43 | 263 | 1,731 | 13,987 | 309,903 * | 9,391,587 * |
| Native, everywhere + deep | 11 | 91 | 599 | 5,095 | 468,133 * | 9,595,343 * |
| Native, everywhere + deep, no budget limit | 11 | 91 | 599 | 5,095 | 45,039 | 464,047 |
| Unified, released | 147 | 1,181 | 11,859 | 140,087 | – | – |
| Unified, everywhere + deep | 13 | 83 | 555 | 4,271 | – | – |

\* The 1,000,000-check budget ran out part-way through.

* **Repairs at every node do cut the search.** With deep checks as well,
  Native needed 8–21 times fewer nodes (464,047 instead of 9,834,227 at 10
  holes) and Unified 11–33 times fewer. Deeper checks alone, at the root
  only, changed nothing; the gain comes from repairing throughout the search.
* **It is still exponential.** From 9 to 10 holes the nodes grew about
  10-fold, against 13-fold without repairs, and the ratio is still rising. The repairs shave a constant off
  the growth rate; they do not find the short proofs that PR reasoning
  allows for pigeonhole.
* **It is not faster.** The repair checks cost about as much as the nodes
  they save: 36.6 s against 35.2 s at 10 holes for Native. Kissat took 7.3 s.
* **What a short proof would need:** repairs that swap whole pigeons
  between holes, using the formula's symmetry. These engines' repair forms
  (flip one variable, overwrite a block, flip a group, with up to 4 guards)
  do not express that move.

### A symmetry repair

The pigeonhole short proofs rest on symmetry: pigeons are interchangeable.
[`symmetry.py`](symmetry.py) finds a formula's symmetries (renamings of
variables, with sign flips, that map the clause set onto itself) with no
family-specific code: colour refinement proposes candidates and every
candidate is checked clause by clause before use. On pigeonhole it finds
all pigeon swaps, for example all 66 at 11 holes.

The **symmetry** test build (`pigeonhole_repairs.py --variants`) adds one
repair at every search node. For an unassigned literal *t*, it looks for a
symmetry σ that maps the current assignment onto itself such that assuming
*t* false makes propagation force σ⁻¹(*t*) true. Then any solution with *t*
false is carried by σ to a solution with *t* true, so *t* can be set without
losing every solution. On pigeonhole this sets "pigeon *i* is not in hole
*c*" for each *c* < *i*, until the last pigeon has no hole left. The idea is
not new: it is a form of symmetry-based reasoning studied since
Krishnamurthy (1985) and used in dynamic symmetry handling in SAT solvers
(for example Benhamou & Saïs 1994; Devriendt et al. 2017). What is specific
here is fitting it into these engines as one more repair.

| Holes | 6 | 8 | 9 | 10 | 11 |
|---|---:|---:|---:|---:|---:|
| Native nodes, released | 765 | 61,401 | 738,955 | 9,834,227 | timeout |
| Native nodes, symmetry | 1 | 1 | 9 | 11 | 11 |
| Symmetry repairs used | 13 | 28 | 48 | 50 | 61 |
| Native seconds, symmetry: finding symmetries + search | 0.45 + 0.01 | 1.54 + 0.02 | 2.16 + 0.01 | 5.45 + 0.05 | 7.89 + 0.03 |
| Kissat seconds | 0.005 | 0.24 | 0.86 | 7.3 | 76.1 |

Unified behaves the same way: 1 node at every size up to 8 holes, where
the released build needs 140,087.

* **The search collapses.** Native needs at most 11 nodes at every size,
  instead of millions, and the search itself takes under 0.1 s. Repairs
  grow roughly like *h*²/2, the number of pigeon-hole pairs the argument
  has to exclude.
* **The cost moves to finding symmetries.** The finder is a Python
  prototype and takes most of the time (7.9 s at 11 holes). A C++ finder
  or an established tool (saucy, bliss) would be far faster.
* **No cost where there is no symmetry.** On the scaling test's random,
  hidden Horn and banded formulas
  ([`symmetry_random.py`](symmetry_random.py),
  [results](results/symmetry-random.csv)) the finder found no symmetries,
  node counts were identical and the overhead was a few milliseconds. On
  3-XOR it found up to 3 symmetries, used none and added about 0.1 s. All
  answers agreed with the released build.
* **Checked against brute force.**
  [`tests/test_symmetry.py`](tests/test_symmetry.py) ran both symmetry
  builds on 1,502 small symmetric formulas: all 3,004 answers matched
  brute force, and all 5,716 symmetries found were verified.
* **What this does and does not show.** Symmetry makes pigeonhole easy for
  these engines, as the theory predicts. It does not help random 3-SAT,
  which has no symmetry to use. These are test builds only; the released
  solvers are unchanged.

*Harness note.* An earlier version of `pigeonhole_repairs.py` did not
register the three extra counters that the Native `matched` build reports,
so each Native call wrote past the end of its results buffer. Both
pigeonhole tests were rerun after the fix; every node count was identical.
