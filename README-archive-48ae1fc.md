# Boolean Lock Lab · P vs NP

[Try the 12-dial lock](https://boolean-lock-lab.helen-ristov.chatgpt.site/) · [Run the code](#quick-start) · [Eight papers](#research-papers) · [Results](#experimental-results) · [Proof limits](#what-would-settle-the-question) · [References](#research-references) · [Letters](#historical-letters)

**Can we prove a dial is safe to turn before we know a working combination?** Sometimes. The lock is a 3-SAT formula with visible rules. A **forced** setting occurs in every working key. A **safe** setting keeps at least one working key possible whenever one existed. Finding one key only requires the second guarantee.

## Summary

[One Safe Turn](papers/One-Safe-Turn.pdf), the eighth study, tests a repair that reads a fixed set of other dials and uses their values to choose which bits to flip. Those readings are hypothetical. We prove that every possible reading has a valid repair, then fix only the target dial.

| Constructed lock | Working keys | Fewest other dials read | Safe setting | Keys left |
| --- | ---: | ---: | --- | ---: |
| [18 dials, 57 clauses](experiments/conditional-repairs/final/challenge.cnf) | 92 | 1 | Dial 1 on | 60 |
| [27 dials, 81 clauses](experiments/conditional-repairs/final/barrier.cnf) | 1,221 | 3 | Dial 18 on | 864 |

These are exact minimums for **one fixed flip pattern per reading of unchanged dials** on these examples. The program found the 18-dial move from the clauses. An exhaustive analysis found the 27-dial rule. A separate verifier checked its eight cases using the clauses alone. [See the proof and limits](#how-a-conditional-repair-works).

**A separate change to the solver recovered keys it was discarding.** Some attempts to prove a choice impossible had already produced a working key. Checking that key immediately reduced calls to the inference routine by **79.5%** on 120 earlier cases. Direct search still used far fewer calls. [Compare the methods](#what-changed-when-the-solver-kept-keys).

| Outcome with immediate key verification | [120 earlier cases](experiments/conditional-repairs/final/captured.csv) | [100 new cases](experiments/conditional-repairs/final/new.csv) | Resolved? |
| --- | ---: | ---: | --- |
| `SAT` · A complete key passed every original clause | 116 | 92 | Yes |
| `UNSAT` · No key can satisfy all the clauses | 4 | 8 | Yes |
| `UNKNOWN` · The procedure reached neither conclusion | 0 | 0 | No |

**P versus NP remains open.** Both a verified key and a proof of impossibility answer the decision question. Only `UNKNOWN` leaves an individual case unresolved. Even for the cases we can decide, a [general proof](#what-would-settle-the-question) needs a polynomial worst-case bound covering **every** input. The [27-dial example](#how-a-conditional-repair-works) still stops the bounded search, even though the all-zero key opens it.

[Short synopsis](SYNOPSIS.md) · [New paper](papers/One-Safe-Turn.pdf) · [Code and raw results](experiments/conditional-repairs/) · [Previous 41-lock study](papers/Examining-41-Locks.pdf) · [41 verified keys](experiments/proof-gaps/results/41-Lock-Keys.csv)

## Quick start

Use **Python 3.12** with its standard library. Clone the repository below or [download the ZIP](https://github.com/helenristov/pnp-lab/archive/refs/heads/main.zip). If you already have a copy, open its top-level folder and skip the first two commands.

```sh
git clone https://github.com/helenristov/pnp-lab.git
cd pnp-lab
python demo.py
python verify.py
```

[demo.py](demo.py) runs one example from each study. Use `python demo.py 8` for just the latest study. [verify.py](verify.py) checks saved inputs, witnesses and comparisons. It ends with `Saved results checked for all eight studies.` [Full regeneration and individual commands](#reproduce-the-work) are below.

## How the lock works

A dial is a Boolean variable. A **literal** asks for one setting, such as `x₁` for on or `NOT x₁` for off. A **clause** joins three literals with OR. The lock joins all clauses with AND. A dial can appear in many clauses, so one turn can help one rule and hurt another. The connection comes from the shared rules.

On the [12-dial demo](https://boolean-lock-lab.helen-ristov.chatgpt.site/#smart), `x₁ OR x₂ OR x₃` fails exactly when the first three bits are `000`. All nine other dials are free, so that single clause rules out 2⁹ = 512 combinations.

| What the rules establish | Candidates left |
| --- | ---: |
| Twelve unset dials | 4,096 |
| Exclude the prefix `000` | 3,584 |
| The first seven rules together exclude seven different prefixes | 512 |
| The surviving prefix `111` lets the last nine rules force one dial each | 1 |

**Checking** the key `111111111111` takes one pass through 16 rules. **Finding** it by counting up from zero takes 4,096 trials. Reasoning from the clauses skips whole groups of keys. This example was designed to make that shortcut visible.

<details>
<summary>Why the research version prints a different key</summary>

The [research input](experiments/algebraic/results/lab.cnf) reverses the labels marked by `101001010010`, including their appearances in every rule. The same solution now reads `010110101101`. XOR with the mask undoes the relabeling. The [lab test](tests/lab.test.mjs) compares all 4,096 assignments in the two encodings.

</details>

## Research papers

These exploratory notes were prepared with ChatGPT for Boolean Lock Lab in December 2026. Each row links a paper to the code and data behind it.

| Study | Finding and limitation | Reproduce |
| --- | --- | --- |
| 01 · [All-Ones Orientation](papers/All-Ones-Orientation.pdf) | We can relabel any working key as all ones. A successful mask also gives back the key, so choosing the mask carries the original search problem. Local triples solved every relabeling of the demo but missed a second lock with the same key. | [Local solver](experiments/algebraic/orientation.py) |
| 02 · [Algebraic Lock](papers/Algebraic-Lock.pdf) | We turned clauses into equations over bits. Raising the maximum degree from three to four solved the second lock. Two 31-dial inputs still stalled. | [Equations and tests](experiments/algebraic/) |
| 03 · [One Safe Dial](papers/One-Safe-Dial.pdf) | Testing all eight settings of dials 1, 2 and 5 before applying algebra settled both 31-dial cases. One had a unique key and the other had none. The bounded method stalled on a 28-dial lock with 26,411 keys. | [Probes and exact solver](experiments/safe-dial/) |
| 04 · [Safe Groups](papers/Safe-Groups.pdf) | Setting dials 5–9 to `01000` settled all 18 clauses they touched. Six moves finished the 28-dial puzzle. A group limit of five failed on a six-dial ring. | [Group search](experiments/safe-groups/) |
| 05 · [Hidden Links](papers/Hidden-Links.pdf) | We proved that all 15 pairs in the ring must agree, even though either value works on each dial. The detector also recovered 24 planted groups from 11,520 clauses. It missed every varying linked pair in the random 64-dial subset. | [Detector](experiments/hidden-links/) · [Worked proof](papers/Hidden-Links.md) |
| 06 · [Finding Safe Choices in 3-SAT](papers/Branch-Repair.pdf) | We tested whether rewriting a block of bits could turn every existing key into a valid key with our chosen setting. The method decided 146 of 220 earlier misses. Even a three-dial lock can defeat its proposal rule. | [Repair algorithm](experiments/branch-repair/) |
| 07 · [Where the 41 Locks Stalled](papers/Examining-41-Locks.pdf) | Stronger proofs and a final pair trial resolved 120 recorded stalls, including the 41 studied in depth. A connected family of locks exposes the limit of that final trial. | [Follow-up study](experiments/proof-gaps/) · [Results](experiments/proof-gaps/results/summary.txt) |
| 08 · [One Safe Turn](papers/One-Safe-Turn.pdf) | Conditional bit flips certify a safe turn after reading one dial on an 18-dial lock and three on a 27-dial lock. Checking the larger rule is much easier than the exhaustive search that found it. | [Algorithm and proof checks](experiments/conditional-repairs/) · [Solver results](experiments/conditional-repairs/final/) |

[Methods, sampling and controls](experiments/README.md) · [Paper source and build instructions](papers/source/) · [Step-by-step commands](RUNNING.md)

## Experimental results

### How the samples fit together

The random experiments use **four clauses per dial**. Each clause has three distinct dials. The generator samples signed clauses without replacement. We reuse inputs to compare methods on the same problems. **The rows below overlap and should not be added.**

| Input set | Test | Keys | Proved impossible | Unresolved |
| --- | --- | ---: | ---: | ---: |
| [First 1,000](experiments/safe-dial/results/sample.csv), 4–16 dials | Degree-three algebra with up to three trial dials | 810 | 190 | 0 |
| [1,500 including those 1,000](experiments/hidden-links/results/trials.csv), 4–64 dials | Hidden Links with one extra split | 999 | 251 | 250 |
| [220 of those 250](experiments/branch-repair/cohort.csv) after a preliminary screen found 30 more keys | Note 06 with full repairs | 128 | 18 | 74 |
| [Separate 100](experiments/branch-repair/results/summary.txt), all 64 dials | Note 06 with full repairs | 42 | 12 | 46 |
| [74 earlier stalls](experiments/proof-gaps/results/ledger.csv) | Note 07, resuming prior commitments | 74 | 0 | 0 |
| [46 later stalls](experiments/proof-gaps/results/ledger.csv) | Note 07, resuming prior commitments | 42 | 4 | 0 |

The two Note 07 rows are a **retrospective** evaluation. We developed the pair test after inspecting the failures. Both the combined method and unrestricted direct search resolved these 120 cases. The four impossibilities came from the repair stage. Failure to find a successful pair by itself always returns `UNKNOWN`.

### What changed when the solver kept keys?

**P2** propagates forced values, then temporarily tests each remaining dial both ways. If unit propagation contradicts one value, P2 fixes the other and repeats. A proof attempt can reach a complete key instead of a contradiction. The old proof routine returned only whether it found a contradiction. [The revised routine](experiments/conditional-repairs/keep_keys.py) restores earlier choices, fills unused dials with zero and checks the resulting key against every original clause before returning `SAT`.

| Method | Earlier 120 decided | P2 calls | New 100 decided | P2 calls |
| --- | ---: | ---: | ---: | ---: |
| Note 07 repairs, then pair trials | 120 | 164,354 | 99 | 173,632 |
| Note 08 immediate key verification | 120 | 33,759 | 100 | 66,665 |
| Unrestricted depth-first search | 120 | 1,117 | 100 | 1,209 |

The [earlier sample](experiments/conditional-repairs/final/captured-summary.json) resumes the same 74 + 46 stopping points as Note 07. Repairs alone returned 29 keys and four impossibilities. All **87** remaining cases had a key inside a proof attempt. The change recovered those keys before pair trials. These cases include the [41 studied in depth](#why-focus-on-41-locks).

The [new sample](experiments/conditional-repairs/final/new-summary.json) starts from scratch on [100 unfiltered formulas](experiments/conditional-repairs/final/new-inputs.jsonl), each with 64 dials and 256 clauses, seed `321947`. This is a different sample from the 100 in Note 06. The older pair method left `new-64-44` undecided. Immediate verification found its key. A [separate checker](experiments/conditional-repairs/validate.py) validated all **208 keys** and independently rechecked all **12 impossibilities** across these two sets.

P2 calls vary in cost. These totals count calls. They give no wall-clock speedup estimate. The percentage reduction compares immediate verification with the earlier pair method on the same 120 cases. The direct solver is a useful control, and its unrestricted search tree can still grow exponentially.

### What changed across the methods?

- **Local and algebraic reasoning.** On the first 600 inputs, increasing the local group size from three to four raised decisions from 227 to 460. On the next 400, degree-three algebra with candidate completion decided 274 and degree four decided all 400. Full degree can require 2ⁿ columns. [Breakdown by method](experiments/README.md#sampling-and-independent-checks)
- **Safe groups.** The combined reductions finished 197 of 1,500 formulas. On all 900 inputs with at least ten dials they removed exactly as many clauses as simply setting dials that appeared with only one sign. [Matched controls](experiments/README.md#how-often-did-groups-improve-on-single-dials)
- **Hidden links.** One sweep decided 623 cases, repetition decided 884, and one extra split decided 1,250. The last method recovered 4,682 of 9,826 pairs whose values varied but whose agreement or disagreement was fixed. At 64 dials it decided just one of 100 and found zero of 2,229 such pairs. [Results by size](experiments/hidden-links/results/trials.json)
- **Repairs.** On the 220 selected inputs, stronger probing alone decided 69. Allowing one-dial repairs raised that to 141. Allowing the full inferred block raised it to 146. Unit-propagation calls rose from 3,054,965 to 13,921,852. [All seven configurations](experiments/branch-repair/results/summary.txt)

### Why focus on 41 locks?

An [exact audit](experiments/proof-gaps/exact.py) divided the 74 earlier stalls into two groups. In **41** the program had proposed at least one valid repair but could not prove it. In the other **33** none of its proposals worked on every surviving key. The solver received the clauses and previous commitments without the audit answers. Of the 41, [39 had at least one forced dial](experiments/proof-gaps/results/summary.txt). In the other two, every active dial could still go either way.

We compared four methods from the same 41 stopping points. These comparisons use the same [P2 inference routine](#what-changed-when-the-solver-kept-keys).

| Method | Verified keys out of 41 | Calls to P2 |
| --- | ---: | ---: |
| Stronger repair proofs, two extra levels per test | 22 | 58,059 |
| Try pairs immediately | 30 | 139,232 |
| Prove repairs, then try pairs if needed | **41** | **74,150** |
| Direct depth-first search without a depth limit | **41** | **433** |

The first two methods overlapped on 15 locks. Four yielded a key only when we combined the two steps in that order. Direct search can stop at the first key. Certifying a repair asks a stronger question about **every** working key.

Calls vary in cost. These totals exclude prior work and the exact audit. They measure calls to P2, which can make many individual unit-propagation calls internally. They cannot be compared directly with the Note 06 unit counts or interpreted as elapsed time. The experiments show no speed advantage for the repair approach.

[Compare both keys per lock](experiments/proof-gaps/results/41-Lock-Keys.csv) · [Read the proof-depth comparison](experiments/proof-gaps/README.md#what-happened)

## How the Hidden Links algorithm works

To test whether `A = 1` forces `B = 1`, try the only counterexample, `A = 1, B = 0`. Simplify the clauses and check the remaining one- and two-literal rules using a 2-SAT implication graph. A contradiction even in that subset rules out the pair. A pass leaves the longer clauses unchecked. Combine the resulting implications, merge equivalent or opposite dials, and repeat.

In the [1,152-dial example](papers/Hidden-Links.md#two-dials-that-never-share-a-rule), dials 1 and 1,098 never share a clause. Two chains of five implications rule out `00` and `11`. Verified keys realize both `01` and `10`. One bit can represent the two dials.

On a separate [255-dial lock](experiments/hidden-links/results/projective255.json), all 130,050 initial trials missed. Trying the two values of one dial separately exposed exactly two complementary keys. The [proof checker](experiments/hidden-links/replay.py) verifies uniqueness in each branch.

## How to certify a safe choice

A setting is **forced** if every key needs it. A choice is **safe** if at least one key survives whenever the lock has a key. In a lock whose only keys are `0101` and `1010`, either first bit is safe. Neither is forced.

1. Try a setting. Collect that choice and all the consequences P2 can derive.
2. Imagine writing this block into an existing key. A clause already satisfied by the block is safe. A clause untouched by the block stays true.
3. For each shortened clause, assume the opposite initial choice and make every untouched alternative false. A contradiction rules out a failure of that clause. Require a proof for **each** shortened clause.
4. Commit the first block that passes and simplify. In Note 07, if P2 alone cannot finish a proof, split on a frequently occurring dial. Both branches must contradict, with at most two extra levels per test in the main comparison.
5. If repairs stall, try each pair of remaining dials in all four settings. Accept a trial only if P2 covers every rule. Fill unused bits with zeros and verify the key against the original clauses.

In the [24-dial example](experiments/branch-repair/examples/case24-100.cnf), 17 of the 24 keys have dial 5 on. The program proved it could set dial 5 **off** by changing a block of 20 settings. Every old key can be mapped to one of the seven retained keys. This preserves the existence of a solution while changing the number of distinct keys.

<details>
<summary>Why the repair test is sound, in notation</summary>

Let $G$ be the clauses still to satisfy. Choose a trial literal $t$. Let $W$ contain $t$ and the assignments inferred from it by $P_2$. Write $T_W(a)$ for the assignment obtained by overwriting just those positions of $a$. The desired guarantee is

$$
a \models G \quad\Longrightarrow\quad T_W(a) \models G \land t.
$$

Every key satisfying $t$ already agrees with $W$. For a clause that $W$ shortens without satisfying, write $D$ for its surviving literals. We need to rule out a key on the other branch that makes all of $D$ false. For each such clause we seek a contradiction under

$$
G \land \neg t \land \bigwedge_{u \in D} \neg u.
$$

If every test succeeds, every key on the other branch has a true literal in each $D$. Overwriting the bits in $W$ leaves those literals unchanged. Thus the repaired key satisfies every clause. Failure to derive one of these contradictions leaves the proposal unproved.

The proof is deliberately stronger than the existence of one surviving key. Multiple old keys can become the same new key. This matters for counting solutions.

</details>

[Formal repair rule](experiments/branch-repair/README.md#algorithm-in-standard-notation) · [Bounded proof search and pair trials](experiments/proof-gaps/README.md#exact-definitions)

### Replay lock 65

This 64-dial lock has 256 clauses and 175,524 keys. Assume dial 11 is off. Both settings of dial 18 lead to contradictions, so **dial 11 must be on**. The next two commits are safe choices.

| Step | Valid keys still compatible |
| --- | ---: |
| Set dial 11 on | 175,524 |
| Set dial 42 off | 175,488 |
| Set dial 59 on | 171,769 |

Before those steps, all 8,064 two-dial trials stalled. After them, trial 3,194 set dial 17 off and dial 21 on. P2 finished the lock. Direct search found a different key. Both passed all 256 original clauses.

```sh
python experiments/proof-gaps/solve.py --case selected-64-65
python experiments/proof-gaps/solve.py --case selected-64-65 --direct
```

### Where the shortcut breaks

**Better proofs eventually run out of useful proposals.** Two extra levels proved a first move on all 41. Six levels certified all 665 valid initial proposals when tested individually. The solver still finished the same 22 locks by repairs alone. At 18 of the 19 new stopping points, every proposed single-dial trial with its inferred consequences would break at least one existing key. In the last case, two valid proposals remained.

**A small counterexample.** Require both triples `(a,b,c)` and `(c,d,e)` to contain a zero and a one. For each value of `c`, each outer pair has three choices, giving 2 × 3 × 3 = 18 keys. All 40 two-dial trials stall. The key `01001` works.

```sh
python experiments/proof-gaps/solve.py --cnf experiments/proof-gaps/examples/five.cnf
python experiments/proof-gaps/solve.py --cnf experiments/proof-gaps/examples/five.cnf --direct
```

The first command returns `UNKNOWN`. The second returns `SAT`. This extends to [any number of triples sharing one dial](experiments/proof-gaps/family.py). With `m` outer pairs, one batch of guesses followed by P2 needs at least `m + 1` guesses to cover all clauses. A different strategy settles each outer pair with `01` and keeps that progress. That strategy works on this family, including a 63-dial test.

**Why try conditional repairs?** The audit found **164 valid but incomplete pair trials across 14 of the 19 locks**. Those trials include consequences derived from the pair. On none of the 19 could two bare dial settings alone satisfy every clause they touched. Note 08 examined whether a repair that depends on the other settings can make progress.

### Did partial repairs save work?

In a [supplementary replay](experiments/conditional-repairs/partial.py), 39 of the 87 stalls came after at least one successful repair. We tried two dials at a time and tested whether a partial result could be applied to *every* existing key. The exact audit found 237 valid partial trials. The bounded test certified 234, representing 78 distinct blocks across 27 locks. Several trials can produce the same block.

Only **3 of 39** cases yielded a certified partial move before an ordinary pair trial supplied a complete key. Checking partial moves increased P2 calls from 24,426 to 30,750 under the same trial order. Both approaches found all 39 keys. [Case records](experiments/conditional-repairs/final/partial.jsonl) · [Breakdown by sample](experiments/conditional-repairs/#supplementary-partial-repairs)

## How a conditional repair works

Suppose someone has a working key and will not show it to us. We give them instructions that set a target dial and keep every rule satisfied. If the instructions work for every valid starting key, we can safely fix that target in our own search. We never have to ask which key they hold.

On the **18-dial lock**, leave an already-on dial 1 alone. For any key with dial 1 off, the following two cases cover every possibility. A flip exchanges 0 and 1.

| Value of dial 4 | Dials to flip together | Keys needing this repair |
| --- | --- | ---: |
| 0 | 1, 3, 5, 6, 7, 8 | 24 |
| 1 | 1, 2, 7, 8 | 8 |

![Two verified examples. With dial 4 off, 000000000 becomes 101011110. With dial 4 on, 011110101 becomes 101110011. Both keep the suffix 110110000.](experiments/conditional-repairs/turn.svg)

Both cases turn dial 1 on and keep dial 4 unchanged. The remaining 60 keys already have dial 1 on. Different starting keys can lead to the same destination. The solver commits **only dial 1**.

1. **Propose flips.** [Find parity rules](experiments/conditional-repairs/flips.py) by grouping clauses on the same dials. An even number of flips in each parity rule preserves it. Solve the resulting linear equations over bits, then try individual basis vectors and pairwise sums.
2. **Check the other clauses.** Suppose a clause fails after the flips. Its flipped literals had to be true beforehand and its untouched literals false. Try to derive a contradiction from these conditions, the reading and the original rules. Require a contradiction for every affected clause in every case.
3. **Commit and repeat.** Keep the target if every test passes. An inconclusive check leaves that proposal unproved. The first move took 460 P2 calls without exposing a full key. Six flip decisions with repairs finished in 1,302 calls. Direct search took eight. [Read the traces](experiments/conditional-repairs/final/structured.json).

We developed the procedure after examining the constructed examples. On replay it found the 18-dial rule from the clauses alone. On a separate [18-dial control with 157 keys](experiments/conditional-repairs/final/control.cnf), a single flip pattern worked without reading any other dial.

### Why the 27-dial example needs three readings

Three 3 × 3 grids each require even parity in every row and column. Nine further clauses link the grids. The parity checks leave 16 patterns per grid and 4,096 joint candidates. The linking clauses leave 1,221 keys.

To set **dial 18 on**, use dials **1, 21 and 24** to choose one of [eight flip patterns](experiments/conditional-repairs/verify27.py). For instance, when all three are off and dial 18 is off, flip dials 11, 12, 17 and 18. This changes four corners of a rectangle. All 357 keys needing a change map into the 864 keys already on the desired side. The verifier derived 188 contradictions from the clauses and rejected a deliberately damaged table.

| Number of other dials read | Choices of target, desired bit and set of dials | Choices admitting a valid table |
| ---: | ---: | ---: |
| 0 | 54 | 0 |
| 1 | 1,404 | 0 |
| 2 | 17,550 | 0 |
| 3 | 140,400 | 3 |

**Scope of the minimum.** Each reading selects one fixed XOR mask, a set of bits to reverse. The dials read stay unchanged. Within a reading, reversing the same bits twice restores the original key. This means different keys needing repair must map to different destinations. If there are enough destinations, choose any one source key and try its XOR difference with each destination. Every possible successful pattern appears on that list.

A [counting search](experiments/conditional-repairs/final/all-guards.txt) and an [independent search grouping equivalent readings](experiments/conditional-repairs/final/quotient.txt) covered all 54 × 2²⁶ choices. Both counted 1,201,192 successful choices and a minimum of three dials. These are finite results about this repair rule. The all-zero key already opens the lock. The cost here comes from finding and proving the rule. The 27-dial table came from exhaustive analysis, while [checking it](experiments/conditional-repairs/final/verifier.txt) uses the clauses alone.

### What the repair tests added on the 87 stalls

We deliberately ignored keys found inside probes to measure how far certification could go on its own. Each new move was followed by the earlier repair procedure.

| Conditional rule | Cases with a first move | Moves audited | Keys completed | Still undecided |
| --- | ---: | ---: | ---: | ---: |
| [Choose an overwrite using one other dial](experiments/conditional-repairs/final/results.csv) | 79 | 202 | 55 | 32 |
| [Change one helper only if a clause would break](experiments/conditional-repairs/final/triggered.csv) | 73 | 154 | 18 | 69 |

Both rows start with the same 87 cases. The exact audit checked all 356 moves. Only four first moves in the first row and 13 in the second came before a complete key appeared in that rule’s own scan. The preceding repair routine had already encountered a key on all 87. [Methods and controls](experiments/conditional-repairs/)

## Practical applications

The demonstrated use is **preprocessing**. On a [1,120-dial input](experiments/hidden-links/results/mixed1120.json), Hidden Links recovered a 28-dial puzzle. The group solver finished it. Expanding the key satisfied all 11,276 original clauses. The same reasoning could simplify software options that must agree or explain incompatible scheduling choices. Production workloads remain untested.

## What would settle the question?

A proof of **P = NP** could give a deterministic procedure that always runs in polynomial time and makes one safe choice on every solvable remainder. Fix one dial, simplify, and repeat at most once per dial. If a key existed, one survives every step. If none existed, the final check cannot pass. The procedure must also terminate within its bound on impossible inputs. Conversely, a polynomial-time decision algorithm could find a key by asking whether each next bit can safely be zero.

The missing guarantee is **progress on every input at a bounded cost**. With fixed proof depth and pair size, the method can return `UNKNOWN`. Unrestricted splitting can create an exponential search tree. Even a worst-case bound of 1.5ⁿ would still be exponential and compatible with the [Exponential Time Hypothesis](https://cseweb.ucsd.edu/~russell/FGCA/lecture16.pdf#page=1). Defeating a specific shortcut does not prove P ≠ NP.

<details>
<summary>Why a perfect detector of hidden equalities would already solve 3-SAT</summary>

Given any formula F, make a lock that accepts if two new dials agree **or** F has a solution. The lock is always solvable. The two new dials agree in every key exactly when F has no solution. A polynomial-time test for every such equality would therefore decide arbitrary 3-SAT. [Note 05 gives the three-literal construction](papers/Hidden-Links.md#what-would-a-perfect-detector-imply).

</details>

<details>
<summary>Why testing a particular proposed turn can be as hard as solving 3-SAT</summary>

Add a switch `s` to any 3-SAT formula H. Replace each clause `a OR b OR c` with `(NOT s OR a OR y) AND (NOT y OR b OR c)` using a fresh helper `y` for that clause. Turning the switch off and setting all helpers to zero always works. Turning it on preserves a key exactly when H is satisfiable. A perfect test of whether this particular setting is safe would therefore decide arbitrary 3-SAT. A method free to choose another dial could avoid this particular choice, but would still need to guarantee progress on every remaining formula.

</details>

## Why 3-SAT is NP-complete

**3-SAT is in NP.** A key is a short certificate for a yes answer. Given one bit per dial, checking `m` clauses takes at most `3m` literal checks.

**3-SAT is NP-hard.** The Cook–Levin construction encodes a polynomial-time certificate check as a Boolean formula. An accepting computation exists exactly when the formula is satisfiable. We can express the rules as clauses and split longer clauses using helper variables, preserving whether a solution exists with polynomial overhead.

<details>
<summary>See how a four-literal clause becomes two three-literal clauses</summary>

Replace `a OR b OR c OR d` with two rules using a fresh dial `h`.

- `a OR b OR h`
- `NOT h OR c OR d`

If `a` or `b` is on, set `h = 0`. If both are off but `c` or `d` is on, set `h = 1`. Only `0000` forces conflicting values of `h`. Split longer clauses repeatedly. A two-literal clause `a OR b` becomes `(a OR b OR h) AND (a OR b OR NOT h)`. The same padding step handles one literal. Fresh helpers keep each replacement independent, and the number of new clauses grows linearly in the original clause list.

</details>

Together these properties make 3-SAT **NP-complete**. A polynomial-time decision algorithm for all 3-SAT instances would solve every decision problem in NP in polynomial time. [Trevisan’s notes, section 2.4](https://theory.stanford.edu/~trevisan/notes/complexitynotes01.pdf#page=14) give the reduction.

## Reproduce the work

Choose the level of detail you need. All commands start at the repository root with Python assertions enabled.

| Goal | Command |
| --- | --- |
| Run all eight examples | `python demo.py` |
| Run one study, for example Note 05 | `python demo.py 5` |
| Check the saved results | `python verify.py` |
| Discover the 18-dial move and check the 27-dial table | `python demo.py 8` |
| Check the 27-dial certificate alone | `python experiments/conditional-repairs/verify27.py` |
| Reproduce Note 08 with both all-size audits on Linux or WSL | `python experiments/conditional-repairs/reproduce.py --native` |
| Regenerate Note 07 only | `python experiments/proof-gaps/reproduce.py --workers 4` |
| Run all eight studies with Python, excluding the two C++ audits | `python verify.py --full` |
| Regenerate all eight including both C++ audits on Linux or WSL | `python verify.py --full --native` |

The full check reconstructs the samples, reruns the solvers, independently audits the results and compares the regenerated files in temporary directories. It can take a while, especially in pure Python. Python alone regenerates **70** files, including the zero-, one- and two-dial checks and the three-dial certificate. The native run needs a C++17 compiler named `c++` and includes both exhaustive audits. It ends with `All 72 regenerated result files match.` No compiler is required for the demos or quick checks.

For individual commands, expected output, your own DIMACS input or the local website, use the [run guide](RUNNING.md). See [methods and controls](experiments/README.md) for seeds, input hashes and exact checks.

## Research references

The [eight studies](#research-papers) report the lab’s experiments. The works below explain the mathematical methods, their origins and their limits.

### Safe choices and repairs

The first five entries follow the bibliography in [Note 06](papers/Branch-Repair.pdf#page=6). A useful starting point is the distinction between **what must hold** in every solution and **what can safely be imposed** while preserving a solution.

1. Gwynne and Kullmann, [Generalising unit-refutation completeness and SLUR via nested input resolution](https://arxiv.org/abs/1204.6529) (2013 preprint revision). Definition 4.3 gives the hierarchy behind unit propagation and failed-literal elimination, the two levels tested here.
2. Buss and Thapen, [DRAT and Propagation Redundancy Proofs Without New Variables](https://lmcs.episciences.org/7400) (2021). Definitions 1.12 and 1.13 formalize how a witness can justify adding a constraint without changing whether a solution exists.
3. Heule, Kiesl and Biere, [Encoding Redundancy for Satisfaction-Driven Clause Learning](https://fmv.jku.at/papers/HeuleKieslBiere-TACAS19.pdf) (2019). Explains how to search for evidence that a branch can be discarded and how to check a residual clause by assuming its negation.
4. Anders, Codel and Heule, [Simplify, Order, Break, Repeat](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.SAT.2026.4) (2026). Section 2.1 interprets a substitution as a repair for assignments violating a new constraint. Our level-2 test allows stronger contradiction checks than ordinary unit propagation.
5. Bonacina, Bonet, Kolokolova and Lauria, [Conditional Autarkies: Hard Formulas Made Easy](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.SAT.2026.8) (2026). Section 2.1 distinguishes ordinary and conditional autarkies. The direct-satisfaction comparison in Note 06 uses ordinary autarkies.
6. Bordeaux, Cadoli and Mancini, [A Unifying Framework for Structural Properties of CSPs: Definitions, Complexity, Tractability](https://www.microsoft.com/en-us/research/publication/a-unifying-framework-for-structural-properties-of-csps-definitions-complexity-tractability/) (2008). The definition of *fixability* explains the single-dial case where all other bits can stay unchanged.
7. Kullmann and Marques-Silva, [Computing maximal autarkies with few and simple oracle queries](https://arxiv.org/abs/1505.02371) (2015). Background for the partial assignments that satisfy every clause they touch in Notes 04 and 07.
8. Heule, Kiesl and Biere, [Short Proofs Without New Variables](https://www.cs.cmu.edu/~mheule/publications/spr.pdf). How a witness can justify an extra constraint while preserving satisfiability. Note 08 tests a particular family of conditional changes.

### Probing, groups and hidden links

- Aspvall, Plass and Tarjan, [A Linear-Time Algorithm for Testing the Truth of Certain Quantified Boolean Formulas](https://mathweb.ucsd.edu/~sbuss/CourseWeb/Math268_2007WS/2SAT.pdf) (1979). The implication graph behind the short-clause test in Notes 01, 04 and 05.
- Williams, Gomes and Selman, [On the connections between backdoors, restarts, and heavy-tailedness in combinatorial search](https://www.cs.cornell.edu/gomes/papers/sat03.pdf) (2003). Why assigning a few variables can expose a much easier remainder.
- Dechter, [Bucket elimination: A unifying framework for reasoning](https://ics.uci.edu/~dechter/publications/r76A.pdf) (1999). Background for the exact table elimination in Note 03 and its dependence on width.
- Heule and van Maaren, [Effective Incorporation of Double Look-Ahead Procedures](https://www.cs.cmu.edu/~mheule/publications/doublelook.pdf) (2007) and [Look-Ahead Based SAT Solvers](https://www.cs.cmu.edu/~mheule/publications/p01c05_lah.pdf#page=22) (2009). Additional trial assignments and the use of autarkies in SAT search.
- Biere, Järvisalo and Kiesl, [Preprocessing in SAT Solving](https://fmv.jku.at/papers/BiereJarvisaloKiesl-SAT-Handbook-2021-Preprocessing-Chapter-Manuscript.pdf) (2021). Probing and substitution of equivalent literals, as used in Note 05.
- Soos and Bryant, [Proof Generation for CDCL Solvers Using Gauss-Jordan Elimination](https://arxiv.org/abs/2304.04292) (2023). Reasoning about XOR constraints in SAT solvers.
- Easley and Kleinberg, [Positive and Negative Relationships](https://courses.cit.cornell.edu/info204_2007sp/balance.pdf). Structural balance in signed graphs, useful for understanding the agreement and disagreement patterns in Note 04.

### Algebra and proof complexity

- Henshall, Schachte, Søndergaard and Whiting, [An Algorithm for Affine Approximation of Binary Decision Diagrams](https://cjtcs.cs.uchicago.edu/articles/CATS2009/8/contents.html) (2010). Extracting linear consequences of a Boolean function.
- Hall, [On Representatives of Subsets](https://londmathsoc.onlinelibrary.wiley.com/doi/10.1112/jlms/s1-10.37.26) (1935). The matching criterion behind the construction in Note 01.
- Ben-Sasson and Wigderson, [Short Proofs Are Narrow—Resolution Made Simple](https://people.inf.ethz.ch/emo/SatSem05/Papers/BensassonWidgerson01.pdf) (2001). How the width of clauses constrains resolution proofs.
- Clegg, Edmonds and Impagliazzo, [Using the Groebner Basis Algorithm to Find Proofs of Unsatisfiability](https://www.cse.yorku.ca/~jeff/research/proof_systems/grobner.pdf) (1996). Polynomial reasoning about unsatisfiable formulas, the background for Note 02.
- Alekhnovich and Razborov, [Lower Bounds for Polynomial Calculus: Nonbinomial Case](https://www.mathnet.ru/eng/tm403) (2003), and Razborov, [Propositional proof complexity](https://ems.press/books/standalone/262/5184) (2023). Why bounds on specific proof systems leave the general P versus NP question open.

### Complexity, search and decision

- Cook, [The P versus NP Problem](https://www.claymath.org/wp-content/uploads/2022/06/pvsnp.pdf), and the [Clay Mathematics Institute overview](https://www.claymath.org/millennium/p-vs-np/). The formal problem statement and the role of NP-completeness.
- Trevisan, [Computational Complexity, §2.4](https://theory.stanford.edu/~trevisan/notes/complexitynotes01.pdf#page=14), and Aspnes, [Notes on Computational Complexity Theory, §5.3.1](https://cs.yale.edu/homes/aspnes/classes/468/notes.pdf#page=52). How to reduce SAT to 3-SAT and recover a key from a decision procedure.
- Impagliazzo and Paturi, [On the Complexity of k-SAT](https://cseweb.ucsd.edu/~paturi/myPapers/pubs/ImpagliazzoPaturi_2001_jcss.pdf) (2001), and [ETH for problems beyond 3-SAT](https://cseweb.ucsd.edu/~russell/FGCA/lecture16.pdf). The Exponential Time Hypothesis and what a faster exponential algorithm would establish.

## Historical letters

- **Alan Turing to Max Newman, circa 1940.** Turing wrote, [“I am rather puzzled why you draw this distinction between proof finders and proof checkers.”](https://www.cs.virginia.edu/~evans/ctbook/Computability.pdf#page=12) A machine can try candidate proofs in order of length and check each one. If a proof exists, the search eventually finds it. The same idea gives the Lock Lab a brute-force solver that may still check all 2ⁿ keys. Whether 3-SAT can always be solved in polynomial time remains open. See the [King’s College archive](https://turingarchive.kings.cam.ac.uk/correspondence-amtd/amt-d-2) and [*Letters on Logic to Max Newman* in Oxford’s edition](https://academic.oup.com/book/42030/chapter-abstract/355743787) (pp. 212 and 215).
- **John Nash to the NSA, 1955.** Nash conjectured that for sufficiently complex encryption systems the average work of recovering a key could grow exponentially with its length. Read the [declassified NSA scans](https://www.nsa.gov/serve-from-netstorage/Portals/70/documents/news-features/press-room/press-releases/2012/nash-exhibit/nash_letters1.pdf) or Mike Rosulek’s transcription of the [January letters](https://web.engr.oregonstate.edu/~rosulekm/pubs/nash.pdf#page=2), [conjecture](https://web.engr.oregonstate.edu/~rosulekm/pubs/nash.pdf#page=4), [February letter](https://web.engr.oregonstate.edu/~rosulekm/pubs/nash.pdf#page=5) and [NSA replies](https://web.engr.oregonstate.edu/~rosulekm/pubs/nash.pdf#page=8).
- **Kurt Gödel to John von Neumann, March 20, 1956.** Gödel asked how quickly an optimal machine could decide whether a formula has a proof of a given length. Read the [English translation at Carnegie Mellon](https://www.cs.cmu.edu/~sutner/CDM/resources/GoedelvonNeumann.pdf) or the [German text and translation at Charles University](https://www.karlin.mff.cuni.cz/~krajicek/goedel-letter.pdf).

These letters anticipate related questions about computational effort. For the modern formulation and the role of NP-completeness, see [Stephen Cook’s problem description](https://www.claymath.org/wp-content/uploads/2022/06/pvsnp.pdf) and the [Clay Mathematics Institute overview](https://www.claymath.org/millennium/p-vs-np/).
