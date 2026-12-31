# Method 10 · Parity plus one clause

**Experimental · December 2026 · Pending independent review**

[Implementation](parity_one.py) · [Regression tests](tests/test_parity_one.py) · [Pipeline](pipeline.py) · [Checker](check.py)

Frontier can decide a component consisting of a graph parity system and **one extra 3-clause**. It returns a satisfying assignment for even total charge and an XOR refutation for odd total charge. The graph must be connected, simple, cubic and bridgeless. The additional clause must use three distinct edge variables already in the graph. The guarantee is specific to this family.

## What the solver recognizes

Each vertex has a bit called its charge. Its three incident edge variables must XOR to that bit. Four CNF clauses encode this constraint by ruling out the four assignments of the opposite parity. The solver receives only signed clauses.

1. Group triples by their three unsigned variable names. The extra clause either forms its own group or gives one group five occurrences. The latter includes an exact duplicate. Try at most five removals in that group to recover a valid block.
2. For every recovered block, check that its four forbidden assignments are distinct and have the same parity. Their opposite parity gives the vertex charge.
3. Reconstruct edges from variable incidence. Each active core variable must occur in exactly two blocks, with no parallel edges. Check that the extra clause uses only these variables. An iterative depth-first traversal checks connectivity and rejects bridges.

A failed check passes the component to the next method. It supplies no evidence for UNSAT.

## Why the method works

**Odd charge.** Adding the vertex equations modulo two cancels every edge variable twice and gives the contradiction `0 = 1`. The core alone is inconsistent. Frontier emits the contributing equations and their signed sources. The existing checker verifies the sources, including any preprocessing steps, and the cancellation.

**Even charge.** Pick one literal in the extra clause and give its edge the value that makes the literal true. Removing that edge leaves a connected graph because it is not a bridge. Build a spanning tree there and set all other non-tree edges to zero. Account for the chosen edge at both endpoints. In reverse tree order, each nonroot vertex has one unassigned parent edge. Give it the bit required to satisfy that vertex and account for that bit at its parent. Each edge contributes to two vertices, so even total charge ensures that the root is satisfied. The chosen literal stays true. Frontier checks the resulting model against every original clause.

The graph operations take linear time in vertices and edges. Grouping fixed-size triples uses expected linear time with hashing and remains polynomial in the worst case. Writing a full assignment also costs time proportional to the declared variable count. Preprocessing and proof checking have their own costs. This argument gives no guarantee for an arbitrary XOR system with one extra clause or for the full Mixed family.

## Where the gain occurs

Each size has 20 graph cores. Each core yields one even and one odd control using the same extra clause. The odd variant reverses one vertex charge. The comparison runs both default orders on identical inputs.

| Edge variables | Nine methods decided | Ten methods decided | Newly decided |
|---:|---:|---:|---:|
| 24 | 40/40 | 40/40 | 0 |
| 36 | 30/40 | 40/40 | 10 |
| 48 | 12/40 | 40/40 | 28 |
| 60 | 2/40 | 40/40 | 38 |
| **All controls** | **84/160** | **160/160** | **76** |

The new method alone produced 80 assignments and 80 XOR refutations. The gain splits evenly between SAT and UNSAT. A separate checker verified the graph, charge and evidence for every control.

The original 2,855 records across 23 families are separate from the controls. The ten-method run retained **325 SAT, 220 UNSAT and 2,310 UNKNOWN**. All 545 decisions passed independent verification. The 80 pure Parity inputs have zero extra clauses. The 80 Mixed inputs have 42, 63, 84 or 105 extra clauses. No raw benchmark input meets the new rule. The 160 controls do not count toward that benchmark.

## Running the method

From the repository root, run `python3 -B solvers/frontier/tests/test_parity_one.py`. The tests include every signed extra triple on the six edges of a four-vertex complete graph, with two charge settings and a truth-table oracle. For direct benchmarking, run `python3 -B solvers/frontier/measure.py`.

The default order tries method 10 immediately after affine recognition and before matching and bounded elimination. Use `pipeline.DEFAULT_ORDER` for the execution order and `pipeline.NINE_ORDER` for the prior order. Horn and dual Horn count as one method. To isolate method 10 on a single component, pass `order=(PARITY_ONE,), probing=False, autarky=False, decompose=False` to `pipeline.solve`. Initial unit propagation still runs.

The adaptive tree can use this method at the root. The previous child order is preserved because the branch proof format cannot turn a standalone XOR contradiction into a clause under assumptions. The benchmark reported here measures direct Frontier.
