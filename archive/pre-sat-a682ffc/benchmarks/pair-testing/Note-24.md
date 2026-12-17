# LockLab 24 · When would automatic pair testing be worth it?

Benchmark follow-up · 16 December 2026

**Decision. Keep Unified-256 as the reference solver.** The current pair experiment already has an automatic eligibility check. It runs at the root only if there are no extracted equations and the current clause count is at most 2.5 times the number of used variables. The published Unified-256 policy does not include this pass. Neither density nor closing a case before ordinary search reliably signals a net saving.

## The clearest result

We took 200 connected graphs with exactly nine vertices and 18 edges from [Brendan McKay’s public collection](https://users.cecs.anu.edu.au/~bdm/data/graphs.html). We selected the first 200 eligible graph6 lines sorted by their SHA-256 digest, before examining labels. All had the same 27 variables, 63 clauses and density of 2.33 after encoding. We checked three-colorability independently by enumerating color assignments. This new panel contains small, mixed-width graph formulas, not 200-variable random 3-SAT.

| Three-colorability | Cases | Control ms | Pairs ms | Pairs finished before search |
|---|---:|---:|---:|---:|
| Impossible | 166 | 0.686 | 0.673 | 166 |
| Possible | 34 | 0.801 | 1.843 | 0 |
| All | 200 | 0.706 | 0.872 | 166 |

The pair pass closed every impossible graph before ordinary search. The small timing difference on those graphs is within a range where wrapper overhead and noise matter. On solvable graphs the pair variant took 2.30 times as long. Overall, it took about 23% longer. The solver cannot know the answer in advance. Sorting by the verified answer here is a retrospective diagnosis.

In Note 23 the same pair pass brought AIM completion from 57/72 to 71/72 against its matched control. Even within AIM-200 at nominal density 2.0, the pass rescued five cases but slowed all three other cases. The 40 sparse random formulas at that density saw no extra completions. The original AIM formulas sometimes lose tautologies in normalization.

## Public benchmarks

We used the [SATLIB collection](https://www.cs.ubc.ca/~hoos/SATLIB/benchm.html). Three rounds, one CPU second per solver call, shuffled order, common inputs. A case must finish correctly in all rounds. The primary SATLIB panel and separate public-graph panel together contain 1,424 cases, of which 191 are UNSAT.

| Family | Cases | Unified-256 | Control | Pairs | MiniSat 2.2 | Glucose 4.2 |
|---|---:|---:|---:|---:|---:|---:|
| Flat 30, 50, 75 | 1,199 | 1,199 | 1,199 | 1,199 | 1,199 | 1,199 |
| DUBOIS | 12 | 12 | 12 | 12 | 12 | 12 |
| PRET | 8 | 8 | 8 | 8 | 8 | 8 |
| PHOLE | 5 | 3 | 2 | 2 | 4 | 5 |
| McKay graphs | 200 | 200 | 200 | 200 | 200 | 200 |
| Total | 1,424 | 1,422 | 1,421 | 1,421 | 1,423 | 1,424 |

Across 21,360 scheduled calls, 27 timed out. Every completed decision agreed with the reference. We checked returned keys against the input clauses. SATLIB UNSAT judgments use the published labels. Only the McKay panel received an exhaustive independent coloring check. Both Unified-256 misses were pigeonhole formulas, hole9 and hole10, above the pair cutoff. No timeout is treated as a proof.

The relevant comparison for isolating pair testing is pairs versus bridge_single, its otherwise identical control. Unified-256 uses different scoring. The pairs configuration can skip its pass. All Flat, DUBOIS and PRET instances exceed the density threshold, as do four of the five converted PHOLE instances. These are regression checks. They give little new evidence about the active pass. The Flat 50 archive contained 999 formulas, with index 73 absent. The Flat 30 set and some smaller UNSAT cases appeared in an earlier pilot.

## What to evaluate next

1. Compare the same Unified-256 policy with and without the existing pass in an isolated benchmark. The present control isolates the older pilot's pair pass only.
2. Evaluate automated selection as a separate experiment. Charge all classification, preprocessing and search time. Record solved count, PAR-2 (twice the limit for each timeout), and per-family slowdowns. Include fixed policies as controls. Do not use filenames, known answers or certificate lengths as predictors.
3. Reserve entire untouched families for evaluation. The largest evidence gap is independent sparse, impossible 3-SAT near 150–250 variables. Small graphs and dense pigeonhole encodings cannot settle it. Require repeatable savings on held-out families before changing the default.

[Prior work on per-instance solver selection — Xu, Hutter, Hoos and Leyton-Brown](https://new.aaai.org/Library/JAIR/Vol32/jair32-014.php). This study measures existing policies. It does not train or deploy a selector or prove a general runtime bound.

[Dataset guide, timings and verification](README.md)
