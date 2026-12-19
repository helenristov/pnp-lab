# Hidden links between Boolean dials

[Research synopsis](../../SYNOPSIS.md) · [Read Note 05](../../research-notes/Hidden-Links.md) · [PDF](../../research-notes/LockLab-Note-05.pdf) · [Trial data](results/trials.csv)

**Can two dials that never share a clause still have to disagree?** In [this 1,152-dial formula](instances/shuffled1152.cnf), dials 1 and 1,098 do. The detector recovered all 24 planted groups of 48 dials from the clauses. On the 100 unplanted 64-dial inputs, even its one-split variant decided just one and missed every nonconstant equal-or-opposite pair.

[Download the walkthrough](https://raw.githubusercontent.com/helenristov/pnp-lab/main/experiments/hidden-links/Follow-the-Link.html) and open the saved file in your browser. Try `00`, `01`, `10` and `11`. Select each arrow to see the original clauses behind it. The page replays two proof paths and checks complete keys against the embedded input. The [Python solver](links.py) performed the original search. The page works offline.

## Reproduce a deduction

Run from this directory with Python 3.12 and assertions enabled. The Python implementation needs only the standard library.

```sh
python check.py
python links.py instances/equal6.cnf --proof
python condition.py instances/S.cnf --depth 2
python replay.py
```

The six-dial ring returns `SAT`, `000000`, one signed group and 15 pairs. [S](instances/S.cnf) has one solution. [U](instances/U.cnf) has none. Both initially produce zero new rules. Depth two resolves both. The standalone [replay](replay.py) checks the successful deductions in the three large examples without importing the detector.

For the large experiments, an optional C++17 implementation accelerates the trial loop. On Linux, macOS or WSL, build it in this directory. Leave the resulting executable here. The driver automatically uses it if present. Use `--python` to select the reference loop explicitly.

```sh
c++ -std=c++17 -O3 sweep.cpp -o sweep
python links.py instances/shuffled1152.cnf
python links.py instances/mixed1120.cnf
python condition.py instances/projective255.cnf --depth 1
python check.py --full
```

The full check rewrites nothing here. It generates ten result files in a temporary directory and compares each to the saved text. Allow several minutes with the accelerator. Pure Python is much slower on the largest cases. We tested Python 3.12.16 and GNU C++ 14.2.0. The independent exact counter can take exponential time and supplies no information to the search.

## What the algorithm does

- **Probe.** Assume one literal, or two literals on distinct variables. Keep those units, all existing short clauses and the binary remainder of each triple with a falsified literal. With the units, this is equivalent to simplifying the touched clauses. Ignore untouched triples. The short formula is a relaxation, so a contradiction there rules out the trial in the full formula. A successful short test proves nothing about the discarded triples.
- **Learn.** A failed trial of A yields ¬A. A failed trial of A and B yields ¬A ∨ ¬B. The test uses a 2-SAT graph. A binary rule p ∨ q gives the edges ¬p → q and ¬q → p. A literal and its negation in the same strongly connected component certify impossibility.
- **Merge.** In the graph of established short rules, mutually reachable settings are equivalent. If a literal implies its own negation, it is false in every solution. Substitute these facts, drop redundant clauses, and repeat to a fixed point. With no triples left, solve the remaining 2-SAT system and expand a key. `--rounds 1` stops after one sweep and simplification. `--proof` retains each round’s learned clauses.
- **Skip irrelevant pairs.** When every clause has three literals, two variables at graph distance greater than two have disjoint neighborhoods. Their joint short test cannot fail if both single tests pass. If either fails, its unit already suffices. `--all` disables the distance filter. A sweep performs at most 2n² trials. Each successful round adds new short clauses or reduces the variable count. Between reductions there are O(n²) possible short clauses.
- **Optionally split.** [condition.py](condition.py) chooses the most frequent unset dial in the current input, breaking ties by lowest index. Both child formulas inherit the learned clauses. It compares signed groups across every non-refuted branch. An unresolved child stays in the comparison. One verified key suffices for SAT. All branches must fail for UNSAT. A fixed depth is polynomial for this detector. A growing depth can be exponential.

### Reading a result

`SAT` includes a complete key checked against every original clause. `UNSAT` means the checked deductions rule out all keys. `UNKNOWN` means the method stalled. It may still have proved links that help a different solver.

Inputs use DIMACS CNF. Use a `p cnf n m` header and zero-terminated clauses of up to three distinct variable IDs from 1 to n. Dial 1 comes first in the key. A positive literal requests 1, a negative one requests 0. In `groups`, the signed literals in each list agree. For example `[1, -10, 46]` means dials 1 and 46 agree and dial 10 is opposite. `fixed` lists proved constants. `free` counts remaining representatives, which may still constrain one another. A group of k contributes k − 1 links and k(k − 1)/2 pairs including transitive consequences.

## Controlled experiments

| Input | Construction and check |
| --- | --- |
| [Controls](results/controls.json) | Previous locks, plus rings and open paths at 6, 12, 30 and 60 dials. Deleting the last link gives n + 1 keys and no universal pair. |
| [1,152 dials](results/shuffled1152.json) | Seed 73129. Six clauses per link, 6,912 in all. Add 4,608 rules satisfied by every combination of ring orientations. Shuffle positions and consistently flip signs. Each unordered triple occurs once. 1,534,100 short tests yield 1,533 facts and 27,072 signed pairs. Exactly 2²⁴ keys by construction. [Ten smaller controls](results/replicas.json) use seeds 1000–1009. |
| [1,120 dials](results/mixed1120.json) | Seed 102131. Embed [76 rules](instances/blocks28.cnf) across 28 rings of 40 dials. The detector stalls after discovering the groups. Substituting those groups leaves the earlier puzzle up to relabeling. The Note 04 search with a cap of five finishes in five moves in this order. The original order took six moves. |
| [255 dials](results/projective255.json) | Seed 17455. The labels in a triple have bitwise XOR zero. Every pair appears once. 130,050 initial tests learn nothing. Fixing dial 1 in turn to each value forces every bit in each branch. The complementary keys establish 32,385 pairs because the replay proves uniqueness within both branches. Sizes 31, 63 and 127 are also included. |

[design.py](design.py) generates these inputs. The generator records its hidden map separately for auditing. The detector receives only the clauses and variable count. Run `python design.py new.cnf` with a fresh filename to recreate the shuffled 1,152-dial input. [study.py](study.py) produces the structured results, including the combined 1,120-dial experiment. [build_walkthrough.py](build_walkthrough.py) rebuilds the interactive file under `build/` using the saved facts and original clauses.

## Paired random comparison

We reused [Note 04](../safe-groups/) and checked all 1,500 hashes and exact counts. Each formula has 4n signed clauses drawn without replacement from all eight sign choices per increasing triple. Each size has 100 inputs. One Python random stream advances through each row in the given order.

| Seed | Dial counts |
| --- | --- |
| 20261213 | 4, 5, 6, 7, 8, 9 |
| 20261214 | 10, 12, 14, 16 |
| 20261215 | 20, 24, 32, 48, 64 |

[Per-size results](results/trials.json) and [individual runs](results/trials.csv) use `one` for one sweep, `closure` for repetition to a fixed point, and `split` for one optional outer split after a stall. They decided 623, 884 and 1,250 formulas respectively. For a split, `tests` includes both children and their parent. Single-run `rounds` and `added` are blank for trees. Import keys as text. Hashes cover the UTF-8 Python representation of the ordered list of signed tuples.

The [audit](audit.py) uses independent exact search. A scored pair consists of two nonconstant dials whose XOR is constant across all valid keys. Impossible locks and pairs of constant dials contribute zero. It checks every predicted pair and fixed bit on every satisfiable input, including unresolved ones. The one-split method recovered 4,682 of 9,826 scored pairs. All predictions checked out. The sample uses one density and its small sizes dominate the decision count. Neither these counts nor the constructed locks demonstrate a speed advantage over a general SAT solver.

Run `python study.py` or `python trials.py` only to overwrite the corresponding results here. [check.py](check.py) compares tiny cases to exhaustive search, tests the reduction for a perfect equality detector, and replays 4,993 successful deductions across three large controls. It rebuilds the ten arrow proofs from the input and checks the walkthrough against that reconstruction. It also compares the optional accelerator to the reference on selected small inputs when compiled. The common inputs, group search and four reference columns come from [the Note 04 snapshot](https://github.com/helenristov/pnp-lab/tree/01aadf0b003115e47b92a70391f2a62351fb3e76/experiments/safe-groups). See [the proof and further reading](../../research-notes/Hidden-Links.md#what-would-a-perfect-detector-imply) for the assumptions and limits.
