# Local and algebraic solvers

These experiments accompany [note 01](../../research-notes/LockLab-Note-01.pdf) and [note 02](../../research-notes/LockLab-Note-02.pdf). The solver receives the clauses alone. It tries to find a mask of reversals that makes the displayed all-ones setting solve the puzzle. The original key is the bitwise complement of the mask.

Use Python 3.12 with the standard library. Run the following from the `experiments/algebraic` directory.

## Note 01 · Compare two locks with the same key

```sh
python orientation.py --dimacs results/lab.cnf -k 3
python orientation.py --dimacs results/twin.cnf -k 3
python orientation.py --dimacs results/twin.cnf -k 4
```

The first run recovers `010110101101`. The second returns `UNKNOWN`. Widening the local groups to four variables in the third run recovers the same key. Run `python orientation.py` without arguments to repeat the relabeling tests, controls and 600 sample checks for the first paper.

## Note 02 · Solve the twin using algebra

```sh
python algebraic_lock.py results/twin.cnf -d 3
python algebraic_lock.py results/twin.cnf -d 4
```

Degree three returns UNKNOWN. Degree four recovers the key **010110101101** and the flip mask **101001010010**. Strings read from dial 1 on the left to dial n on the right. The integer form used internally and in examples.json puts dial 1 in the least significant bit.

- SAT supplies a key checked against every original clause.
- UNSAT means the algebra derived the contradiction 1 = 0 before making provisional choices.
- UNKNOWN means the chosen procedure could not decide the instance. Try a higher degree or use an exact check on a small input.

To skip greedy completion, add `--direct-only`. To use another puzzle, pass a DIMACS CNF with exactly three distinct variables per clause. A positive integer means the dial should be 1, a negative integer means it should be 0, and a trailing 0 ends each clause. At least one literal in every clause must hold.

## Reproduce the algebra experiments

```sh
python reproduce.py
```

This regenerates the results folder. Leave Python assertions enabled. To reproduce one part, append `examples`, `original` or `larger` to the command. Each sample stream uses the fixed seed shown below. The solver itself is deterministic.

| File | Contents |
| --- | --- |
| algebraic_lock.py | Boolean polynomial equations, elimination, candidate recovery and verification |
| orientation.py | Local baseline from research note 01 and shared problem generators |
| stress.py | Matched 31-dial generator, complete counting by branching with unit propagation, and degree-three prefix tree |
| reproduce.py | Sampling, comparisons, checks and result export |
| results/original.csv | 600 formulas with 4–9 dials, seed 20261213, exhaustive checks |
| results/larger.csv | 400 formulas with 10, 12, 14 or 16 dials, seed 20261214, complete counting checks |
| results/examples.json | Named examples, ranks and prefix trees |
| results/*.cnf | Inputs A and B, lab and twin, ring and ringB, S and U |

The two CSVs use 100 samples per size. Each sample draws 4n different signed triples without replacement. The digest is SHA-256 of the UTF-8 Python representation of the ordered list of signed clause tuples. Import key columns as text to preserve leading zeros. A refutation records the rank when 1 appears. A direct key may include guessed free bits. A conditioned key required greedy completion.

## Inspect the 31-dial pair

```sh
python -c "from stress import pair,tree; print(tree(31,pair()[0]))"
python -c "from stress import pair,tree; print(tree(31,pair()[1]))"
```

The two formulas differ by one sign in clause 3. The unbranched degree-four attempt is inconclusive on both. Each tree entry gives an original-key prefix, its outcome and the recovered key if unique. For S, the branch 01100 fixes five dials, then elimination forces the other 26. All other branches close. For U every branch closes. The exact counter independently checks both answers.

## Limits

At degree four with completion, the method settled all 1,000 sampled formulas. The selected 31-dial inputs expose a failure outside that sample. These are coverage results. No timing advantage or general polynomial-time bound for deciding 3-SAT follows. At full degree the matrix has 2^n columns, so high degrees can exhaust memory quickly.
