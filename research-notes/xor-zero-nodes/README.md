# Native-SCC decides parity formulas with zero search nodes

*Working draft, 27 December 2026. Not independently reviewed.*

Experiments on the `frontier/tractable-families` branch measured that
Native-SCC needed zero search nodes on every random 3-XOR formula it was
given, at every size tested. This note turns that measurement into a
statement about the code: for a precisely defined class of formulas the
zero follows from what the solver does, not from the formulas that happened
to be sampled.

## The class

For a set *S* of one, two or three variables and a bit *b*, the CNF
encoding of the parity equation XOR(*S*) = *b* consists of one clause per
assignment of *S* that violates the equation: 1 clause for |*S*| = 1, 2 for
|*S*| = 2 and 4 for |*S*| = 3. The *support* of a clause is its set of
variables.

A formula *F* is a **parity formula** if every clause has distinct
variables and, for every support *S* that occurs in *F*, the clauses of *F*
with support *S* are exactly the encoding of XOR(*S*) = 0, exactly the
encoding of XOR(*S*) = 1, or both. Duplicate clauses and any clause order are
allowed.

This includes every 3-XOR formula encoded clause by clause, and every
longer XOR constraint split into 3-variable pieces with auxiliary variables
in the usual way (x₁ ⊕ x₂ ⊕ a₁ = 0, a₁ ⊕ x₃ ⊕ a₂ = 0, …), since each piece is
itself a complete 3-variable equation.

## Theorem

Let *F* be a parity formula with *n* ≤ 256 variables and at most 100,000
clauses. Then Native-SCC, in its default configuration
(`NativeSCC().solve(n, rows)`), returns the correct answer and reports zero
search nodes. When *F* is satisfiable, the key it returns satisfies every
clause.

The answer comes either from the certification step or from the root of
the Native engine, before its search is ever called.

## Proof

The references are to this branch, which is `main` at commit 20d0a2e.

**1. Certification step.** `NativeSCC.solve`
([native_scc.py:90](../../solvers/scc/native_scc.py)) first calls the
Paper 06 certification step. If it answers, Native-SCC sets every engine
counter, including `nodes`, to 0
([native_scc.py:101](../../solvers/scc/native_scc.py)), so zero search nodes
holds. Correctness of a certified answer is the Paper 06 claim; in addition
a certified key is checked against every input clause
([_binary_coverage.py:109](../../solvers/scc/_binary_coverage.py)). If it
declines, the formula goes to the engine through `Fast.solve`
([fast.py:60](../../solvers/fast.py)), which runs the engine in mode
`unified` (`COMBINED`) on the clauses unchanged. The rest of the proof
covers that case.

**2. Equations extracted.** `extract()`
([locklab.cpp:66](../../solvers/engine/solver/locklab.cpp)) groups the
3-variable clauses by support and records which assignments they forbid.
A complete encoding of XOR(*S*) = 1 forbids exactly the four even-weight
assignments (pattern `0x69`) and pushes the equation (*S*, 1); the encoding
of XOR(*S*) = 0 forbids the odd-weight ones (`0x96`) and pushes (*S*, 0).
With both encodings both equations are pushed. In mode `COMBINED`,
2-variable clauses are grouped the same way
([locklab.cpp:92](../../solvers/engine/solver/locklab.cpp)): the two clauses
of XOR(*S*) = *b* push the equation (*S*, *b*). One-variable clauses are
not equations; `solve()` sets them as units
([locklab.cpp:413](../../solvers/engine/solver/locklab.cpp)) and stops with
UNSAT if two contradict. Each pushed equation is equivalent to the clauses
it came from, so every model of *F* satisfies every equation. `extract()`
also adds binary clauses implied by pairs of forbidden assignments that
differ in one variable. Within one encoding the forbidden assignments
differ in two variables, so this adds nothing unless a support carries both
encodings; any binary clause it adds is a resolvent of input clauses.

**3. Root elimination.** A formula whose clauses all have one or two
literals is 2-CNF, and the certification step always answers on 2-CNF
([_binary_coverage.py:84](../../solvers/scc/_binary_coverage.py)). So a
formula that reaches the engine has a 3-variable clause, its support
carries a complete encoding, and the equation list is non-empty. After
setting the units, `solve()` calls `reduce`
([locklab.cpp:124](../../solvers/engine/solver/locklab.cpp)), a Gaussian
elimination over GF(2) relative to the units. If it derives 0 = 1, the
engine answers UNSAT; that is correct because the equations follow from *F*.
Otherwise `reduce` returns a candidate key that agrees with every unit and
satisfies every equation: each row is stored under its highest variable,
and back-substitution runs from the lowest pivot up, so every variable in a
row's remainder already has its final value when the row is used; the
reduced rows span the original equations.

**4. The candidate satisfies *F*.** Take any clause *c* of *F*. If it is a
unit, the key agrees with it. Otherwise its support *S* carries the
encoding of some XOR(*S*) = *b*, and *c* forbids one assignment whose parity
is not *b*. If *S* carried both encodings, the two equations on *S* would
have made `reduce` derive 0 = 1, which is excluded here. So the equation
(*S*, *b*) was pushed, the key gives *S* parity *b*, and it differs from the
forbidden assignment of *c*: it satisfies *c*. Hence `accept(key)`
([locklab.cpp:115](../../solvers/engine/solver/locklab.cpp)) succeeds and
`solve()` returns SAT. `Fast.solve` checks the key against every clause
again.

**5. No search.** In every case `solve()` returns before
`return search(initial,0)`
([locklab.cpp:435](../../solvers/engine/solver/locklab.cpp)). The node
counter is incremented only on entry to `search`
([locklab.cpp:340](../../solvers/engine/solver/locklab.cpp)), so it is 0.
The code the `matched` build inserts (the pair pass) sits immediately before
that line and is not reached either. ∎

**Running time.** The certification step on such a formula makes one
2-SAT pass and at most one implication check before declining; extraction
sorts the clauses; elimination is O(*m* · *n*) operations on 256-bit words.
With *n* capped at 256 any running-time bound is trivially a constant, so the
meaningful statement is about the procedure with the width set to *n*: it
is the classical polynomial-time Gaussian elimination for XOR-SAT
(Schaefer 1978). The new content is that Native-SCC, as released, reaches
that algorithm without searching, for every formula in the class.

## What it does not cover

* **Incomplete encodings.** Remove a single clause from one equation and
  the hypothesis fails. The engine no longer extracts that equation and may
  search. In the check below this happened on 673 of 2,998 such formulas,
  with at most 7 nodes. Nothing is claimed for them.
* **Parity mixed with other clauses.** Any clause outside the parity
  encodings breaks the hypothesis.
* **Wider clauses.** XOR constraints on more than three variables written
  as wide clauses are outside Native-SCC's input format (at most three
  literals per clause); split encodings are covered.
* **Other solvers.** Unified-SCC has a similar extraction step, but this
  note does not prove anything about it.
* **The C++ certification backend.** The proof follows the Python
  certification code. The C++ backend is meant to agree with it; that is
  not proved here.

## Robustness: perturbed parity formulas

*Measurement only; nothing here is proved.*

Does Native-SCC degrade gracefully as a formula moves away from the class?
[`robustness.py`](robustness.py) starts from random 3-variable parity
formulas (50 to 256 variables, 0.6 to 1.05 equations per variable, 10 seeds)
and perturbs each by *k* clauses: **extra** adds *k* random 3-clauses,
**missing** removes one clause from each of *k* equations, **mixed** does
both (so 2*k* changes). Every SAT key was checked against every clause and
every UNSAT answer was confirmed by Kissat: 7,200 runs, no wrong answers.
Results: [robustness.csv](robustness.csv) ·
[summary](robustness-summary.md).

| Perturbation | Median nodes, k = 1 / 10 / 30 | Max nodes, k = 1 / 10 / 30 |
|---|---:|---:|
| extra | 0 / 0 / 1 | 1 / 18 / 34 |
| missing | 0 / 1 / 16.5 | 29 / 64 / 236 |
| mixed | 0 / 1 / 15.5 | 1 / 54 / 1,483 |

* **The simple bound "at most 2^k nodes" is false.** 34 of the 7,200 runs
  exceeded it, all at *k* ≤ 6; the smallest counterexample removes a single
  clause from a 256-variable formula and needs 29 nodes. The violations are
  mostly in satisfiable, under-constrained formulas (27 of 34 at 0.6
  equations per variable), where an equation the engine can no longer see
  leaves room to search.
* **Search grows slowly with *k*, but also with *n*.** For mixed
  perturbations at *k* = 30 the largest count rises from 21 nodes at 50
  variables to 1,483 at 256. In every run the node count was below
  0.2 · *n* · *k*. That suggests a bound polynomial in *n* and *k*, not one
  in *k* alone, but nothing like it is proved, and the sample is random
  perturbations, not adversarial ones.
* **Time stayed small**: the slowest run took 2.1 s.

A provable statement would need to explain how the engine's probing and
equation learning recover a damaged equation; that is open.

## Check

[`verify.py`](verify.py) generates 3,000 random parity formulas with 3 to
256 variables (mostly 3-variable equations, with some 1- and 2-variable
ones), at densities on both sides of the threshold. For each one it checks
the hypothesis, compares Native-SCC's answer with an independent Gaussian
elimination, checks every SAT key, and asserts zero search nodes. Result
with seed 20261227:

```
3000 parity formulas (1707 SAT, 1293 UNSAT): all answers correct, all with 0 search nodes
(341 answered by certification, 2659 by the engine).
Control, one clause removed: 673 of 2998 needed search (at most 7 nodes).
```

Run it with:

```
python3 research-notes/xor-zero-nodes/verify.py 3000
```
