# Boolean Lock Lab · The information cost of a safe turn

Exploratory research note 09, prepared with ChatGPT. The arguments have not been peer reviewed. Read the [illustrated paper](../../research-notes/LockLab-Note-09.pdf) for the constructions and proofs. This study extends [One Safe Turn](https://github.com/helenristov/pnp-lab/tree/073970091e1d440ad30b2215e8272bf160ac68cc/experiments/conditional-repairs). The new work makes no claim to a resolution of P versus NP.

[Run from the repository root](../../RUNNING.md#run-the-adaptive-repair) · [Download the standalone study](../../downloads/Safe-Turn-Experiments.zip) · [Paper source](../../research-notes/source/safe_turn_bounds.py)

## Start with the 27-dial example

From the repository root, run `python demo.py 9` for a brief tour. To run the commands below, change into `experiments/safe-turns` or open the extracted standalone folder. The experiments use only the Python standard library. Python 3.12 was used for the recorded outputs. Keep assertions enabled. On Windows you can replace `python` with `py -3.12`.

```sh
python discover.py
python safe_turn.py --blocks 20
python check.py
```

The first command searches the 81 clauses for a way to turn dial 18 on. The second generates and recognizes a 101-dial example from a different family. The third reruns the experiments and compares the results with the bundled files. No network connection, GitHub checkout or SAT package is required.

### The two-reading rule

If dial 18 is on, leave the key unchanged. Otherwise read dial 1. If it is off, read 21. If it is on, read 27. Only two dials are read on a given path. The set of all possible questions contains three dials.

| First reading | Second reading | Flip together | Source keys |
| --- | --- | --- | ---: |
| 1 off | 21 off | 11, 12, 17, 18 | 138 |
| 1 off | 21 on | 11, 12, 17, 18, 19, 20, 22, 23 | 108 |
| 1 on | 27 off | 14, 15, 17, 18, 22, 23, 25, 26 | 27 |
| 1 on | 27 on | 14, 15, 17, 18 | 84 |

These are questions inside a proof about an arbitrary working key. A solver proves all four cases and sets only dial 18. It has no physical feedback or access to a secret target key. A safe turn preserves satisfiability. Both settings may be safe. On this formula the 357 source keys can be repaired and 864 destination keys remain. The all-zero assignment also opens the original lock.

Fixed questions require three readings on this input. A depth-one adaptive tree also has a fixed first question, so two is the exact adaptive minimum. The 18-dial input still needs only one reading. Multiple certificates exist. The new search chooses dial 3 on that input and retains 56 of 92 keys. The older demonstration turned dial 1 on and retained 60.

### How discovery differs from the audit

* [discover.py](discover.py) takes just the clauses and a depth cap. It identifies groups of four clauses on a common triple excluding all bit patterns of one parity. It generates small parity-preserving flip sets and pairwise XORs of these sets. It tries signed targets in decreasing order of the excess of their occurrences over their opposite in the other clauses. For each proposed path and flip, it assumes a changed output clause fails, translates the failure to the input, and tries to derive a contradiction by unit propagation. Every nonempty returned tree is rechecked on all affected clauses. Inconclusive checks are rejected. The verifier uses the same propagation primitive. The independent key audit uses a different method.
* [previous.py](previous.py) enumerates the solutions of each nine-dial grid and filters their Cartesian product through all clauses. It exhausts all smaller fixed guard choices and finds an adaptive tree of minimum depth. To test a leaf it tries every possible destination of one source key. This is complete since one source and its image determine a unique XOR mask.
* [replay.py](replay.py) checks the clause-derived trees on every key and rejects two damaged trees. It tests 20 signed permutations per original lock and replays both narrow detectors on 100 previously generated 64-variable inputs. Neither detector found a move on those 100 inputs. This measures only a first move on each original instance. It says nothing about the outcome of the full solver.
* [safe_turn.py](safe_turn.py) recognizes a switch feeding a set of outputs, each appearing in exactly four switch clauses. For each switch value the two active clauses must force the output to equal one signed input. Each output must be separate from the inputs, and every occurrence of the switch and outputs must be accounted for. After the switch changes, the old output is flipped exactly when the two signed inputs differ. No other constraints can be broken. Failure returns UNKNOWN.
* [audit.py](audit.py) exhausts small examples with a second mask test based on intersecting allowable shifts. It optimizes worst and average adaptive cost separately by memoizing each possible branch. It verifies the six core rows and agreement counts, runs 400 signed and permuted copies at eight sizes, and tests the input-query construction and the [supplementary reduction](supplement.md). Large-instance key samples are generated only after discovery. Assertions check both switch directions.
* [check.py](check.py) calls the routines and compares them with the saved JSON and DIMACS files. The PDF is independent of these tests.

The search heuristics were designed after inspecting these examples. No example-specific target or reading indices are supplied to the discovery functions. The exact audits have exponential costs. In particular, `discover.py` is intended for small formulas with parity structure. It may generate many candidate masks on other inputs. Use `safe_turn.py` for the large switch examples.

## Other commands

```sh
python discover.py inputs/challenge.cnf --depth 1
python discover.py inputs/barrier.cnf --depth 1
python safe_turn.py --cnf data/core.cnf
python safe_turn.py --cnf data/scrambled101.cnf
python safe_turn.py --blocks 1000 --write-cnf example.cnf
python previous.py
python replay.py
python audit.py --save rerun
```

The shallow search on the 27-dial case and the selector test on the core should return UNKNOWN. The proofs of impossibility require the complete checks or mathematical arguments. A negative detector answer alone cannot prove an impossibility. The optional write commands can overwrite files at the paths you specify.

## Numbers and provenance

* [Discovery on 27 dials](data/discovered27.json) tested 990 distinct sets of assumptions and checked 113 touched clause cases in the verification pass. Directly contradictory assumptions count as immediate refutations. [Discovery on 18 dials](data/discovered18.json) used 80 sets and 48 cases. These counts measure operations. Elapsed time depends on the cost of each operation.
* [Prior-lock audit](data/previous.json) includes the full fixed lower checks and minimum-depth trees. [Replay](data/replay.json) records the source groups, controls and relabeling results. The replay seed is 9042026.
* [Construction audit](data/results.json) records the seed 9132026 and the exact cases. The sizes correspond to 1, 2, 3, 5, 10, 20, 100 and 1,000 blocks. At each size 50 fresh signed permutations were generated. The 6,600 source-key trials include all keys at one and two blocks, then four sampled keys per switch value per permutation at larger sizes. A damaged control drops one switch clause and tests that specific target.
* The [core](data/core.cnf), [one block](data/one.cnf), [two blocks](data/two.cnf), padded copies and a [scrambled 101-dial example](data/scrambled101.cnf) are regenerated by the audit. In DIMACS, positive integers refer to on-dials, negative integers to off-dials, and 0 ends a clause. In integer bit sets, dial 1 is the least significant bit. In printed bit strings, dial 1 appears first.
* [challenge.cnf](inputs/challenge.cnf), [barrier.cnf](inputs/barrier.cnf) and [new-inputs.jsonl](inputs/new-inputs.jsonl) come from the [Note 08 input directory](https://github.com/helenristov/pnp-lab/tree/073970091e1d440ad30b2215e8272bf160ac68cc/experiments/conditional-repairs/final). The controlled relabelings are variants of a few constructions. This limits what the results can tell us about general 3-SAT performance.
