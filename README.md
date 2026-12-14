# Boolean Lock Lab · P vs NP

[Research synopsis](SYNOPSIS.md) · [Try the 12-dial lock](https://boolean-lock-lab.helen-ristov.chatgpt.site/) · [Why 3-SAT is NP-complete](#why-3-sat-is-np-complete) · [Read the papers](#research-papers) · [Where the shortcut breaks](#where-the-shortcut-breaks) · [Run the experiments](#reproduce-the-work) · [Read the letters](#historical-letters)

**Can you read a lock’s rules and choose one dial setting that keeps an opening combination possible?** If you could always do that in deterministic polynomial time, you could repeat the step to solve 3-SAT. That would prove P = NP.

A search that settled all 1,000 sampled formulas stalled on a lock with **26,411 valid keys**. [Note 04](papers/Safe-Groups.pdf) shows how to open it in six moves by finding groups of dials that satisfy every rule they touch. That method stalls at its five-dial limit on a six-dial ring with only two keys.

[Hidden Links](papers/Hidden-Links.md) solves the ring by recognizing that all six dials must agree. The same approach recovered 24 groups of 48 dials from 11,520 shuffled rules on a constructed lock. With one extra split it decided just one of 100 random 64-dial formulas. **P versus NP remains open.**

## How the lock works

A dial is a bit. A key is a complete string of bits. Each clause offers three alternatives, and at least one must be true. Every clause must pass for the lock to open. A lock can have zero, one or many keys. The rules are visible, and the same dial can appear in several rules.

For example, `x₁ OR x₂ OR x₃` rules out every key beginning with `000`. On a 12-dial lock, that one clause eliminates all 512 possible endings at once.

| What the live demo tells you | Combinations still possible |
| --- | ---: |
| Twelve binary dials start unset | 4,096 |
| The first clause rules out the prefix `000` | 3,584 |
| The first seven clauses together rule out seven different prefixes | 512 |
| Only `111` survives. The nine remaining clauses each force one more dial | 1 |

Checking a proposed key takes one pass through the rules. Finding a key requires making choices that work together. For this particular lock the rules reveal the choices directly. Brute force, counting up from all zeros, reaches the only key on try 4,096. The [interactive trace](https://boolean-lock-lab.helen-ristov.chatgpt.site/#smart) shows a branching solver using unit propagation and backtracking (DPLL) on that same lock.

**Why do the papers show a different key?** The website opens at `111111111111`. The paper’s [lab.cnf](experiments/algebraic/results/lab.cnf) reverses the labels on the dials marked by `101001010010`, including every occurrence in the rules. Now the key reads `010110101101`. XOR undoes the change. Finding a mask that makes all ones work is equivalent to finding a key. [A test](tests/lab.test.mjs) checks all 4,096 settings in both versions.

## Why 3-SAT is NP-complete

**Does any key open this lock?** That is the 3-SAT decision problem when every rule has three alternatives. Each alternative is a *literal*, such as `a` (dial on) or `NOT a` (dial off).

**1. 3-SAT is in NP.** The key itself is a short, checkable certificate for a “yes” answer. Given one bit per dial, we can check all `m` clauses with at most `3m` literal checks. That takes polynomial time in the input size.

**2. 3-SAT is NP-hard.** We can translate any instance of any decision problem in NP into a 3-SAT lock in polynomial time, preserving the yes-or-no answer. This is called a *reduction*. The Cook–Levin theorem first gives us a SAT lock with clauses of varying lengths. Its dials encode a proposed certificate and the steps of checking it. Its rules all pass exactly when those steps describe a valid check that accepts the certificate.

**Why do three literals suffice?** Suppose one rule has four alternatives, `a OR b OR c OR d`. Add a new dial `h` used only here and require both rules below to pass.

- `a OR b OR h`
- `NOT h OR c OR d`

| Original dials `abcd` | Which settings of `h` work? | Why |
| --- | --- | --- |
| `0000` | Neither | The first rule demands 1 and the second demands 0. |
| `0001` | 1 | Dial `d` satisfies the second rule. |
| `1000` | 0 | Dial `a` satisfies the first rule. |
| `1001` | Either | Each rule already has a true literal. |

If `a` or `b` is on, set `h` to 0. If `c` or `d` is on, set `h` to 1. Only `0000` leaves no choice of `h` that works.

Repeat the split for longer clauses. For a shorter clause, require two copies with opposite settings of a fresh dial as the extra alternatives. For example, `a OR b` becomes `(a OR b OR h) AND (a OR b OR NOT h)`. Repeat as needed. The total size grows only linearly in the length of the original clause list.

Those two properties make 3-SAT **NP-complete**. If a deterministic algorithm could decide every 3-SAT lock in polynomial time, we could translate and solve every problem in NP in polynomial time. That would prove **P = NP**. The guarantee must cover locks of every size, including those with no key.

[Read the reduction in Luca Trevisan’s complexity notes, §2.4](https://theory.stanford.edu/~trevisan/notes/complexitynotes01.pdf#page=14).

## Research papers

These exploratory notes were prepared with ChatGPT for Boolean Lock Lab on December 13, 2026. The experiments test specific algorithms. The mathematical arguments in the notes can be reviewed separately from the numerical checks.

| Paper | Method and finding | Implementation |
| --- | --- | --- |
| 01 · [Can every lock open on all ones?](papers/All-Ones-Orientation.pdf) | Combine local truth tables, XOR equations and implications. Groups of three recover all 4,096 relabelings of the demo. A different 12-dial lock with the same unique key defeats this setting. | [Local solver](experiments/algebraic/orientation.py) |
| 02 · [Can algebra find the dial reversals?](papers/Algebraic-Lock.pdf) | Encode every clause as a Boolean polynomial. Raising the degree limit from three to four solves the second 12-dial lock. Two 31-dial examples remain undecided. | [Algebra and replication](experiments/algebraic/) |
| 03 · [Can we open any 3-SAT lock?](papers/One-Safe-Dial.pdf) | Test small groups of settings before solving the remaining equations. A three-dial group settles both 31-dial cases. A constructed family defeats this procedure at every fixed group budget. The paper also gives an exact fallback and an encoding using binary projective lines. | [Probes, tables and encoding](experiments/safe-dial/) |
| 04 · [How many dials can we set safely?](papers/Safe-Groups.pdf) | Five is the minimum size of a first group that settles every rule it touches in the 28-dial lock. A second method recovers 378 helper dials in a 406-dial encoding of the same puzzle. On 900 sampled locks with 10–64 dials, the combined methods removed no more clauses than a simple one-dial test. | [Code and data](experiments/safe-groups/) · [Walkthrough](experiments/safe-groups/Five-Dials.html) |
| 05 · [Can we uncover hidden links between dials?](papers/Hidden-Links.md) · [PDF](papers/Hidden-Links.pdf) | Prove implications, merge equal or opposite dials and try one extra split. The one-split method decided 1,250 of 1,500 sampled formulas. The initial tests learn nothing when each clause uses three distinct dials and no pair appears twice. | [Code and data](experiments/hidden-links/) · [Proof paths](papers/Hidden-Links.md#one-arrow-in-the-real-input) |

See the [methods and results](experiments/README.md) for the seeds, measured counts, controls and limitations. [Paper source](papers/source/) is available for all five PDFs.

## Try the shortcut

From the repository root, run these commands with Python 3.12. The experiments use only the standard library.

```sh
python experiments/safe-dial/probe.py experiments/safe-dial/instances/S.cnf --panel 1 2 5 --strict
python experiments/safe-dial/probe.py experiments/safe-dial/instances/U.cnf --panel 1 2 5 --strict
```

[Lock S](experiments/safe-dial/instances/S.cnf) and [lock U](experiments/safe-dial/instances/U.cnf) differ in one sign in clause 3. Each command tests all eight settings of **dials 1, 2 and 5**. Each row represents 268,435,456 possible completions.

- **S** has one surviving row, `010`. It means dial 1 is 0, dial 2 is 1 and dial 5 is 0. Algebra forces the remaining 28 bits, giving `0110000011001111000010111001101`.
- **U** has a contradiction in every row, so no key exists.

Finding those three positions also took work. The strict search tried the empty set, all 31 single dials, all 465 pairs and three triples before it found this group. The [saved trace](experiments/safe-dial/results/examples.json) distinguishes that search from the automatic solver.

## Where the shortcut breaks

**Try the 28-dial puzzle.** [Download the interactive walkthrough](https://raw.githubusercontent.com/helenristov/pnp-lab/main/experiments/safe-groups/Five-Dials.html) and open the saved HTML file in a browser. You can also open [the local walkthrough](http://127.0.0.1:8000/experiments/safe-groups/Five-Dials.html) using the server below. The search uses only the rules. Separate counts show how many complete keys survive each choice.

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

The first run returns `UNKNOWN`. The second returns `SAT` with `000000`. [The saved control](experiments/safe-groups/results/controls.json) includes both runs and both valid keys. Another algorithm can simplify each pair of clauses to an implication and solve this ring directly. The obstacle is specific to the shortcut. Allowing arbitrarily large groups loses the polynomial running-time guarantee of the bounded search.

## What a hidden link buys us

In [one test](experiments/hidden-links/instances/shuffled1152.cnf), dials 1 and 1,098 never share a clause. Five implications prove that if dial 1 is on, dial 1,098 must be off. Five more prove the converse. That rules out both `11` and `00` no matter how the other 1,150 dials are set. Verified keys realize both `01` and `10`. We can store one bit for the pair and recover the other by flipping it.

[Read the full note in your browser](papers/Hidden-Links.md) or [download the interactive proof](https://raw.githubusercontent.com/helenristov/pnp-lab/main/experiments/hidden-links/Follow-the-Link.html) and open the saved HTML file. Each arrow traces back to numbered clauses. To see how the same program solves the six-dial ring or to check the saved evidence for all three large examples, run these commands from the repository root.

```sh
python experiments/hidden-links/links.py experiments/hidden-links/instances/equal6.cnf --proof
python experiments/hidden-links/replay.py
```

## Reproduce the work

```sh
git clone https://github.com/helenristov/pnp-lab.git
cd pnp-lab
python verify.py
```

The quick check verifies the original 1,000 sampled formulas, cross-checks the 1,500-case comparison in Notes 04 and 05, tests the six-dial ring and replays the three large proofs. Use Python 3.12 with assertions enabled.

For a complete rerun, the optional C++17 accelerator substantially reduces the time spent on Note 05. On Linux, macOS or WSL, run the following commands from the root. The Python-only version works if you omit the compiler command, but it takes much longer.

```sh
c++ -std=c++17 -O3 experiments/hidden-links/sweep.cpp -o experiments/hidden-links/sweep
python verify.py --full
```

The full run repeats the experiments in a temporary directory, including independent model counts and the slower 28-dial scan. It compares all 32 generated result files with the committed copies. Allow several minutes.

To run the [website source](site/) locally, start a server **from the repository root** so the PDF links resolve.

```sh
python -m http.server 8000 --bind 127.0.0.1
```

Open [the local lab](http://127.0.0.1:8000/site/). The browser runs the fixed 12-dial demo. The research solvers run in Python. To test the lab and the five-dial walkthrough, run these commands from the root with Node.js 24 and Python 3.12. No package installation is required.

```sh
node --test
python experiments/safe-groups/check_walkthrough.py
```

## What would settle the question?

A **safe** setting preserves at least one solution. A **forced** setting occurs in every solution. If the only keys are `0101` and `1010`, either value for dial 1 is safe, yet neither is forced.

Suppose a procedure always ran in polynomial time and made a safe choice whenever a solution existed. Simplify the clauses after each choice and repeat at most once per dial. Check the final key against the original rules. A satisfiable input keeps a solution at every step, and an impossible input can never pass the final check. Conversely, a polynomial-time SAT decision procedure could test whether setting a dial to zero preserves a solution. This is the search-to-decision reduction behind note 03.

The [last section of Hidden Links](papers/Hidden-Links.md#what-would-a-perfect-detector-imply) explains why a detector that could answer every equality question in polynomial time would already decide 3-SAT. A procedure that always finds one safe setting on each satisfiable remainder would suffice for the search. The proposed shortcuts can stall. The exact fallback can require exponential work. Faster search on selected instances establishes neither P = NP nor P ≠ NP. For example, a bound of 1.5ⁿ is still exponential. That bound alone would be consistent with the [Exponential Time Hypothesis](https://cseweb.ucsd.edu/~russell/FGCA/lecture16.pdf#page=1), which rules out a subexponential algorithm for 3-SAT in the number of variables.

## Historical letters

- **Alan Turing to Max Newman, circa 1940.** Turing wrote, [“I am rather puzzled why you draw this distinction between proof finders and proof checkers.”](https://www.cs.virginia.edu/~evans/ctbook/Computability.pdf#page=12) A machine can try candidate proofs in order of length and check each one. If a proof exists, the search eventually finds it. The same idea gives the Lock Lab a brute-force solver that may still check all 2ⁿ keys. Whether 3-SAT can always be solved in polynomial time remains open. See the [King’s College archive](https://turingarchive.kings.cam.ac.uk/correspondence-amtd/amt-d-2) and [*Letters on Logic to Max Newman* in Oxford’s edition](https://academic.oup.com/book/42030/chapter-abstract/355743787) (pp. 212 and 215).
- **John Nash to the NSA, 1955.** Nash conjectured that for sufficiently complex encryption systems the average work of recovering a key could grow exponentially with its length. Read the [declassified NSA scans](https://www.nsa.gov/serve-from-netstorage/Portals/70/documents/news-features/press-room/press-releases/2012/nash-exhibit/nash_letters1.pdf) or Mike Rosulek’s transcription of the [January letters](https://web.engr.oregonstate.edu/~rosulekm/pubs/nash.pdf#page=2), [conjecture](https://web.engr.oregonstate.edu/~rosulekm/pubs/nash.pdf#page=4), [February letter](https://web.engr.oregonstate.edu/~rosulekm/pubs/nash.pdf#page=5) and [NSA replies](https://web.engr.oregonstate.edu/~rosulekm/pubs/nash.pdf#page=8).
- **Kurt Gödel to John von Neumann, March 20, 1956.** Gödel asked how quickly an optimal machine could decide whether a formula has a proof of a given length. Read the [English translation at Carnegie Mellon](https://www.cs.cmu.edu/~sutner/CDM/resources/GoedelvonNeumann.pdf) or the [German text and translation at Charles University](https://www.karlin.mff.cuni.cz/~krajicek/goedel-letter.pdf).

These letters anticipate related questions about computational effort. For the modern formulation and the role of NP-completeness, see [Stephen Cook’s problem description](https://www.claymath.org/wp-content/uploads/2022/06/pvsnp.pdf) and the [Clay Mathematics Institute overview](https://www.claymath.org/millennium/p-vs-np/).
