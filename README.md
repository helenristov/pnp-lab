# Boolean Lock Lab · P vs NP

[Try the 12-dial lock](https://boolean-lock-lab.helen-ristov.chatgpt.site/) · [Six studies](#research-papers) · [Safe choices](#how-to-certify-a-safe-choice) · [Hidden Links](#how-the-hidden-links-algorithm-works) · [Results](#experimental-results) · [Reproduce](#reproduce-the-work) · [Research references](#research-references) · [Historical letters](#historical-letters)

## Research synopsis

**Can we find a working combination by reading the rules of a lock, without trying every combination?** We began with a proposal to make every solvable lock open on all ones by reversing selected dial labels. That led to a smaller question. Can we always make **one safe choice** that preserves at least one working key?

Consider six on/off dials arranged in a ring. If a dial is on, the next one must be on, including the link from the last dial back to the first. Of the 64 possible combinations, only `000000` and `111111` work. Neither value is forced on the first dial. Yet **one choice determines the other five**. Our Hidden Links algorithm discovers all 15 pairwise equalities from the clauses in one sweep.

The sixth study asks what we can do when **both settings occur in working keys**. In one 24-dial lock, we proved we could set dial 5 to zero even though 17 of its 24 keys had that dial on. The rules told us how to turn any of those 17 keys into one of the seven we kept.

Using stronger logical tests and these safe choices, we decided **146 of 220 previously unresolved formulas** and **54 of 100 new 64-dial formulas**. Most of the improvement came from allowing one-dial repairs. A three-dial counterexample shows why this method can still stall. **P versus NP remains open.**

[Read the latest paper](papers/Branch-Repair.pdf) · [See the algorithm in standard notation](experiments/branch-repair/README.md#algorithm-in-standard-notation) · [Try the examples](#run-the-safe-choice-experiments)

[Read the standalone synopsis](SYNOPSIS.md) · [Why 3-SAT is NP-complete](#why-3-sat-is-np-complete) · [What a proof would require](#what-would-settle-the-question)

## How the lock works

The lock models **3-SAT**. Each dial is a Boolean variable, either 0 or 1. A key sets every dial. Each visible rule, called a *clause*, gives three alternatives. At least one must hold in each clause. Dials interact because the same dial can appear in many clauses. The lock can have zero, one or many keys.

For example, `x₁ OR x₂ OR x₃` rules out every key beginning with `000`. On a 12-dial lock, the other nine dials have 2⁹ = 512 possible settings. One clause eliminates all 512 combinations with that prefix at once.

| What the live demo tells you | Combinations still possible |
| --- | ---: |
| Twelve binary dials start unset | 4,096 |
| The first clause rules out the prefix `000` | 3,584 |
| The first seven clauses together rule out seven different prefixes | 512 |
| Only `111` survives. The nine remaining clauses each force one more dial | 1 |

Checking a proposed key takes one pass through the rules. Finding a key requires making choices that work together. For this particular lock the rules reveal the choices directly. Brute force, counting up from all zeros, reaches the only key on try 4,096. The [interactive trace](https://boolean-lock-lab.helen-ristov.chatgpt.site/#smart) shows a branching solver using unit propagation and backtracking (DPLL) on that same lock.

**Why do the papers show a different key?** The website opens at `111111111111`. The paper’s [lab.cnf](experiments/algebraic/results/lab.cnf) reverses the labels on the dials marked by `101001010010`, including every occurrence in the rules. Now the key reads `010110101101`. XOR undoes the change. Finding a mask that makes all ones work is equivalent to finding a key. [A test](tests/lab.test.mjs) checks all 4,096 settings in both versions.

## Research papers

These six exploratory studies were prepared with ChatGPT for Boolean Lock Lab on December 13, 2026. Each study tests a different way to use the same visible rules.

| Study | What we tried and learned | Code and data |
| --- | --- | --- |
| 01. [All-Ones Orientation](papers/All-Ones-Orientation.pdf) | Reversing selected labels can make any working key display all ones. Undoing those reversals recovers the key, so finding the right reversals carries the original search problem with it. Local groups of three solved all 4,096 relabelings of the demo but stalled on a second lock with the same key. | [Local solver](experiments/algebraic/orientation.py) |
| 02. [Algebraic Lock](papers/Algebraic-Lock.pdf) | We translated clauses into equations over bits. Allowing products of up to four variables instead of three solved the second 12-dial lock. Two 31-dial cases remained undecided. | [Algebra experiments](experiments/algebraic/) |
| 03. [One Safe Dial](papers/One-Safe-Dial.pdf) | Trying all eight settings of three selected dials before applying algebra decided both 31-dial cases. One had a unique key and the other had none. The bounded search settled 1,000 sampled formulas but stalled on a 28-dial lock with 26,411 keys. | [Probes and exact fallback](experiments/safe-dial/) |
| 04. [Safe Groups](papers/Safe-Groups.pdf) | Five dials could satisfy every rule they touched in the 28-dial lock. Six moves completed it. That same five-dial limit stalled on the six-dial ring. A separate method removed 378 helper dials from a 406-dial version of the puzzle. | [Group search](experiments/safe-groups/) and [walkthrough](experiments/safe-groups/Five-Dials.html) |
| 05. [Hidden Links](papers/Hidden-Links.md) ([PDF](papers/Hidden-Links.pdf)) | We looked for dials that must agree or disagree across all valid keys, even when neither dial has a forced value. The program solved the ring and recovered relationships hidden among thousands of clauses. | [Detector](experiments/hidden-links/) and [worked proof](papers/Hidden-Links.md#one-arrow-in-the-real-input) |
| 06. [Finding Safe Choices in 3-SAT](papers/Branch-Repair.pdf) | A trial setting can force a whole group of dials. We check if changing that group preserves a working key whenever one exists. The method found 128 keys and proved 18 formulas impossible on the 220 previous misses. | [Algorithm and tests](experiments/branch-repair/) and [paired results](experiments/branch-repair/results/summary.txt) |

The [methods and results](experiments/README.md) include the sampling procedure, seeds, controls and limitations. [Paper source](papers/source/) is available for all six PDFs. The [research references](#research-references) connect these experiments to the published literature.

## How to certify a safe choice

A **forced** setting appears in every working key. A **safe** setting leaves at least one key whenever the original lock has one. A *repair* is a proposed list of bits to overwrite in an existing key. We can prove that a repair works without being given any keys.

1. **Try a setting.** Suppose we try `x₅ = 0`. When a rule has only one remaining way to pass, take it. This is *unit propagation*. We also test each unset dial in turn. If one value leads to a contradiction by unit propagation, take its opposite and repeat. This is *failed-literal elimination*.
2. **Collect the consequences.** Keep the trial and every setting derived from it as a proposed block. A contradiction rules the trial out. A block that satisfies all clauses gives a key directly.
3. **Check the opposite branch.** If all trials remain inconclusive, consider each block in turn. An unchanged rule stays true. A rule made true by the block is also safe. For each remaining rule, assume the opposite trial and make all the untouched alternatives false. A contradiction proves that no old key could lose that rule. Require a contradiction for **each** such rule.
4. **Commit and simplify.** Apply the first block that passes. Repeat with the remaining rules. If no block passes, return `UNKNOWN`.

In mathematical terms, let $G$ be the remaining clauses, $\ell$ the proposed setting and $T_W$ the operation that writes block $W$ and leaves the other bits alone. The check establishes

$$
\forall a,\qquad a \models G \quad\Longrightarrow\quad T_W(a) \models G \land \ell .
$$

Any key already taking the trial branch agrees with the derived settings. Every key on the other branch can be repaired. Several old keys can become the same new key, so this technique is useful for finding a key, but it can change the number of solutions.

### A 24-dial example

The [96-clause input](experiments/branch-repair/examples/case24-100.cnf) makes the difference between forced and safe visible.

| Step | What the rules establish |
| --- | --- |
| Force dial 20 off | Turning it on leads to a contradiction. There are 87 rules left. |
| Choose dial 5 off | This trial determines 20 settings including dial 5. They directly satisfy all 86 rules they touch. Only `x₆ OR NOT x₇ OR x₁₁` remains. |
| Finish | Set dial 6 on and the two unset dials off. The key `101001010000000110000100` passes all 96 original rules. |

An independent count found seven keys with dial 5 off and seventeen with it on. The solver never saw those counts. [Page 1 of the paper](papers/Branch-Repair.pdf#page=1) shows one key changing in 17 positions. [Page 4](papers/Branch-Repair.pdf#page=4) works through a different example where a shortened rule needs the check in step 3.

## How the Hidden Links algorithm works

Suppose we suspect that switching A on forces B on. Only a key with **A on and B off** could disprove that claim.

1. **Test a setting.** The [detector](experiments/hidden-links/links.py) tries single settings and pairs. Under each trial, it simplifies the clauses and keeps the ones with only one or two alternatives left. It sets aside untouched triples for this test.
2. **Check for contradictions.** Turn the short clauses into a 2-SAT implication graph. For example, `NOT A OR B` gives the arrow `A → B`. If the arrows force a dial from on to off and also from off to on, neither value works. A contradiction in this subset rules out the trial in the full lock. Passing the test leaves the other rules unchecked.
3. **Learn from failure.** If `A=1, B=0` fails, record `A → B`. A failed single setting forces its opposite. Follow the resulting arrows across the whole formula.
4. **Merge linked dials.** When two settings force one another, use one bit for both dials. Reverse a label when they must disagree. Simplify the clauses and repeat until no new facts appear.
5. **Try one more dial if needed.** After a stall, the [one-split version](experiments/hidden-links/condition.py) tries both values of a frequently occurring dial. Keep a link only if every case that could still work proves it. A case left unresolved still counts.

The program returns **SAT** with a complete key checked against every original clause, **UNSAT** when it proves no key exists, or **UNKNOWN** when the procedure stalls.

### What a hidden link buys us

In the [11,520-clause example](experiments/hidden-links/instances/shuffled1152.cnf), dials 1 and 1,098 never appear together in a clause. A chain of five implications proves that turning dial 1 on forces dial 1,098 off. Five more prove the converse.

| Dial 1 | Dial 1,098 | Evidence |
| ---: | ---: | --- |
| 0 | 0 | The return chain rules this out. |
| 0 | 1 | A complete key passes every clause. |
| 1 | 0 | A complete key passes every clause. |
| 1 | 1 | The first chain rules this out. |

One bit now represents both dials. No setting of the other 1,150 dials could rescue either rejected pair. [Read the two proof paths](papers/Hidden-Links.md#two-dials-that-never-share-a-rule) or [download the interactive proof](https://raw.githubusercontent.com/helenristov/pnp-lab/main/experiments/hidden-links/Follow-the-Link.html) and open the saved HTML file in a browser. Each arrow traces back to numbered clauses.

## Experimental results

### Safe choices on two samples

Hidden Links left 250 of the original 1,500 formulas unresolved. An [earlier five-setting repair procedure](experiments/branch-repair/screen.py) found 23 more keys on its own and seven more with Hidden Links. We took the remaining **220 original inputs** and started each new comparison from scratch. A second sample contained **100 fresh 64-dial inputs**, with no filtering.

| Method | Decided out of 220 prior misses | Decided out of 100 fresh inputs |
| --- | ---: | ---: |
| Unit propagation inside probes, with or without repairs | 0 | 0 |
| Stronger probing alone | 69 | 2 |
| Stronger probing plus blocks that directly satisfy every touched rule | 80 | 5 |
| Stronger probing with repairs of at most one dial | 141 | 52 |
| Stronger probing with repairs of at most five dials | 141 | 53 |
| Stronger probing with the full inferred block eligible | **146** | **54** |

On the 220 inputs, **one-dial repairs added 72 decisions** over stronger probing alone. Removing the size limit added five more. Among the 69 additional keys found by the full method, 50 runs used a safe move while both settings of the chosen dial were still possible. The full method made 13,921,852 calls to unit propagation versus 3,054,965 for stronger probing alone, about 4.56 times as many. We did not benchmark elapsed time against complete solvers.

| Full method | Verified key | Proved impossible | Unresolved |
| --- | ---: | ---: | ---: |
| 220 prior misses | 128 | 18 | 74 |
| 100 fresh inputs | 42 | 12 | 46 |

The [independent audit](experiments/branch-repair/audit.py) checks the keys, impossibility claims and accepted repairs by exact search. It found that all 74 unresolved older cases had a solution. The 46 fresh misses included 42 solvable cases and four impossible ones. Both samples use four clauses per variable. The older sample was selected for earlier failures, so these rates should be interpreted separately.

[Seven configurations](experiments/branch-repair/results/summary.txt) · [Individual outcomes](experiments/branch-repair/results/audit.csv) · [Search traces](experiments/branch-repair/results/runs.jsonl) · [Input selection](experiments/branch-repair/cohort.csv)

### Hidden Links on the original sample

We built the first three locks with known structure to test whether the program could recover it from the clauses alone. We also tested random formulas with no planted groups. A separate exact search checked the random results.

| Test | Result |
| --- | --- |
| [1,152 dials and 11,520 clauses](experiments/hidden-links/results/shuffled1152.json) | Recovered all 24 groups of 48 dials. Only 24 independent choices remained. |
| [1,120 dials and 11,276 clauses](experiments/hidden-links/results/mixed1120.json) | Recovered the earlier 28-dial puzzle. The safe-group solver finished it. The expanded key passed all 11,276 original clauses. |
| [255 dials and 10,795 clauses](experiments/hidden-links/results/projective255.json) | All 130,050 initial tests learned nothing. Splitting on one dial exposed exactly two complementary keys. The verifier proved each was the only key in its case. |
| [1,500 random formulas](experiments/hidden-links/results/trials.csv) | One sweep decided 623. Repeating until no new facts appeared decided 884. Allowing one extra split decided **1,250**. The program found 999 keys, proved 251 formulas impossible and left 250 unresolved. |
| [The 100 random 64-dial formulas in that sample](experiments/hidden-links/results/trials.json) | The one-split version found one key and left 99 formulas unresolved. It missed all 2,229 pairs whose dials varied but always agreed or always disagreed. |

The sample spans 15 sizes with 100 formulas per size. Each formula has `n` dials and `4n` clauses. Small instances account for most successes. These results measure the cases this method can settle. They do not establish a speed advantage over existing SAT solvers.

## Practical applications

The most direct use is **preprocessing**. In the 1,120-dial experiment, Hidden Links simplified a problem it could not finish, then a different algorithm solved the remainder. The program restored the eliminated dials and verified the full key.

Other possible uses still need testing on real workloads.

- **Software configuration** could combine settings that always agree and explain why enabling one feature rules out another.
- **AI planning** could skip actions that the remaining constraints rule out.
- **Scheduling and logistics** could identify shifts or routes already determined by other assignments.
- **Hardware verification** could expose Boolean signals that always match or always have opposite values under the specified constraints.

## What would settle the question?

A **forced** setting occurs in every solution. A **safe** setting preserves at least one solution. If the only keys are `0101` and `1010`, either first bit is safe, yet neither is forced.

**The missing guarantee is one safe move on every solvable remainder, at a polynomial cost.** Suppose a deterministic procedure always runs in polynomial time and chooses a safe setting whenever a key exists. Simplify after each choice, repeat at most once per dial and check the final string. On a solvable input, at least one key survives every step. On an impossible input, no string can pass the final check. This would decide [3-SAT](#why-3-sat-is-np-complete) in polynomial time and prove P = NP. Conversely, a polynomial-time SAT solver could test whether choosing 0 preserves a solution, then choose 1 if necessary.

The **Hidden Links** procedure can return `UNKNOWN`. Each sweep makes at most `2n²` short tests. With a fixed split depth, the detector runs in polynomial time, but it can miss every useful relationship. In particular, [the initial tests learn nothing](papers/Hidden-Links.md#when-every-pair-test-misses) when every clause has three distinct dials and no pair occurs together twice. Unrestricted splitting can produce an exponential search tree.

**Why is finding every hidden equality hard?** Take any formula F and make a new lock that opens if two fresh dials agree **or** F has a solution. The new lock always has at least one key. The two dials must agree in every key exactly when F has no solution. A perfect polynomial-time equality detector would therefore already decide arbitrary 3-SAT. [Note 05 gives the three-literal construction](papers/Hidden-Links.md#what-would-a-perfect-detector-imply).

**Where the new procedure stops.** The [three-dial lock](experiments/branch-repair/examples/three.cnf) has just two rules, `a OR b OR c` and `NOT a OR NOT b OR NOT c`. All strings except `000` and `111` work. No trial determines a second bit. Setting `a = 0` breaks the key `100` and setting `a = 1` breaks `011`. The same holds for each dial. The method returns `UNKNOWN` even though choosing `a = 0` and `b = 1` together would satisfy both rules.

The question now is how to discover useful joint choices when neither one follows from the other. The fixed-level procedure is polynomial in the input size but cannot guarantee a decision. Faster search on selected inputs cannot settle P versus NP. Even a bound of 1.5ⁿ is exponential and would be consistent with the [Exponential Time Hypothesis](https://cseweb.ucsd.edu/~russell/FGCA/lecture16.pdf#page=1).

## Why 3-SAT is NP-complete

**Does any key open this lock?** That is the 3-SAT decision problem when every rule has three alternatives. Each alternative is a *literal*, such as `a` (dial on) or `NOT a` (dial off).

**1. 3-SAT is in NP.** The key itself is a short, checkable certificate for a “yes” answer. Given one bit per dial, we can check all `m` clauses with at most `3m` literal checks. That takes polynomial time in the input size.

**2. 3-SAT is NP-hard.** We can translate any instance of any decision problem in NP into a 3-SAT lock in polynomial time, preserving the yes-or-no answer. This is called a *reduction*. The Cook–Levin theorem first gives us a SAT lock with clauses of varying lengths. Its dials encode a proposed certificate and the steps of checking it. Its rules all pass exactly when those steps describe a valid check that accepts the certificate.

<details>
<summary>Why do three literals suffice? A worked reduction</summary>

Suppose one rule has four alternatives, `a OR b OR c OR d`. Add a new dial `h` used only here and require both rules below to pass.

- `a OR b OR h`
- `NOT h OR c OR d`

| Original dials `abcd` | Which settings of `h` work? | Why |
| --- | --- | --- |
| `0000` | Neither | The first rule demands 1 and the second demands 0. |
| `0001` | 1 | Dial `d` satisfies the second rule. |
| `1000` | 0 | Dial `a` satisfies the first rule. |
| `1001` | Either | Each rule already has a true literal. |

If `a` or `b` is on, choose `h = 0`. Otherwise, if `c` or `d` is on, choose `h = 1`. Only `0000` leaves no choice of `h` that works.

Repeat the split for longer clauses. For a shorter clause, require two copies with opposite settings of a fresh dial as the extra alternatives. For example, `a OR b` becomes `(a OR b OR h) AND (a OR b OR NOT h)`. Repeat as needed. The total size grows only linearly in the length of the original clause list.

</details>

Those two properties make 3-SAT **NP-complete**. If a deterministic algorithm could decide every 3-SAT lock in polynomial time, we could translate and solve every problem in NP in polynomial time. That would prove **P = NP**. The guarantee must cover locks of every size, including those with no key.

[Read the reduction in Luca Trevisan’s complexity notes, §2.4](https://theory.stanford.edu/~trevisan/notes/complexitynotes01.pdf#page=14).

## Reproduce the work

[Full rerun](#regenerate-all-six-studies) · [Safe choices](#run-the-safe-choice-experiments) · [Notes 01–03](#try-the-shortcut) · [Safe Groups](#where-the-shortcut-breaks) · [Hidden Links and sample counts](#run-hidden-links) · [Local website](#run-the-interactive-lab-locally)

Use Python 3.12 with assertions enabled. The research scripts use the standard library. If you already have the repository open, skip the first two commands. Run the remaining examples from the repository root.

```sh
git clone https://github.com/helenristov/pnp-lab.git
cd pnp-lab
python verify.py
```

The quick check verifies saved keys and input hashes for the original 1,000 sampled formulas, cross-checks the 1,500 inputs shared by Notes 04 and 05, tests the six-dial ring and replays the three large proofs. The 1,500 inputs include the original 1,000. For Note 06, the quick check also verifies all stored keys and 2,240 outcomes across 320 inputs and seven methods. The full check repeats the exact search.

### Regenerate all six studies

The optional C++17 accelerator speeds up the Hidden Links trial loop. On Linux, macOS or WSL, compile it before the full run. Omit the compiler command for a slower Python-only run.

```sh
c++ -std=c++17 -O3 experiments/hidden-links/sweep.cpp -o experiments/hidden-links/sweep
python verify.py --full
```

The [verification script](verify.py) regenerates the experiments in a temporary directory and compares them with the committed data, including independent counts and the 28-dial scan. Allow several minutes. A successful run ends with `All 35 regenerated result files match.`

To rerun only the [Hidden Links experiments](experiments/hidden-links/) and compare all ten result files, use the following command.

```sh
python experiments/hidden-links/check.py --full
```

### Run the safe choice experiments

**Note 06.** Run these commands from the repository root. The first two try the same eight-dial lock without and with the repair step.

```sh
python experiments/branch-repair/solver.py experiments/branch-repair/examples/ring6.cnf --mode control
python experiments/branch-repair/solver.py experiments/branch-repair/examples/ring6.cnf
python experiments/branch-repair/solver.py experiments/branch-repair/examples/case24-100.cnf
python experiments/branch-repair/solver.py experiments/branch-repair/examples/three.cnf
```

The control stalls. The next two runs return `00000001` and `101001010000000110000100`. The last run returns `UNKNOWN` on the three-dial counterexample. To reproduce the sample selection, seven comparisons and exact audit, run

```sh
python experiments/branch-repair/tests.py
python experiments/branch-repair/screen.py
python experiments/branch-repair/experiment.py --workers 4
python experiments/branch-repair/audit.py
python experiments/branch-repair/summary.py
```

These commands regenerate the local traces and audit table. Use `python verify.py --full` for an isolated rerun. The exact audit may take exponential time. The [solver](experiments/branch-repair/solver.py) uses only the clauses and its selected settings.

### Try the shortcut

**Notes 01 and 02.** Compare the two 12-dial inputs and raise the algebraic degree limit on the harder one.

```sh
python experiments/algebraic/orientation.py --dimacs experiments/algebraic/results/lab.cnf -k 3
python experiments/algebraic/orientation.py --dimacs experiments/algebraic/results/twin.cnf -k 3
python experiments/algebraic/algebraic_lock.py experiments/algebraic/results/twin.cnf -d 3
python experiments/algebraic/algebraic_lock.py experiments/algebraic/results/twin.cnf -d 4
```

The local solver recovers `010110101101` on the demo and returns `UNKNOWN` on the twin. Degree three also stalls on the twin. Degree four recovers the same key and the mask `101001010010`.

**Note 03.** Try a three-dial test on two locks that differ by one sign.

```sh
python experiments/safe-dial/probe.py experiments/safe-dial/instances/S.cnf --panel 1 2 5 --strict
python experiments/safe-dial/probe.py experiments/safe-dial/instances/U.cnf --panel 1 2 5 --strict
```

[Lock S](experiments/safe-dial/instances/S.cnf) and [lock U](experiments/safe-dial/instances/U.cnf) differ in clause 3. Each command tests all eight settings of **dials 1, 2 and 5**. Each row represents 268,435,456 possible completions.

- **S** has one surviving row, `010`. It means dial 1 is 0, dial 2 is 1 and dial 5 is 0. Algebra forces the remaining 28 bits, giving `0110000011001111000010111001101`.
- **U** has a contradiction in every row, so no key exists.

Finding those three positions also took work. The strict search tried the empty set, all 31 single dials, all 465 pairs and three triples before it found this group. The [saved trace](experiments/safe-dial/results/examples.json) distinguishes that search from the automatic solver.

### Where the shortcut breaks

**Note 04.** Compare limits of four and five dials on the 28-dial puzzle.

```sh
python experiments/safe-groups/safe_groups.py experiments/safe-groups/instances/blocks28.cnf --cap 4
python experiments/safe-groups/safe_groups.py experiments/safe-groups/instances/blocks28.cnf --cap 5
```

The first run leaves all 76 clauses unresolved. The second finds `01000` on dials 5–9 and finishes in six moves. [Download the interactive walkthrough](https://raw.githubusercontent.com/helenristov/pnp-lab/main/experiments/safe-groups/Five-Dials.html) and open the saved HTML file in a browser. You can also open [the local walkthrough](http://127.0.0.1:8000/experiments/safe-groups/Five-Dials.html) using the server below. The search uses only the rules. Separate counts show how many complete keys survive each choice.

| Dials 5–9 | First block | Valid keys left | What happens to dial 10? |
| --- | --- | ---: | --- |
| `01000` | 18 of 18 rules settled | 7,546 | Either value works in the block. |
| `01010` | 17 of 18 rules settled | 3,773 | Dial 10 must be 1. |

Flip dial 8 from 0 to 1. In the rule `NOT x6 OR NOT x8 OR x10`, the first two alternatives now fail. This choice still preserves thousands of keys, but the group can no longer settle that last rule by itself. In **Trace the search**, a fresh search on all 76 rules stalls with a group limit of four and succeeds with five. [View the saved counts and moves](experiments/safe-groups/results/threshold.json).

**Try a ring with only two keys.** On the [six-dial ring](experiments/safe-groups/instances/equal6.cnf), each 1 requires the next dial to read 1, including the link from dial 6 back to dial 1. Only `000000` and `111111` work. A chosen 1 forces the pattern forward. A chosen 0 forces it backward. Every fixed group that settles all its own rules must reach all six dials.

```sh
python experiments/safe-groups/solve.py experiments/safe-groups/instances/equal6.cnf --cap 5
python experiments/safe-groups/solve.py experiments/safe-groups/instances/equal6.cnf --cap 6
```

The first run returns `UNKNOWN`. The second returns `SAT` with `000000`. [The saved control](experiments/safe-groups/results/controls.json) includes both runs and both valid keys. The next example solves the same ring by recognizing equalities.

### Run Hidden Links

**Note 05.** Find the 15 equalities on the ring, then replay the saved deductions in the three large examples using the independent checker.

```sh
python experiments/hidden-links/links.py experiments/hidden-links/instances/equal6.cnf --proof
python experiments/hidden-links/replay.py
```

The first command returns `SAT`, a verified key of `000000` and one group containing all six dials. The second checks 4,993 deductions against the original clauses and verifies both keys of the 255-dial example.

**Run the solver directly from Python.** Run this block in a fresh Python session from the repository root. It reads the clauses of the 1,152-dial lock without using the planted groups or a saved answer. The optional accelerator above is recommended for this size.

```python
from pathlib import Path
import sys

lab = Path("experiments/hidden-links").resolve()
sys.path.insert(0, str(lab))
from links import read, solve, verified

n, clauses = read(lab / "instances" / "shuffled1152.cnf")
result = solve(n, clauses)
assert result["status"] == "SAT"
assert verified(clauses, result["key"])
print(n, len(clauses), len(result["groups"]), result["pairs"])
```

Expected output is `1152 11520 24 27072`. Each of the 24 groups of 48 contributes 1,128 pairs. A negative dial number in a group means its bit is reversed.

**Check the random sample.** This second Python block summarizes the [saved trials](experiments/hidden-links/results/trials.csv). The full runs above regenerate them from the fixed seeds.

```python
import csv
from collections import Counter

with open("experiments/hidden-links/results/trials.csv", newline="") as source:
    trials = list(csv.DictReader(source))

for rows in (trials, [row for row in trials if row["n"] == "64"]):
    totals = Counter(row["split_status"] for row in rows)
    found = sum(int(row["split_pairs"]) for row in rows)
    actual = sum(int(row["true_pairs"]) for row in rows)
    print(len(rows), totals["SAT"], totals["UNSAT"], totals["UNKNOWN"], found, actual)
```

| Formulas | SAT | UNSAT | UNKNOWN | Pairs found | Actual pairs |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1,500 | 999 | 251 | 250 | 4,682 | 9,826 |
| 100 at 64 dials | 1 | 0 | 99 | 0 | 2,229 |

A pair counts when both dials vary across working keys but their XOR stays constant. The [audit](experiments/hidden-links/audit.py) excludes fixed dials and impossible formulas from the pair counts.

### Run the interactive lab locally

To run the [website source](site/) locally, start a server **from the repository root** so the PDF links resolve.

```sh
python -m http.server 8000 --bind 127.0.0.1
```

Open the [12-dial demo](http://127.0.0.1:8000/site/), the [five-dial walkthrough](http://127.0.0.1:8000/experiments/safe-groups/Five-Dials.html) or the [Hidden Links proof](http://127.0.0.1:8000/experiments/hidden-links/Follow-the-Link.html). The research solvers run in Python. In a second terminal at the repository root, test the lab and the five-dial walkthrough with Node.js 24 and Python 3.12.

```sh
node --test
python experiments/safe-groups/check_walkthrough.py
```

## Research references

The [six Lock Lab studies](#research-papers) report our experiments. The works below explain the mathematical tools and their limits. The counts in the [results table](#safe-choices-on-two-samples) come from this repository.

### Safe choices and repairs

The first five entries follow the bibliography in [Note 06](papers/Branch-Repair.pdf#page=6). A useful starting point is the distinction between **what must hold** in every solution and **what can safely be imposed** while preserving a solution.

1. Gwynne and Kullmann, [Generalising unit-refutation completeness and SLUR via nested input resolution](https://arxiv.org/abs/1204.6529) (2013 preprint revision). Definition 4.3 gives the hierarchy behind unit propagation and failed-literal elimination, the two levels tested here.
2. Buss and Thapen, [DRAT and Propagation Redundancy Proofs Without New Variables](https://lmcs.episciences.org/7400) (2021). Definitions 1.12 and 1.13 formalize how a witness can justify adding a constraint without changing whether a solution exists.
3. Heule, Kiesl and Biere, [Encoding Redundancy for Satisfaction-Driven Clause Learning](https://fmv.jku.at/papers/HeuleKieslBiere-TACAS19.pdf) (2019). Explains how to search for evidence that a branch can be discarded and how to check a residual clause by assuming its negation.
4. Anders, Codel and Heule, [Simplify, Order, Break, Repeat](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.SAT.2026.4) (2026). Section 2.1 interprets a substitution as a repair for assignments violating a new constraint. Our level-2 test allows stronger contradiction checks than ordinary unit propagation.
5. Bonacina, Bonet, Kolokolova and Lauria, [Conditional Autarkies: Hard Formulas Made Easy](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.SAT.2026.8) (2026). Section 2.1 distinguishes ordinary and conditional autarkies. The direct-satisfaction comparison in Note 06 uses ordinary autarkies.
6. Bordeaux, Cadoli and Mancini, [A Unifying Framework for Structural Properties of CSPs: Definitions, Complexity, Tractability](https://www.microsoft.com/en-us/research/publication/a-unifying-framework-for-structural-properties-of-csps-definitions-complexity-tractability/) (2008). The definition of *fixability* explains the single-dial case where all other bits can stay unchanged.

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
