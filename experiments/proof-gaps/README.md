# Where the 41 locks stalled

A follow-up to [Boolean Lock Lab, Note 06](https://github.com/helenristov/pnp-lab/tree/bf498686eb1c2b995107d9c859a18e7ace9a37a7/experiments/branch-repair), 13 December 2026. Read [the five-page paper](../../research-notes/LockLab-Note-07.pdf), [research overview](../../README.md), [41 keys](results/41-Lock-Keys.csv) or [all 120 results](results/ledger.csv).

## Start here

Use CPython 3.12 with assertions on. No internet connection or third-party Python packages are needed. Run from `experiments/proof-gaps/`. For commands from the repository root, use the [run guide](../../RUNNING.md#run-the-follow-up).

```sh
python -B verify_keys.py
python -B demonstrate.py
python -B family.py
```

The first command checks both keys for every one of the 116 solvable inputs, including all 41 main cases, against the original clauses. It checks the overlap and the absence of a two-variable autarky at the 19 new stops. The second works through lock 65 and the five-dial example. The third checks the larger family, including the number of assumptions needed for propagation.

To run the method directly, use [solve.py](solve.py). The first two commands resume an archived case. The final two start with the original clauses of a five-dial counterexample.

```sh
python solve.py --case selected-64-65
python solve.py --case selected-64-65 --direct
python solve.py --cnf examples/five.cnf
python solve.py --cnf examples/five.cnf --direct
```

Lock 65 gives two different verified keys. The counterexample gives `UNKNOWN` followed by `SAT`. The `--cnf` option uses the neighboring [Note 06 parser](../branch-repair/solver.py). Direct search can take exponential time.

To regenerate all nine result files and compare them with the included records, choose one command below. The optional Linux accelerator needs a C++17 compiler named `c++` and makes the full run considerably faster.

```sh
python -B reproduce.py --workers 4 --native
python -B reproduce.py --workers 4
```

Each run uses a temporary folder. The native run also compares 2,400 inference results against pure Python. Both runs test 512 small formulas against exhaustive search. Success ends with `All 9 result files match.` The paper is a separate interpretation of the results. The programs reproduce the data.

## What happened?

The original procedure stopped on 74 earlier locks. In 41, an independent audit found at least one valid proposed change that the solver could not justify. We resumed those same 41 locks at their recorded stopping points.

| Procedure | Verified keys | Total calls to P2 |
|---|---:|---:|
| Repair with two extra levels per proof | 22 | 58,059 |
| Pair trials alone | 30 | 139,232 |
| Repair, then pair trials if needed | 41 | 74,150 |
| Direct depth-first search with no depth cap | 41 | 433 |

Both individual methods solved 15 of the same cases. Four additional cases yielded a key only after repairs followed by pairs. An extra level proved a first move in 40 cases. Two proved one in all 41. Six proved all 665 eligible initial proposals when each was tested separately. The deterministic repair runs finished the same 22 at every tested positive depth.

For 18 of the 19 new stalls, each proposed one-seed overwrite spoiled at least one working key. We saved concrete witnesses. One case still had two valid proposals. Both could be proved with three levels. Trying two dials temporarily and propagating gave a full key in each of the 19. The audit also found 164 valid but incomplete pair trials across 14 of them, counting the consequences of both seeds. No pair of bare settings alone satisfied everything it touched at any of the 19 stalls.

We also examined the other 33 earlier stalls and all 46 later stalls. Across 120 cases the combined procedure and the unrestricted comparison each found 116 verified keys and detected four unsatisfiable instances. The four contradictions came from the repair stage. Pair trials alone return SAT or UNKNOWN.

## Exact definitions

A case ID combines sample name, number of dials and original row ID. The sample called `fresh` was new to Note 06 and is reused here. A positive literal `i` sets dial i to one, a negative literal sets it to zero. A clause is an OR. Every clause must pass. The leftmost bit in a key is dial 1. Import `key` and `direct_key` as **text** to preserve leading zeros and precision in a spreadsheet.

Write $G$ for the remaining formula. $P_2(G,A)$ propagates unit clauses from assumptions $A$, then tests each unset dial both ways with unit propagation. If a test gives a contradiction, fix the other value and restart. Stop at a contradiction or when no new implication is found. Having no conflict leaves the result undecided unless the assignments cover all clauses.

1. Try the original procedure first. At a stall, each trial literal $t$ supplies one candidate block $W=P_2(G,\{t\})$. Examine variables in increasing order, zero first. All working keys with $t$ already agree with $W$.
2. Ignore clauses satisfied by $W$. In any other clause $C$, delete literals made false by $W$ to obtain $D$. Ignore unchanged clauses. To justify overwriting the other branch with $W$, for each shortened $D$ prove the conjunction of $G$, $\neg t$ and every negated literal of $D$ impossible. A working key with $\neg t$ then has a true untouched alternative in every affected clause. Overwriting it preserves validity, even if several old keys map to the same new key.
3. For each such proof use a fresh depth budget $d$. A conflict under $P_2$ succeeds. If the clauses are covered or the budget is exhausted without conflict, the proof fails. Otherwise split on the most frequent active variable in the remaining clauses, lowest ID first on ties. Both children must show conflict with budget $d-1$. A failed proof is inconclusive. Commit the first certified block and restart with the original procedure. A comparison called `force` allows the extra reasoning only to refute the opposite literal directly.
4. In the main combined run use $d=2$. If still undecided, test pairs of distinct remaining dials in increasing order, settings 00, 01, 10, 11. Run $P_2$ once per pair setting. Stop at the first assignment covering every remaining clause. Discard inconclusive trials. At most $4\binom{r}{2}$ trials are needed to exhaust the list for $r$ active dials. Fill free bits with zeros and verify the complete original formula. Exhaustion returns UNKNOWN.
5. The direct control splits on the same pivot and tries zero first. It stops at any verified key. To declare a node unsatisfiable, it must prove both children unsatisfiable. Unrestricted search can take exponential time.

The cost column counts top-level P2 calls starting at the Note 06 stalls, excluding earlier work, verification replays, and separate exact audits. Each P2 call may itself perform many unit-propagation tests. This comparison does not measure wall-clock time. Starting directly on the original inputs instead took 446 P2 calls across the same 41. The pair test was designed after inspecting the failures. These selected inputs use four clauses per dial and at most 64 dials. No general speedup or conclusion about P versus NP follows.

## A counterexample and one way to handle it

Require both a zero and a one in each triple $(c,a_i,b_i)$ for $1\le i\le m$. Each triple contributes the disjunction of the three literals and the disjunction of their negations. All outer pairs are distinct. There are $2\cdot3^m$ keys. Every single setting can spoil some working key and forces no other dial. Even with $c$ fixed, an untouched outer pair has no forced value. Supplying just one outer dial per pair leaves both values of $c$ possible and no other value forced. A single round of guesses followed by P2 therefore needs at least $m+1$ guesses to cover every clause. Setting $c$ and all $a_i$ to zero achieves that bound.

For $m=2$, all 40 signed pair trials stall despite 18 keys. Setting each outer pair to 01 in turn satisfies all clauses involving that pair. This partial assignment is called an autarky. The routine `easy_pairs` in [family.py](family.py) searches for any two such settings without a list of the intended pairs. It solves this family. It can also return no answer. This separate control did not contribute to the main comparison.

## Data and programs

- [inputs/stalls.jsonl](inputs/stalls.jsonl) holds the original clauses, their SHA-256 digests, and the Note 06 commitments. There are no solution labels in this file. To reconstruct the cases from the matching Note 06 snapshot in this checkout, run `python -B prepare.py ../..`. It checks the pinned Git object IDs at commit `bf498686eb1c2b995107d9c859a18e7ace9a37a7`. The input digest is `1df8f52daea2531a851873b2601d919149dc747eb4f3c742704357fa63581320`.
- [instances.py](instances.py), [reference.py](reference.py), [kernel.py](kernel.py) and optional [fast.cpp](fast.cpp) implement input validation and inference. The implementation supports normalized clauses of width at most three and variable indices from 1 to 64.
- [probe.py](probe.py) writes [results/probes.jsonl](results/probes.jsonl). Here `repair2` means two extra levels beyond Note 06. The previous project's configuration called `repair2` used P2 without these extra levels, corresponding to `repair0` here.
- [pair_search.py](pair_search.py) writes [results/pair_search.jsonl](results/pair_search.jsonl). The fields `raw`, `plain` and `hybrid` refer respectively to pair trials on the original input, at the old stall, and after the new depth-two repairs.
- [exact.py](exact.py) separately partitions the solutions into disjoint partial assignments with free bits. [results/exact.jsonl](results/exact.jsonl) records counts and candidate checks. The labels `proof`, `proposal` and `impossible` mean an eligible candidate existed, no candidate qualified on a satisfiable case, or there was no key. The solver never reads the exact records.
- [examine.py](examine.py) replays the steps against the solution sets and writes [results/analysis.jsonl](results/analysis.jsonl). In this file only, `hybrid` means repairs then depth-limited direct search. [controls.py](controls.py) writes [results/controls.jsonl](results/controls.jsonl) with unrestricted comparisons, Python proof checks and a separate prefix audit.
- [pairs.py](pairs.py) writes [results/pairs.jsonl](results/pairs.jsonl) for the 19 earlier and 20 later secondary stalls. Each `rejected` row stores the tested seed, the one-based residual clause index, a valid key and the broken key after the overwrite. This retrospective stage examines every pair even when the solver would have stopped early.
- [report.py](report.py) produces [results/ledger.csv](results/ledger.csv) for all 120, [results/41-Lock-Keys.csv](results/41-Lock-Keys.csv) for the main 41, and the text in [results/summary.txt](results/summary.txt). For the worked example look for `selected-64-65`.

The raw [witness log](results/pairs.jsonl) includes 19 earlier and 20 later secondary stalls. Use the `selected-` prefix to reproduce the reported 164 partial trials on 14 of the 19 earlier locks. A signed pair can imply additional settings. This is why an eligible partial repair can exist even when no bare pair satisfies all the clauses it touches.

## Reading

- [Gwynne and Kullmann on generalized unit propagation](https://arxiv.org/pdf/1204.6529v5#page=17)
- [Buss and Thapen on propagation and substitution redundancy](https://lmcs.episciences.org/7400/pdf#page=8)
- [Bordeaux, Cadoli and Mancini on fixability](https://arxiv.org/pdf/1401.3430#page=12)
- [Kullmann and Marques-Silva on autarkies](https://arxiv.org/abs/1505.02371)
