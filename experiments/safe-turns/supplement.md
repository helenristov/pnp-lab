# Two different questions about a proposed move

This supplement extends page 8 of the [paper](../../research-notes/LockLab-Note-09.pdf). The only external complexity fact used here is [NP-completeness of 3-SAT, Theorem 1.3.2](https://courses.grainger.illinois.edu/cs573/fa2013/lec/lec/01_npc.pdf). The specific reduction below is a lab argument. The general relation to value fixability is discussed by [Bordeaux, Cadoli and Mancini](https://cse.unl.edu/~choueiry/Documents/Bordeaux-Cadoli-Mancini-JAIR2008.pdf).

## Can the specified dial be set safely?

Let H be any 3-CNF on triples of distinct variables. For each clause (a, b, c) use a fresh variable w and replace it by the two clauses below. Here each tuple denotes an OR and all tuples must hold.

```text
(-s, a, w)
(-w, b, c)
```

With switch s off, setting all helpers to 0 works for any original assignment. With s on there is a choice of w exactly when the original clause is true. Because helpers are private to their clauses, the switch can be on exactly when H is satisfiable. Thus checking safety of a specified value on a promised-solvable input is NP-hard. An opening key witnesses a yes answer.

## Does a specified repair work for every key?

Extend this formula by adding fresh j and p and the clauses below.

```text
(-s, -j, p)
(-s, -j, -p)
```

They enforce that when s is on, j must be off. Both values of j occur in working keys with s off, so setting j on is always safe. Consider the specific rule that changes just j from 0 to 1.

* If H is unsatisfiable, every key has s off. Flipping j alone always works.
* If H is satisfiable, there is a key with s on and j off. Flipping j alone breaks a clause. In fact there are more keys with j off than with j on. The s-off keys are evenly split and the extra s-on keys have j off. No repair that preserves the dials it reads and uses one XOR mask per path can inject this larger side into the smaller side.

Consequently the universal validity of this particular single-bit repair is coNP-complete. It is coNP-hard by the reduction from UNSAT, and a counterexample key can be checked in polynomial time. The reduction also gives coNP-hardness of existence of a repair in this model for a prescribed target and direction. It gives no coNP upper bound for arbitrary existential choices of a repair.

This does not rule out efficient discovery on structured families or let us conclude P differs from NP. An algorithm may choose a different target, provide a sufficient proof for a restricted case, or use a different operation altogether.

The routine `check_hardness` in [audit.py](audit.py) checks every subset of the eight signed clauses over a common triple, including the empty subset. Exactly one of the 256 inputs is unsatisfiable. These finite checks verify the implementation of the reduction. The general conclusion follows from the argument above.
