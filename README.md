# Boolean Lock Lab · P vs NP

[Try the 12-dial lock](https://boolean-lock-lab.helen-ristov.chatgpt.site/) · [Five studies](#research-papers) · [Algorithm](#how-the-hidden-links-algorithm-works) · [Results](#experimental-results) · [Reproduce the work](#reproduce-the-work) · [Historical letters](#historical-letters)

## Research synopsis

**Can we find a working combination by reading the rules of a lock, without trying every combination?** We began with a proposal to make every solvable lock open on all ones by reversing selected dial labels. That led to a smaller question. Can we always make **one safe choice** that preserves at least one working key?

Consider six on/off dials arranged in a ring. If a dial is on, the next one must be on, including the link from the last dial back to the first. Of the 64 possible combinations, only `000000` and `111111` work. Neither value is forced on the first dial. Yet **one choice determines the other five**. Our Hidden Links algorithm discovers all 15 pairwise equalities from the clauses in one sweep.

Across five studies, we tested how far that idea goes. On a constructed lock, we recovered 24 independent choices hidden in 1,152 dials. On 100 random 64-dial locks, the same method, even with one extra dial tested both ways, decided just one. We can prove useful shortcuts on some inputs. **The experiments settle neither P = NP nor P ≠ NP.**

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

These five exploratory studies were prepared with ChatGPT for Boolean Lock Lab on December 13, 2026. Each study tests a different way to use the same visible rules.

| Study | What we tried and learned | Code and data |
| --- | --- | --- |
| 01. [All-Ones Orientation](papers/All-Ones-Orientation.pdf) | Reversing selected labels can make any working key display all ones. Undoing those reversals recovers the key, so finding the right reversals carries the original search problem with it. Local groups of three solved all 4,096 relabelings of the demo but stalled on a second lock with the same key. | [Local solver](experiments/algebraic/orientation.py) |
| 02. [Algebraic Lock](papers/Algebraic-Lock.pdf) | We translated clauses into equations over bits. Allowing products of up to four variables instead of three solved the second 12-dial lock. Two 31-dial cases remained undecided. | [Algebra experiments](experiments/algebraic/) |
| 03. [One Safe Dial](papers/One-Safe-Dial.pdf) | Trying all eight settings of three selected dials before applying algebra decided both 31-dial cases. One had a unique key and the other had none. The bounded search settled 1,000 sampled formulas but stalled on a 28-dial lock with 26,411 keys. | [Probes and exact fallback](experiments/safe-dial/) |
| 04. [Safe Groups](papers/Safe-Groups.pdf) | Five dials could satisfy every rule they touched in the 28-dial lock. Six moves completed it. That same five-dial limit stalled on the six-dial ring. A separate method removed 378 helper dials from a 406-dial version of the puzzle. | [Group search](experiments/safe-groups/) and [walkthrough](experiments/safe-groups/Five-Dials.html) |
| 05. [Hidden Links](papers/Hidden-Links.md) ([PDF](papers/Hidden-Links.pdf)) | We looked for dials that must agree or disagree across all valid keys, even when neither dial has a forced value. The program solved the ring and recovered relationships hidden among thousands of clauses. | [Detector](experiments/hidden-links/) and [worked proof](papers/Hidden-Links.md#one-arrow-in-the-real-input) |

The [methods and results](experiments/README.md) include the sampling procedure, seeds, controls and limitations. [Paper source](papers/source/) is available for all five PDFs.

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

Our current procedure can return `UNKNOWN`. Each sweep makes at most `2n²` short tests. With a fixed split depth, the detector runs in polynomial time, but it can miss every useful relationship. In particular, [the initial tests learn nothing](papers/Hidden-Links.md#when-every-pair-test-misses) when every clause has three distinct dials and no pair occurs together twice. Unrestricted splitting can produce an exponential search tree.

**Why is finding every hidden equality hard?** Take any formula F and make a new lock that opens if two fresh dials agree **or** F has a solution. The new lock always has at least one key. The two dials must agree in every key exactly when F has no solution. A perfect polynomial-time equality detector would therefore already decide arbitrary 3-SAT. [Note 05 gives the three-literal construction](papers/Hidden-Links.md#what-would-a-perfect-detector-imply).

The next question is whether we can certify **one safe move** on the unresolved inputs and keep doing so after each simplification. Faster search on selected inputs cannot settle P versus NP. Even a bound of 1.5ⁿ is exponential and would be consistent with the [Exponential Time Hypothesis](https://cseweb.ucsd.edu/~russell/FGCA/lecture16.pdf#page=1).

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

[Full rerun](#regenerate-all-five-studies) · [Notes 01–03](#try-the-shortcut) · [Safe Groups](#where-the-shortcut-breaks) · [Hidden Links and sample counts](#run-hidden-links) · [Local website](#run-the-interactive-lab-locally)

Use Python 3.12 with assertions enabled. The research scripts use the standard library. If you already have the repository open, skip the first two commands. Run the remaining examples from the repository root.

```sh
git clone https://github.com/helenristov/pnp-lab.git
cd pnp-lab
python verify.py
```

The quick check verifies saved keys and input hashes for the original 1,000 sampled formulas, cross-checks the 1,500 inputs shared by Notes 04 and 05, tests the six-dial ring and replays the three large proofs. The 1,500 inputs include the original 1,000.

### Regenerate all five studies

The optional C++17 accelerator speeds up the Hidden Links trial loop. On Linux, macOS or WSL, compile it before the full run. Omit the compiler command for a slower Python-only run.

```sh
c++ -std=c++17 -O3 experiments/hidden-links/sweep.cpp -o experiments/hidden-links/sweep
python verify.py --full
```

The [verification script](verify.py) regenerates the experiments in a temporary directory and compares them with the committed data, including independent counts and the 28-dial scan. Allow several minutes. A successful run ends with `All 32 regenerated result files match.`

To rerun only the [Hidden Links experiments](experiments/hidden-links/) and compare all ten result files, use the following command.

```sh
python experiments/hidden-links/check.py --full
```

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

## Historical letters

- **Alan Turing to Max Newman, circa 1940.** Turing wrote, [“I am rather puzzled why you draw this distinction between proof finders and proof checkers.”](https://www.cs.virginia.edu/~evans/ctbook/Computability.pdf#page=12) A machine can try candidate proofs in order of length and check each one. If a proof exists, the search eventually finds it. The same idea gives the Lock Lab a brute-force solver that may still check all 2ⁿ keys. Whether 3-SAT can always be solved in polynomial time remains open. See the [King’s College archive](https://turingarchive.kings.cam.ac.uk/correspondence-amtd/amt-d-2) and [*Letters on Logic to Max Newman* in Oxford’s edition](https://academic.oup.com/book/42030/chapter-abstract/355743787) (pp. 212 and 215).
- **John Nash to the NSA, 1955.** Nash conjectured that for sufficiently complex encryption systems the average work of recovering a key could grow exponentially with its length. Read the [declassified NSA scans](https://www.nsa.gov/serve-from-netstorage/Portals/70/documents/news-features/press-room/press-releases/2012/nash-exhibit/nash_letters1.pdf) or Mike Rosulek’s transcription of the [January letters](https://web.engr.oregonstate.edu/~rosulekm/pubs/nash.pdf#page=2), [conjecture](https://web.engr.oregonstate.edu/~rosulekm/pubs/nash.pdf#page=4), [February letter](https://web.engr.oregonstate.edu/~rosulekm/pubs/nash.pdf#page=5) and [NSA replies](https://web.engr.oregonstate.edu/~rosulekm/pubs/nash.pdf#page=8).
- **Kurt Gödel to John von Neumann, March 20, 1956.** Gödel asked how quickly an optimal machine could decide whether a formula has a proof of a given length. Read the [English translation at Carnegie Mellon](https://www.cs.cmu.edu/~sutner/CDM/resources/GoedelvonNeumann.pdf) or the [German text and translation at Charles University](https://www.karlin.mff.cuni.cz/~krajicek/goedel-letter.pdf).

These letters anticipate related questions about computational effort. For the modern formulation and the role of NP-completeness, see [Stephen Cook’s problem description](https://www.claymath.org/wp-content/uploads/2022/06/pvsnp.pdf) and the [Clay Mathematics Institute overview](https://www.claymath.org/millennium/p-vs-np/).
