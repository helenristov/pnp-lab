# LockLab Unified · Note 13

[Benchmarks](../README.md) · [Ten-way results](competition/) · [Illustrated paper](../../research-notes/LockLab-Note-13.pdf) · [Bound and proof](bound.md) · [Run guide](../../RUNNING.md#locklab-unified) · [Download the demo](https://raw.githubusercontent.com/helenristov/pnp-lab/main/benchmarks/unified/LockLab-Unified.html)

A research prototype for combining the Boolean Lock Lab experiments in one SAT search. It uses only LockLab methods. It has no external SAT engine, training phase or answer lookup. This is an independent implementation of selected ideas from the [twelve studies](https://github.com/helenristov/pnp-lab/tree/1e05826e8bceb878e2ebc70a4a7bb37e1b08c027). The external solvers run as competitors only.

**What worked** · On 100 constructed locks, putting the hidden links and parity equations in one system decided every case before the first trial. The same compiled search that discarded the equations after its first candidate needed 93,463 main search splits in total. The simpler combination of retained parity and local implications already avoided all main splits on those locks, using 124 trial settings.

**What cost time** · On the 2,160 published locks the combined engine made 8.7% fewer main splits than the compiled restart control. Its median time was 9.8% higher. The repair checks used additional work. In the [ten-way comparison](competition/), Unified ranked first by mean PAR-2 at 0.471 ms. Removing 40 parity contradictions moved it to third. Those timing methods differ.

## Try it

Save the [interactive demonstration](https://raw.githubusercontent.com/helenristov/pnp-lab/main/benchmarks/unified/LockLab-Unified.html) and open it in a browser. Change the second link and try the keys. The page demonstrates a small lock and displays recorded benchmark results.

The full solver runs from this directory on Linux or WSL with Python 3.12 and a C++17 compiler supporting 128-bit integers, such as GCC on x86-64. No Python packages are required. The wrapper builds a temporary shared library on startup. Reuse one Solver object for multiple inputs.

```sh
python3 -S locklab.py examples/impossible.cnf --trace
python3 -S locklab.py examples/possible.cnf --trace
python3 -S locklab.py examples/mixed.cnf --trace
python3 -S locklab.py examples/mixed.cnf --mode restart --trace
python3 -S tests.py
```

```python
from locklab import Solver, read

solver = Solver()
n, clauses = read("examples/mixed.cnf")
answer = solver.solve(n, clauses, trace=True)
print(answer["status"], answer["key"])
print(*answer["trace"], sep="\n")
```

Input is normalized DIMACS CNF with 1–128 dials, up to 100,000 clauses, at most three literals per clause, distinct dial IDs within a clause and a zero terminator for every clause. An empty clause is a contradiction. Dial 1 is the leftmost digit in a returned key. The wrapper rejects unsupported inputs. Search has no timeout by default. Large or hard inputs can take exponential time.

## A combination that can be checked by hand

In [impossible.cnf](examples/impossible.cnf), eight clauses encode two equations.

$$
x_1 \oplus x_2 \oplus x_3=0,\qquad x_1 \oplus x_2 \oplus x_4=1.
$$

Adding modulo two cancels the first two dials. Consequently $x_3 \oplus x_4=1$. Eight more clauses imply $x_3=x_5$ and $x_4=x_5$, so $x_3 \oplus x_4=0$. The combined system yields $0=1$. No key can work. In [possible.cnf](examples/possible.cnf) the final link changes to $x_4\ne x_5$. Four keys now work because the first two dials can be chosen freely and the remaining values follow.

In [mixed.cnf](examples/mixed.cnf), the first algebraic candidate fails an ordinary clause. LockLab retains three equations, discovers that dials 3 and 4 match, proves a one-dial repair that allows dial 6 to be on, then finds and checks the key **101101001**. It makes 26 two-sided-search trial calls and one repair proof check, with zero main search splits. Restart uses two main splits. This example was selected to illustrate the interaction. The other fixtures exercise [block overwrite](examples/overwrite.cnf), [group flip](examples/flip.cnf) and [guarded repair](examples/guarded.cnf).

## What runs together

| Research | Implementation in this solver |
| --- | --- |
| Notes 1–2 · Orientation and algebra | Test complete keys against the actual clauses. Extract linear Boolean constraints from complete sign patterns. |
| Notes 3–5 · Dials, groups and hidden links | Try both values of selected dials. Resolve padded pairs into binary clauses. Detect shared implications, equalities and oppositions. |
| Notes 6–8 · Safe commitments and key capture | Test an overwrite, a propagated group or a flip mask. Keep a verified key discovered inside a trial. Continue with a complete binary search when proofs run out. |
| Notes 9–11 · Conditional repairs and threats | Try up to two adaptive guard readings without changing those guards. Check vulnerable output clauses using original input constraints. Rank all active dials using weighted occurrences. |
| Note 12 · Proof depth | Reduce parity and signed links together after assignments. Prefer balanced single-dial separators on sparse residual graphs. |

The studies also contain lower bounds, exact audits, deeper retry policies and specialized generators. These remain research tools. This implementation uses a bounded subset of their search ideas. It does not reproduce every paper’s procedure or claim the original coverage for genuine repairs. In particular, the 128-dial solver excludes the large scaling constructions.

### Decision rules

1. Four clauses excluding all triples of one parity imply the opposite parity. Clauses $(a\lor b\lor p)$ and $(a\lor b\lor\neg p)$ imply $(a\lor b)$. Two complementary binary exclusions give a signed link. These consequences join a common linear system over $\mathbb F_2$.
2. Propagate units, substitute known dials into the system and reduce it. A row $0=1$ closes the branch. A pivot with no free coefficients forces a dial, which is fed back to the clause queue. A candidate must satisfy every original clause.
3. Probe both values of up to ten ranked dials at the root and four per internal iteration. A failed side forces its opposite. A setting shared by both sides is implied. Opposite outcomes for another dial can justify a signed link at the root. Local assumptions never cross into a sibling branch.
4. At the root, propose a direction with few opposing occurrences. Let $F$ include the commitments already made and let $t$ be the selected literal. A proposed transformation $R$ must set $t$ and preserve commitments. For every affected clause $C$, refute

$$
F(x)\land\neg t(x)\land\neg C(R(x)).
$$

   For conditional repairs include the readings on that path and cover both outcomes of each reading. A single overwrite checks just the threatened clauses. For $(\neg t\lor a\lor b)$ this means ruling out $F\land\neg t\land\neg a\land\neg b$. Group overwrite and flip tests handle all affected clauses. A proof makes the target safe to commit. It does not imply the target was forced, or that a key exists.
5. Speculative repair work has a budget of 32 refutation calls per lock, up to one binary proof split per threat and up to two readings. Failure to certify a proposal leaves the branch available. A key found inside a proof is checked immediately. When no deduction decides the next move, ordinary search covers both sides, stopping on a verified key or exhausting the possibilities.

Every accepted commitment preserves satisfiability. A working key either has the target already or the verified map sends it to a working key with that target. The restricted formula only removes assignments. Unresolved decisions are binary and each fixes at least one remaining variable. This gives the algorithmic reason for completeness on the supported domain, subject to implementation correctness and available resources. There is no polynomial upper bound here. The program returns a key for SAT and a decision for UNSAT. Its trace is a readable summary, not a portable refutation certificate.

## Separate studies

| Question | Check |
| --- | --- |
| How does Unified compare with other solvers? | [Ten methods, 108,000 calls](competition/). |
| Do extra rules save work in one engine? | [Six configurations](#timed-comparison) without a cutoff. |
| Can a proof remove irrelevant choices? | [Two layouts](bound.md) with 0–16 groups. Substitution runs separately from both timed experiments. |
| Do earlier decisions match? | [720 historical records](#historical-replay) from Notes 7, 11 and 12. |

## Timed comparison

One core, five shuffled rounds, six configurations per input. All 67,800 answers matched the reference decisions and every returned key passed the original formula. The two panels have different purposes. Each time below is the median of per-lock median wall times in milliseconds. Work counts are summed once per input.

| Configuration | Published 2,160 | Main splits | New linked 100 | Main splits | New linked solved by initial algebra |
| --- | ---: | ---: | ---: | ---: | ---: |
| Published Parity + Direct | 0.888 | — | 0.583 | — | 26 |
| Restart | 0.316 | 11,105 | 0.145 | 93,463 | 26 |
| Retain | 0.315 | 11,064 | 0.121 | 8,772 | 26 |
| Local | 0.317 | 10,524 | 0.085 | 0 | 26 |
| Links | 0.318 | 10,524 | 0.086 | 0 | 100 |
| Unified | 0.347 | 10,137 | 0.081 | 0 | 100 |

- **Published** runs the actual Parity + Direct adapter in the pinned repository. Its Python control code and native propagation kernel differ from this new C++ implementation. The roughly 2.56× timing ratio mixes algorithm and implementation changes.
- **Restart** uses the new engine, clearing parity after an unsuccessful initial candidate. **Retain** keeps parity active. **Local** adds binary consequences, common implications and separator choices. **Links** also shares discovered signed links with algebra. **Unified** adds bounded repairs. These comparisons measure the feature groups in this order.
- **Published set** consists of 2,000 random SATLIB cases, 80 parity and 80 mixed cases, with 1,095 SAT and 1,065 UNSAT. Every mode solved all cases. Unified committed repairs on 747 locks, 382 solvable and 365 impossible. A commitment on an impossible lock is vacuous. The solver ran 44,412 speculative proof calls with 8,848 internal proof splits in addition to 10,137 main splits. It used the full 32-call budget on 499 locks. Counting only main splits understates the work.
- **New linked set** consists of 50 compatible and 50 contradictory controls of 16, 22, 28, 34 and 40 dials. On contradictory controls the median fell from 0.390 ms in Restart to 0.071 ms in Unified. Each instance joins a parity path plus matching to two padded binary links. Summing vertex equations cancels every internal edge and fixes the XOR of the end dials. A disagreement with the links is impossible. For compatible links set matching edges and one end freely, solve along the path and choose the link dial to match. The two padding bits are free. A signed permutation preserves satisfiability. The solver receives only shuffled clauses. This set was designed to expose that interaction, so it cannot estimate typical SAT speed.
- The measured interval starts from in-memory clauses and includes conversion, solving and producing an answer. The new Python wrapper also rechecks keys inside this interval. Independent grading for all modes is outside. Builds, input reads and replaying certificates are outside. These warm measurements use no time cutoff or PAR-2 penalty. Compare rows within this run. Small timing differences can vary by machine.

[Per-family results](results/summary.csv) · [Raw timed calls](results/runs.csv.gz) · [Environment and source hashes](results/environment.json)

## Historical replay

This separate, untimed check measures complete SAT decisions. The 41 and 130 are subsets. The earlier studies can reuse the same underlying formulas. Keep their denominators separate.

| Input records | SAT | UNSAT | Records with a repair commitment |
| --- | ---: | ---: | ---: |
| Note 7 · 120 earlier stalls with recorded prefixes | 116 | 4 | 0 |
| Of those, the 41 highlighted stalls | 41 | 0 | 0 |
| Note 11 · 500 original and comparison locks | 449 | 51 | 148 |
| Of those, the 130 earlier misses | 130 | 0 | 15 |
| Note 12 · 100 separate 80-dial test locks | 89 | 11 | 33 |

All three replay modes matched the 720 decisions. Finding a complete key on each of the 130 misses does not reproduce the prior exhaustive scan for genuine one-dial repairs. A target may also be forced or belong to a group. [Replay data](results/history.csv)

## Verify and reproduce

The included tests use exhaustive truth tables for all 256 subsets of strict three-dial clauses, 5,000 seeded formulas and six fixtures. They compare five modes, verify every key, inspect accepted commitments and test boundary dials through 128. The recorded run passed 5,262 formulas with 3,386 SAT and 1,876 UNSAT. [Test output](results/tests.txt)

Use the baseline and inputs in this checkout. From the **repository root**, use Python 3.12 on Linux to verify the saved logs, recompile and replay the deterministic tests, or produce fresh timing results for the six configurations. See the separate [ten-way instructions](competition/) for the full competition.

```sh
python3 -B -S benchmarks/unified/check.py
python3 -B -S benchmarks/unified/check.py --replay
python3 -B -S benchmarks/unified/benchmark.py --repo . --rounds 5 --out benchmarks/unified/rerun
```

The checker replays 1,095 stored witnesses, 1,025 contradiction proofs and 40 odd-parity contradictions for the published suite, then verifies the order, outcomes, keys and timing summary. The linked controls have the independent construction above. The historical replay reads independently recorded data, checks available keys and replays the Note 11 and 12 impossibility evidence. The solver receives no labels, old keys or proofs.

**Research direction** · [Bound the remaining independent choices](bound.md#the-bound-worth-extending) after discovering relationships and separating components. Use the cheap clues first. Evaluate a policy that activates more expensive repairs only when short clauses, linked variables or a low threat count predict a useful commitment. Freeze that policy before measuring on unseen locks. Include all probe and proof costs, successful solves, memory and wall time. General SAT still permits exponential search in this prototype.
