# Finding safe choices in 3-SAT

[Back to the research overview](../../README.md) · [Reference list](../../README.md#7-research-references) · [Saved results](results/summary.txt) · [What happened to the 120 unresolved cases?](../proof-gaps/)

The [six-page note](../../research-notes/LockLab-Note-06.pdf) contains the formal algorithm on pages 2 and 3. The source is [Branch-Repair.tex](../../research-notes/source/branch-repair/Branch-Repair.tex). This directory contains an offline Python implementation, the exact sample selection, the raw traces, the audit, two worked examples and one counterexample.

## What is the idea?

A proposed setting can be *safe* even if some working keys use its opposite. Suppose every working key with dial 5 on could be converted into a working key with dial 5 off. Then whenever a working key exists, at least one has dial 5 off. We can choose that side without knowing any key first.

The challenge is to discover and certify a transformation from the rules themselves. Our earlier five-setting experiment tried to assemble a small repair and committed only its target. Here we try one literal, collect all settings implied by a fixed inference procedure, and check whether that entire block can safely replace the corresponding bits of every key on the other branch. The block may be large. We consider only one such proposal per literal per round. We can miss simple solutions.

## Try it

Run these commands in this directory with CPython 3.12 and assertions enabled. No external packages are needed for solving, testing or auditing.

```sh
python solver.py examples/ring6.cnf --mode control
python solver.py examples/ring6.cnf
python solver.py examples/case24-100.cnf --cap 5
python solver.py examples/case24-100.cnf
python solver.py examples/three.cnf
```

The expected statuses in order are UNKNOWN, SAT, UNKNOWN, SAT and UNKNOWN. The verified keys are `00000001` and `101001010000000110000100`. In the three-dial example there are six keys, so UNKNOWN cannot mean impossible. To compare the two levels of reasoning, try `--level 1` or `--level 2` with the same input.

An input is DIMACS CNF with a header and zero-terminated clauses of at most three literals over distinct variables. A signed integer encodes a literal. For example, `-1 2 3 0` means $\neg x_1\lor x_2\lor x_3$. The first character of a key is the value of $x_1$. A trace step records its reason, the tested literal if any, and the signed assignments actually committed. In a `refuted` step the solver commits the opposite of the tested literal. The `complete` step can set arbitrarily many variables, even under a repair cap.

## Algorithm in standard notation

Choose a level $j\in\{1,2\}$. Write $G$ for the current formula, $H$ for committed settings, $\bar\ell$ for the opposite of literal $\ell$, and $G|_W$ for the formula with all settings in $W$ applied. A partial assignment is a consistent set of true literals.

- $P_1(G,A)$ starts with the assumptions $A$, propagates all unit clauses, and returns the accumulated assignments or a proved conflict $\bot$.
- $P_2(G,A)$ also tests unset literals one at a time. Whenever a test leads to a contradiction under $P_1$, commit its opposite locally, propagate and restart. The output is a set of implied settings or a proved conflict. The absence of a conflict cannot establish satisfiability.

Start with $G=F$ and $H=\varnothing$. A commit of $W$ replaces $G$ by $G|_W$, adds $W$ to $H$, and returns to step 1. Test variables by number, negative sign first.

1. If no clauses remain, fill unset variables with zeros, verify the original clauses and return SAT. If $P_j(G,\varnothing)=\bot$, return UNSAT. Otherwise commit any nonempty result.
2. For each trial literal $\ell$ compute $W=P_j(G,\{\ell\})$. On a conflict, commit $\bar\ell$ and restart. If $W$ satisfies every clause, commit $W$ and finish. Otherwise retain the pair $(\ell,W)$ for step 3. Process all trials before considering any repair.
3. For each retained proposal in order, ignore all clauses satisfied by $W$. In every other clause $C$ remove each false literal, giving $D=C\setminus\{\bar w:w\in W\}$. Ignore unchanged clauses $D=C$. For **every remaining clause separately**, require

$$
P_j\left(G,\{\bar\ell\}\cup\{\bar d:d\in D\}\right)=\bot.
$$

4. Commit the first proposal that passes every check. If none passes, return UNKNOWN.

**Why it works.** Any old solution that satisfies $\ell$ already agrees with $W$. Any old solution that satisfies $\bar\ell$ has to satisfy each surviving disjunction $D$, since trying to falsify it caused a contradiction. Those literals are unchanged when we overwrite the proposed bits. Thus any original key can be mapped to a key agreeing with $W$. The reverse implication is immediate, since a key satisfying $G\land W$ satisfies $G$.

The procedure makes at most $n$ commitments. For fixed level each pass is polynomial, but a pass may fail to make progress. A complete solver can continue from the remaining formula. No completeness or speedup theorem is claimed.

## Reproduce the comparisons

```sh
python tests.py
python screen.py
python experiment.py --workers 4
python audit.py
python check.py
python summary.py
```

The commands check the earlier selection, rerun seven configurations, regenerate `results/runs.jsonl` and `results/audit.csv`, and print a summary. The screen and cross-check require the neighboring [Hidden Links directory](../hidden-links/). Select `--workers 1` for a single worker. See [summary.txt](results/summary.txt) for the original output and SHA-256 digests. The tests compare 660 small cases with truth tables in all seven configurations, then test the worked examples and rings of several sizes. The exact audit can take exponential time.

| Configuration | Meaning | Prior 220 decided | Fresh 100 decided |
|---|---|---:|---:|
| control1 | Unit propagation inside probes | 0 | 0 |
| repair1 | Same with repairs | 0 | 0 |
| control2 | Failed-literal elimination inside probes | 69 | 2 |
| direct2 | Same, plus groups that satisfy every touched clause directly | 80 | 5 |
| cap1 | Level 2 with one-setting repairs | 141 | 52 |
| cap5 | Level 2 with repairs up to five settings | 141 | 53 |
| repair2 | Level 2 with the whole implied block eligible | 146 | 54 |

Every variant has the same outer trial phase. The optional cap counts the settings written by a proposed repair, including its starting literal. It never truncates a proposal. A wider block may leave some old bits unchanged. These are exploratory comparisons. The two width caps and direct-satisfaction control were added after inspecting initial runs.

The 220 inputs were chosen for earlier failures. On those cases the unrestricted method gained 69 SAT decisions and 8 UNSAT decisions over level-2 probing. It used 13,921,852 calls to unit propagation compared with 3,054,965. Counts include partial and failed calls, whose costs vary. There was no wall-clock comparison with a complete solver. One decision made by direct satisfaction on input 64/99 was missed by the full variant, which chose an earlier safe move. The choices preserve satisfiability, yet the remainder can be harder for this incomplete procedure.

## Inputs and audit trail

- [cohort.csv](cohort.csv) freezes the earlier sample of 250 unresolved [Hidden Links inputs](https://github.com/helenristov/pnp-lab/tree/51a831c9b7a63d6cd1f2d5c61b169122cfc32e8f/experiments/hidden-links) and their status in the later five-setting screen. [screen.py](screen.py) checks the selection against the Note 05 trials.
- The earlier [bounded procedure](bounded.py) builds a repair by adding a literal from the first affected rule it cannot yet prove. It tries up to five settings but commits only the first. If a change leaves clauses, it tries Hidden Links with one split on the original rules and the committed settings. This found 23 keys directly and seven more after the split. The later `cap5` comparison uses a different rule. It infers a whole block by propagation, skips blocks wider than five, then commits every setting in an accepted block. All seven new configurations start from the original formulas.
- [experiment.py](experiment.py) draws 100 samples at each of 20, 24, 32, 48 and 64 variables using the earlier stream seeded with 20261215. It retains 1, 9, 35, 76 and 99 cases respectively. A separate stream seeded with 119731 draws 100 additional 64-variable inputs, with no filtering. In every case the generator samples $4n$ distinct signed triples without replacement from $8\binom n3$ possibilities. Two distinct clauses may use the same three variables. Each SHA-256 covers the ASCII representation of the ordered Python list of signed tuples.
- [solver.py](solver.py) takes only the clauses, variable count and method settings. It never reads a ground-truth label. [runs.jsonl](results/runs.jsonl) contains every committed step, any final key, and operation counts. It contains no formal DRAT or SR proof files.
- [audit.py](audit.py) uses a separate exact branching search to partition the solutions into disjoint cubes. A cube fixes some variables and leaves the rest free. It verifies each forced step, every reported key and impossibility, and the effect of every accepted repair on the old solution cubes compatible with prior commits. It checks the conclusions independently of the proposal engine.
- [audit.csv](results/audit.csv) records solution counts and all seven outcomes per input. In each run, `two_sided` counts repairs where both polarities of the seed had compatible solutions. `max_width` is the largest number of proposed settings in an accepted repair. `max_change` is the largest number of bits that such a move changes in any compatible old key, zero if no change was witnessed.
- [summary.py](summary.py) computes the paired comparisons and verifies the two 24-bit keys linked by the repair on page 1. For this input the verified block touches 86 clauses, directly satisfies all 86, and leaves a single clause on three variables. It sets 20 positions and changes at most 17 bits in an actual old key.

## Papers behind the design

1. [Gwynne and Kullmann, Generalising unit-refutation completeness and SLUR via nested input resolution](https://arxiv.org/pdf/1204.6529v5), Definition 4.3. This motivates the two propagation levels.
2. [Buss and Thapen, DRAT and Propagation Redundancy Proofs Without New Variables](https://lmcs.episciences.org/7400), Definitions 1.12 and 1.13. This supplies the formal redundancy framework.
3. [Heule, Kiesl and Biere, Encoding Redundancy for Satisfaction-Driven Clause Learning](https://fmv.jku.at/papers/HeuleKieslBiere-TACAS19.pdf). See formula relations and the search for redundancy witnesses.
4. [Anders, Codel and Heule, Simplify, Order, Break, Repeat](https://doi.org/10.4230/LIPIcs.SAT.2026.4), Definition 2. The repair interpretation is especially useful here. Level 2 permits stronger conflict tests than ordinary propagation redundancy.
5. [Bonacina, Bonet, Kolokolova and Lauria, Conditional Autarkies: Hard Formulas Made Easy](https://doi.org/10.4230/LIPIcs.SAT.2026.8), Section 2.1. The direct control uses ordinary autarkies.

The trial order, one candidate per literal, and the seven comparisons are choices for this experiment. The procedure can stop with `UNKNOWN`. These results leave P versus NP open.

## Optional typesetting

The [build instructions for Note 06](../../research-notes/source/README.md#note-06) use LaTeX and an optional Python script for the page headers. Neither is needed for the experiments.
