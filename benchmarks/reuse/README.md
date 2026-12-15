# LockLab Unified and repeated subproblems

**Solver improvements** · [Unified benchmark](../unified/competition/) · [Combined evidence](../../experiments/combined/) · [Note 15](../../experiments/repetition/)

**15 December 2026 · Exploratory comparison · Five shuffled rounds**

Keep Unified as the default. The main advantage of Note 15 is its ability to solve a group once for every possible interaction with the rest of the formula. Recognizing copies of that group is a separate optimization. A pilot that waits for 128 main search splits before trying Note 15 preserved coverage on this sample. It helped on a constructed class of impossible locks. There is no evidence of a general speedup.

## What we measured

Times are milliseconds. We took the median of five calls for each formula and then the median across the indicated formulas. A dash means that we did not time that configuration for that row.

| Input | Count | Stock Unified | Note 15 | Note 15 without reuse | Equality substitution + Unified | Pilot |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Archived main suite | 2,160 | 0.356 | — | — | — | 0.359 |
| Scrambled grids that fit both | 256 | 0.152 | 0.700 | 0.503 | — | 0.148 |
| Earlier linked lock, 69 dials, impossible | 1 | 275.92 | 5.43 | 3.80 | **1.13** | 6.61 |
| New 53-dial cross-group lock, impossible | 1 | **1.49** | 7.29 | 6.52 | 2.47 | 7.98 |
| New 77-dial cross-group lock, impossible | 1 | 39.39 | 9.96 | **9.01** | 42.48 | 12.33 |
| New 89-dial cross-group lock, impossible | 7 | 207.74 | 16.30 | **10.36** | 221.41 | 18.97 |
| Same 89-dial construction with a key | 7 | **1.36** | 15.94 | 9.99 | 3.71 | 1.47 |

The seven cases on each 89-dial row consist of one formula and six signed permutations with reordered clauses and literals. They test sensitivity to presentation and represent one underlying source of hardness. A one-clause change separates the solvable and impossible pairs. The pilot won all seven impossible pairs against Unified. The median paired speed ratio was 11.02. On the seven solvable pairs it won one. Standalone Note 15 lost all seven solvable pairs.

The full [audit](results/audit.txt) also reports unsuccessful designs, including one-hot and at-most-one groups. We designed and explored these stress families after seeing Unified's branching behavior. The comparisons are exploratory and include selected cases. Unmodified Unified uses compiled C++ with a Python wrapper. Note 15 runs in Python. Comparing their times includes those implementation differences.

## Why this example matters

Begin with five core dials. For every triple require at least one zero and one one. Any assignment to five dials has three equal values, so this is impossible. Removing just the all-positive clause on the first triple allows the core key `00011`.

Attach $k$ groups of six dials. Split each group into two triples $A$ and $B$. Every triple meeting both halves must contain both bit values. At least two members of $A$ agree. All of $B$ must have the opposite bit, which forces every member of $A$ to agree. Thus each group allows exactly `000111` or `111000`. Connect the first two dials $a,b$ of each group to a previous dial $t$ by

$$
a\lor\neg b\lor t.
$$

Since $a=b$ in every valid group, this connector imposes no condition on $t$. Every group has two choices, but neither choice can fix the impossible core. There are no opposite-padding pairs revealing the equality to the earlier substitution pass. The implementation verifies that this pass leaves the input intact. At $k=14$ there are 89 dials, 538 clauses and $2^{14}$ possible arrangements of the attached groups. We do not claim a particular search order must visit all of them. Stock Unified made 16,559–17,439 main splits across the seven impossible variants, with a median of 16,845. On each solvable variant it made 14.

**A constant bound for this family.** Under the precise graph rule of Note 15 the optimum largest private group size is $\lambda=4$ for every $k\ge1$. Every six-dial group induces a complete graph. The first removal touching that graph must take at least four vertices to leave at most two neighbors. No two-occurrence helper qualifies in the original formula. Conversely remove the four dials other than $a,b$ in each group, then remove $b$ with neighbors $a,t$. The remaining connectors are at most binary. Three core dials other than the first core dial can then be removed, leaving only binary clauses. This gives a linear number of constant-size tables. In a separate check the solver at cap four used exactly 50 local assignment trials on each original impossible example with 2, 4, 8, 12 and 14 groups. This excludes the cost of recognizing matches and assembling tables. The timed rows above use the default cap, which can choose larger groups. This result is specific to this family and rule.

## Pilot and limits

1. Run a temporary copy of Unified with a 128-main-split budget. This threshold was chosen for this trial and has not been optimized. It is unrelated to the compiled 128-variable input limit.
2. If the next split would exceed the budget, return a separate control signal and run Note 15 on the original formula with its default cap, the integer part of the base-two log of canonical input length in bits.
3. If it returns `OUTSIDE`, restart full Unified on the original instance. No branch state is reused. A refusal never counts as an impossibility decision.

Stock Unified and the pilot decided every one of the 2,440 inputs. In the archived suite Unified required at most 22 splits. The pilot never changed methods there. A separate untimed Note 15 pass decided two archive cases and declined 2,158. The archived suite contributed no new coverage. The grid comparison covers 255 solvable and one impossible case of the previous experiment. One 212-variable grid was excluded. The large 68,640-dial example also exceeds Unified's input limit, so its local trial savings cannot be reported as a speedup against Unified.

Only 10 of the 2,440 formulas switched methods. The smaller 53-dial impossible case shows the risk of switching too soon. Two extra untimed checks in [fallback.txt](results/fallback.txt) deliberately force refusal and a correct restart at the real split cap. A separate zero-budget smoke test exercises all control paths. There is no general polynomial-time guarantee.

## Reproduce

Use Python 3.12, Linux or WSL, and a C++17 compiler with 128-bit integer support. Run these commands from `benchmarks/reuse`. The scripts import [Note 15](../../experiments/repetition/) from this checkout. The scripts check the SHA-256 digests of Unified, its earlier substitution pass and the archived inputs. The pilot modifies only temporary copies.

```sh
python -B -S audit.py --repo ../..
python -B -S fallback.py --repo ../..
python -B -S compare.py --repo ../.. --rounds 5
python -B -S audit.py --repo ../.. --data rerun
```

To try one pair on the included block solver, run

```sh
python -B -S ../../experiments/repetition/fold.py examples/cross-89-unsat.cnf --cap 4 --width
python -B -S ../../experiments/repetition/fold.py examples/cross-89-sat.cnf --cap 4 --width
```

The original run used one CPU affinity slot on an AMD EPYC 9V74, Python 3.12.16 and GCC 14.2. All modes received the same in-memory clauses. Measurements include conversion, all solver work, answer production and any fallback. They exclude compilation, file access and independent grading. Each SAT key was checked against its original clauses. Negative cases used the archived labels, the all-eight-clause contradiction or the five-dial counting argument. We did not machine-check a separate refutation for each negative call. The [per-formula results](results/per_case.csv) include digests, routes, counts and median times. [Raw calls](results/calls.csv.gz) record all 27,320 timings, randomized order, answers and keys. The 256 grids were regenerated using the Note 15 seeds. Measurements will vary across runs.
