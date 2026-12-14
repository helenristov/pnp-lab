# Boolean Lock Lab · P vs NP

[Try the 12-dial lock](https://boolean-lock-lab.helen-ristov.chatgpt.site/) · [Run the code](#reproduce-the-work) · [Eleven papers](#research-papers) · [Growth bound](#how-much-information-does-a-safe-turn-need) · [References](#research-references) · [Historical letters](#historical-letters)

## Summary

**Can the rules tell us which dial is safe to turn before we know a working key?** Sometimes. A safe turn keeps a solvable lock solvable. A **one-dial repair** gives a stronger guarantee. Set that dial to the chosen value and every working key still opens the lock, with all other dials untouched. We count a repair as **genuine** only when working keys originally existed on both sides.

[Note 10](papers/Compact-Repairs.pdf) found 130 locks where a genuine repair existed but the search missed it. [Note 11](papers/The-130-Missed-Repairs.pdf) recovered a repair for **all 130**. Of 200 fresh locks, 177 had such a repair. The revised search certified one on **172 of those 177**. These are first moves. Finding a complete key is a separate test.

**P versus NP remains open.** The broader search did more work and still missed five fresh cases. The notes are exploratory and have not been peer reviewed. [Read the research synopsis](SYNOPSIS.md) or [open the earlier full report](README-archive-48ae1fc.md).

## The 130 missed repairs

In the [dial 5 example](papers/The-130-Missed-Repairs.pdf#page=2), only two clauses could break if dial 5 were turned off.

$$
(x_5 \lor \neg x_{22} \lor x_{37}) \quad
(x_5 \lor \neg x_{22} \lor \neg x_{59})
$$

The new proof shows that **dial 22 is always off**. Its negation keeps both clauses true. All 800 keys that needed a change still work, and the other 2,532 stay as they were. Run `python demo.py 11` to verify the turn and try a second example where no dial is forced.

| What protects the turn? | Previously missed locks | Example |
| --- | ---: | --- |
| A forced setting in each threatened clause suffices for at least one repair | 79 | Turning off dial 5 works because dial 22 is always off. |
| Every genuine repair requires at least one pair of alternatives that cannot both fail | 51 | Dials 27 and 35 can each be off, but never together. That makes it safe to turn off dial 57. |

For a proposed setting $t$, only clauses of the form $(\neg t \lor a \lor b)$ can lose a true literal. The move works exactly when every key satisfies $a \lor b$ for each such clause. The [search](experiments/one-dial/search.py) tries to prove that setting both alternatives false leads to a contradiction. At each split it now scores every unset dial. The earlier procedure chose among dials in one short clause.

| Formulas | Solvable | Genuine repair exists | Earlier search, depth 8 | All dials, depth 8 | All dials, depth 9 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 300 original, 64 dials | 269 | 266 | 136 | 262 | 266 |
| 100 fresh, 64 dials | 88 | 88 | 44 | 87 | 87 |
| 100 fresh, 80 dials | 92 | 89 | 31 | 72 | 85 |

The earlier 300 inputs informed the choice of depth nine. We fixed the search rules before generating the two fresh batches. On the 130 misses, changing the choice of dial alone recovered **126** at depth eight. Giving the earlier search one more split recovered **39**. The new depth-nine scans scored about 47 times as many candidate dials as the old depth-eight scans. These counts measure coverage and work. We did not establish a speedup.

**When did the shortcut arrive?** The table counts a repair anywhere in a scan of all settings. In numeric dial order, a genuine first certificate arrived before any search branch satisfied all clauses on 9 of the 130 locks. Trying turns that threatened the fewest clauses first raised this to **32 of 130**. On another 60, the early certificate concerned an already forced dial. The search received only clauses. A separate audit used individual witness keys and contradiction proofs to classify the turns.

[130 cases](experiments/one-dial/data/missed-130.csv) · [All 500 cases](experiments/one-dial/data/cases.csv) · [Proofs and checks](experiments/one-dial/) · [Download Note 11](downloads/One-Dial-Experiments.zip)

## Can we discover a compact repair?

[Note 10](papers/Compact-Repairs.pdf) separates the size of a rule from the work of discovering it. Suppose `0101` opens a lock. To set the first dial to 0, keep any working key that already starts with 0 and replace the others with `0101`. For $n$ dials the circuit needs only $O(n)$ gates. It already contains a solution.

A deterministic algorithm that runs in polynomial time on every input and discovers a repair with a fixed target from the clauses of every solvable lock **exists if and only if P = NP**. Repeat the safe choice on the simplified lock at most $n$ times, then check the full key. Conversely, a polynomial-time SAT solver could recover a key one bit at a time and build the short rule above. This [equivalence](papers/Compact-Repairs.pdf#page=2) leaves the existence of the algorithm open.

What if we already know a key and want to change as few dials as possible? In a [constructed family](papers/Compact-Repairs.pdf#page=7), the all-zero key always works. The lock hides a 3-SAT formula $H$ with $p$ variables and $m$ clauses. Let $D=p+2m+1$, $N=5D$ and let $\rho$ be the smallest worst-case number of **changed dials** over all fixed-target repairs.

$$
H\text{ satisfiable} \Rightarrow \rho \le D
\qquad
H\text{ unsatisfiable} \Rightarrow \rho = 2D+1
$$

In this family, applying any repair with a budget of $D$ changes to the zero key reveals a solution of $H$ whenever such a repair exists. [Note 09](#how-much-information-does-a-safe-turn-need) counts **readings** under different rules. [Proof supplement](experiments/compact-repairs/supplement.md) · [Code and results](experiments/compact-repairs/) · [Download Note 10](downloads/Compact-Repair-Experiments.zip)

## The solver and its mathematical rules

A lock is a **3-SAT formula**. Each of its $n$ dials is either 0 or 1, giving $2^n$ possible keys. A clause such as $(x_1 \lor \neg x_2 \lor x_3)$ passes if dial 1 is on, dial 2 is off, or dial 3 is on. Only `010` fails that clause. On a 12-dial lock, it rules out 512 keys at once because the other nine dials can have any settings.

Every clause must pass. **Checking** a key takes at most $3m$ literal tests for $m$ clauses. **Finding** a key means choosing settings that work across all the clauses sharing those dials.

1. **Follow forced settings.** If two alternatives in a clause are false, the third must be true. Try each unset dial both ways. If one setting leads to a contradiction, keep the other and repeat. We call this routine **P2**.
2. **Prove a safe choice.** A forced setting occurs in every key. A safe setting leaves at least one key whenever one existed. To prove safety, show how to repair any key on the opposite side without breaking a clause.
3. **Keep a working key immediately.** Even a test looking for a contradiction may find a key. Restore earlier choices, fill unused dials with zeros and check every original clause.
4. **Report the outcome.** A verified key means `SAT`. A proof that no key exists means `UNSAT`. If the bounded tests run out of moves, return `UNKNOWN`. Only the last outcome leaves the case unresolved.

In symbols, let $F$ be the remaining rules and $F|_{x_i=b}$ the rules after setting dial $i$ to $b$. A turn is safe when

$$
\mathrm{SAT}(F) \Rightarrow \mathrm{SAT}(F|_{x_i=b}).
$$

In other words, a solvable lock must stay solvable.

### How a conditional repair works

The repair can depend on other dials. We prove each possible case, then commit only the target. In the example below, both starting keys work. For keys with dial 1 off, dial 4 determines which bits to flip together to turn dial 1 on. Keys with dial 1 already on stay unchanged.

![Two checked repairs. With dial 4 off, 000000000 becomes 101011110. With dial 4 on, 011110101 becomes 101110011. Both retain the suffix 110110000.](experiments/conditional-repairs/turn.svg)

| Constructed lock | Minimum readings per repair | Safe turn | Working keys before → after |
| --- | --- | --- | ---: |
| [18 dials](experiments/conditional-repairs/final/challenge.cnf) · fixed | One, dial 4 | Dial 1 on | 92 → 60 |
| [27 dials](experiments/conditional-repairs/final/barrier.cnf) · fixed | Three, dials 1, 21 and 24 | Dial 18 on | 1,221 → 864 |
| [Same 27 dials](experiments/safe-turns/#the-two-reading-rule) · adaptive | Two, dial 1 then either 21 or 27 | Dial 18 on | 1,221 → 864 |

The [fixed rule](experiments/conditional-repairs/#full-finite-audit-of-the-number-of-guards) chooses all its questions in advance. The **adaptive rule** reads dial 1 first. A 0 selects dial 21 and a 1 selects dial 27. Each path leaves the dials it reads unchanged and selects one set of bits to flip. A one-question tree would itself be fixed, so two is optimal here.

The readings describe how to repair a hypothetical key. The [program](experiments/safe-turns/discover.py) found the rule from the 81 clauses using 990 distinct propagation tests. A separate check covered all 1,221 keys. Even the all-zero key works on this lock.

## Experimental results

### Complete keys and impossibility proofs

The Note 08 solver keeps verified keys as soon as they appear. The first sample resumes 120 earlier stopping points. The second starts from scratch on 100 new 64-dial formulas. Earlier studies reuse some inputs, so the totals below cover only these two distinct samples.

| Sample | SAT | UNSAT | UNKNOWN | Total |
| --- | ---: | ---: | ---: | ---: |
| [Earlier cases](experiments/conditional-repairs/final/captured.csv) | 116 | 4 | 0 | 120 |
| [New cases](experiments/conditional-repairs/final/new.csv) | 92 | 8 | 0 | 100 |
| **Combined** | **208** | **12** | **0** | **220** |

### What changed when the solver kept keys?

On the earlier sample, proof attempts had already found working keys in all 87 cases where repairs alone stalled. Keeping those keys cut P2 calls by **79.5%** compared with trying pairs after repairs. Calls vary in cost, so the counts do not measure elapsed time.

| Method | Earlier P2 calls | New P2 calls | Cases resolved |
| --- | ---: | ---: | ---: |
| Repairs followed by pair trials | 164,354 | 173,632 | 219 of 220 |
| Keep and verify keys immediately | 33,759 | 66,665 | 220 of 220 |
| Unrestricted direct search | 1,117 | 1,209 | 220 of 220 |

### Why focus on 41 locks?

In this [subset of the earlier sample](papers/Examining-41-Locks.pdf), stronger proofs justified a first move on all 41 locks. Repairs alone finished 22. Trying pairs found the remaining 19 keys. **One safe turn does not guarantee a path to the last dial.**

### How much information does a safe turn need?

**Preliminary finding.** In the [family constructed in Note 09](papers/Safe-Turn-Bounds.pdf#page=4), adding five dials multiplies the number of possible combinations by 32. The minimum number of readings needed in the worst case increases by just **two**.

Each lock has one shared switch and $k$ blocks of five dials, so $n=5k+1$ for positive integers $k$. Let $R(n)$ be the smallest worst-case number of other dials a conditional flip rule must read to certify one safe turn. The rule may choose its next question based on earlier answers and must leave every dial it reads unchanged.

$$
R(n) = \frac{2(n-1)}{5} = 2k
$$

The number of possible assignments $C(n)$ grows exponentially. The number of readings grows linearly within this family.

$$
C(n) = 2^n \qquad R(n) = \Theta(n)
$$

| Dials $n$ | Possible assignments $C(n)$ | Worst-case readings $R(n)$ |
| ---: | ---: | ---: |
| 6 | 64 | 2 |
| 11 | 2,048 | 4 |
| 26 | 67,108,864 | 10 |
| 51 | 2,251,799,813,685,248 | 20 |
| 101 | $\approx 2.54 \times 10^{30}$ | 40 |
| 1,001 | $\approx 2.14 \times 10^{301}$ | 400 |

**Why two readings per block?** The switch tells each block’s output to copy either dial $b$ or dial $c$. When the switch changes, flip the output exactly when $b$ and $c$ differ. Reading both always suffices. Now take a key where the two inputs differ in every block. In each block, any one dial reading is also consistent with a key where the inputs agree. Even an adaptive rule needs a second reading in every block on this key. The [lower-bound proof](papers/Safe-Turn-Bounds.pdf#page=5) also rules out a cheaper choice of target.

For 101 dials, 40 readings feed 20 XOR comparisons. They generate $2^{20}=1{,}048{,}576$ possible flip patterns without storing a table. **The 40 readings describe how to repair a hypothetical working key.** The count excludes the work of discovering the rule or finding a key from scratch. Linear growth here does not establish P = NP. The earlier 27-dial lock belongs to a different family.

A [four-dial counterexample](experiments/safe-turns/data/core.cnf) has six working keys and admits no repair under these rules. [Note 10](papers/Compact-Repairs.pdf#page=3) allows a repair to change a dial it inspected. Two changes then suffice, and two different keys can map to the same output.

The [adaptive search](experiments/safe-turns/discover.py) succeeded on all 40 relabelings of the two earlier locks. The [switch detector](experiments/safe-turns/safe_turn.py) succeeded on all 400 relabelings of the new family. Neither found a first move on the same 100 unmodified 64-dial formulas used in Note 08. Those tests measure the reach of particular shortcuts. They add no new cases to the 220 above.

## What would settle the question?

### Why 3-SAT is NP-complete

**P** contains decision problems solvable deterministically in polynomial time. **NP** contains those whose yes answers can be verified in polynomial time given a short certificate. A working key is such a certificate. Every problem in NP can also be [translated into 3-SAT](README-archive-48ae1fc.md#why-3-sat-is-np-complete) with polynomial overhead. That makes 3-SAT NP-complete.

### What remains open

- **To prove P = NP**, give a deterministic algorithm that correctly decides every 3-SAT formula in polynomial time. For our approach, prove that the solver can always find a safe next setting on every solvable remainder and finishes within the same polynomial bound on impossible inputs. At most $n$ such turns would produce a key if one exists.
- **To prove P ≠ NP**, show that no deterministic polynomial-time algorithm can decide 3-SAT, or establish such a lower bound for another problem in NP. A [counterexample to one shortcut](README-archive-48ae1fc.md#where-the-shortcut-breaks) only rules out that shortcut.

**How deep must a proof go?** At depth $d$ each pair test visits at most $2^{d+1}-1$ search nodes. The five fresh misses had proofs at depth ten or eleven in a later diagnostic run. Those depths depend on the search order. No bound so far guarantees a useful turn for every input, and some solvable locks lack any genuine one-dial repair.

That leaves three questions for this approach.

1. **Generality.** Can a broader repair method cover every solvable 3-SAT formula?
2. **Discovery.** Can we find a safe move from the clauses in polynomial time, including the cost of failed attempts?
3. **Completeness.** Can we guarantee progress on every remaining formula until we find a verified key or correctly conclude that none exists?

## Reproduce the work

Use Python 3.12 with assertions enabled. The demo and saved-result checks use only the standard library.

```sh
git clone https://github.com/helenristov/pnp-lab.git
cd pnp-lab
python demo.py 10
python demo.py 11
python verify.py
```

Run `python demo.py` for all eleven studies. To regenerate the latest two studies separately and compare all 23 result files, run the following from the repository root.

```sh
python experiments/compact-repairs/check.py --full
python experiments/one-dial/check.py --full
python experiments/one-dial/controls.py
```

The [run guide](RUNNING.md) covers full regeneration, including the two independent C++ audits. The [archived README](README-archive-48ae1fc.md) preserves the full report and [detailed comparisons](README-archive-48ae1fc.md#experimental-results).

## Research papers

| Study | Main finding |
| --- | --- |
| 01 · [All-Ones Orientation](papers/All-Ones-Orientation.pdf) | Finding the right relabeling already supplies a key. |
| 02 · [Algebraic Lock](papers/Algebraic-Lock.pdf) | Combining equations exposed dependencies that local tests missed. |
| 03 · [One Safe Dial](papers/One-Safe-Dial.pdf) | Testing three dials resolved two algebraic stalls. A 28-dial example remained open. |
| 04 · [Safe Groups](papers/Safe-Groups.pdf) | Assigning groups solved that example, but a fixed group limit failed on a ring. |
| 05 · [Hidden Links](papers/Hidden-Links.pdf) | The detector recovered all 15 equalities in the ring. |
| 06 · [Finding Safe Choices in 3-SAT](papers/Branch-Repair.pdf) | Repairing existing keys justified settings that were optional. |
| 07 · [Where the 41 Locks Stalled](papers/Examining-41-Locks.pdf) | Proving a first move and finishing a lock required different tests. |
| 08 · [One Safe Turn](papers/One-Safe-Turn.pdf) | Conditional flips preserved solutions. Retaining verified keys reduced solver work. |
| 09 · [The Information Cost of a Safe Turn](papers/Safe-Turn-Bounds.pdf) | Adapting the second question saved one reading on 27 dials. A growing family required linearly many readings. |
| 10 · [Can we discover a compact repair?](papers/Compact-Repairs.pdf) | Every solvable lock has a short rule. A universal polynomial-time finder for fixed-target repairs would decide 3-SAT. |
| 11 · [The 130 Missed Repairs](papers/The-130-Missed-Repairs.pdf) | A broader search recovered all 130 misses and certified a turn on 172 of 177 eligible fresh locks. |

[Note 11 bundle](downloads/One-Dial-Experiments.zip) · [Note 10 bundle](downloads/Compact-Repair-Experiments.zip) · [Note 09 bundle](downloads/Safe-Turn-Experiments.zip) · [Experiment code and data](experiments/) · [Paper source](papers/source/) · [Full research archive](README-archive-48ae1fc.md)

## Research references

The [eleven studies](#research-papers) report the lab’s experiments. The works below explain the mathematical methods, their origins and their limits.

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

### Compact repairs and one-dial proofs

- Moser and Scheder, [A Full Derandomization of Schöning’s k-SAT Algorithm](https://page.math.tu-berlin.de/~felsner/SemWS17-18/k-sat-Moser-Scheder.pdf). Searching within a bounded distance of a given assignment.
- Ginsberg, Parkes and Roy, [Supermodels and Robustness](https://cdn.aaai.org/AAAI/1998/AAAI98-047.pdf). Repairing small changes to a satisfying assignment.
- Dubois and Dequen, [A backbone-search heuristic for efficient solving of hard 3-SAT formulae](https://ijcai.org/proceedings/2001/35). Literals shared by all solutions.
- Pollitt et al., [Revisiting Clause Vivification](https://www.cs.cmu.edu/~mheule/publications/PoS25-viv.pdf). Proving that some literals can be dropped from a clause.
- Heule and van Maaren, [March_dl](https://www.cs.utexas.edu/~marijn/publications/JSAT2_3_Heule.pdf). Heuristics for selecting a variable to split on.
- Illinois CS 473, [SAT self-reduction](https://courses.grainger.illinois.edu/cs473/sp2011/Lectures/24_notes.pdf#page=7). Recovering a satisfying assignment with repeated decision queries.

### Decision trees and information

- Buhrman and de Wolf, [Complexity Measures and Decision Tree Complexity](https://homepages.cwi.nl/~rdewolf/publ/other/tcs.pdf). How to count adaptive queries independently of the computation between them.
- Stanford EE276, [Entropy, Relative Entropy, and Mutual Information](https://web.stanford.edu/class/ee276/files/previous_notes/lecture_2.pdf). Background for the average information content of a flip pattern.
- Akshay et al., [What’s hard about Boolean Functional Synthesis](https://arxiv.org/abs/1804.05507). How to construct Boolean outputs that satisfy a relation on inputs.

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

- Har-Peled, [NP Completeness I, Theorem 1.3.2](https://courses.grainger.illinois.edu/cs573/fa2013/lec/lec/01_npc.pdf). The 3-SAT result used in the [specified-turn reduction](experiments/safe-turns/supplement.md).
- Cook, [The P versus NP Problem](https://www.claymath.org/wp-content/uploads/2022/06/pvsnp.pdf), and the [Clay Mathematics Institute overview](https://www.claymath.org/millennium/p-vs-np/). The formal problem statement and the role of NP-completeness.
- Trevisan, [Computational Complexity, §2.4](https://theory.stanford.edu/~trevisan/notes/complexitynotes01.pdf#page=14), and Aspnes, [Notes on Computational Complexity Theory, §5.3.1](https://cs.yale.edu/homes/aspnes/classes/468/notes.pdf#page=52). How to reduce SAT to 3-SAT and recover a key from a decision procedure.
- Impagliazzo and Paturi, [On the Complexity of k-SAT](https://cseweb.ucsd.edu/~paturi/myPapers/pubs/ImpagliazzoPaturi_2001_jcss.pdf) (2001), and [ETH for problems beyond 3-SAT](https://cseweb.ucsd.edu/~russell/FGCA/lecture16.pdf). The Exponential Time Hypothesis and what a faster exponential algorithm would establish.

## Historical letters

- **Alan Turing to Max Newman, circa 1940.** Turing wrote, [“I am rather puzzled why you draw this distinction between proof finders and proof checkers.”](https://www.cs.virginia.edu/~evans/ctbook/Computability.pdf#page=12) A machine can try candidate proofs in order of length and check each one. If a proof exists, the search eventually finds it. The same idea gives the Lock Lab a brute-force solver that may still check all 2ⁿ keys. Whether 3-SAT can always be solved in polynomial time remains open. See the [King’s College archive](https://turingarchive.kings.cam.ac.uk/correspondence-amtd/amt-d-2) and [*Letters on Logic to Max Newman* in Oxford’s edition](https://academic.oup.com/book/42030/chapter-abstract/355743787) (pp. 212 and 215).
- **John Nash to the NSA, 1955.** Nash conjectured that for sufficiently complex encryption systems the average work of recovering a key could grow exponentially with its length. Read the [declassified NSA scans](https://www.nsa.gov/serve-from-netstorage/Portals/70/documents/news-features/press-room/press-releases/2012/nash-exhibit/nash_letters1.pdf) or Mike Rosulek’s transcription of the [January letters](https://web.engr.oregonstate.edu/~rosulekm/pubs/nash.pdf#page=2), [conjecture](https://web.engr.oregonstate.edu/~rosulekm/pubs/nash.pdf#page=4), [February letter](https://web.engr.oregonstate.edu/~rosulekm/pubs/nash.pdf#page=5) and [NSA replies](https://web.engr.oregonstate.edu/~rosulekm/pubs/nash.pdf#page=8).
- **Kurt Gödel to John von Neumann, March 20, 1956.** Gödel asked how quickly an optimal machine could decide whether a formula has a proof of a given length. Read the [English translation at Carnegie Mellon](https://www.cs.cmu.edu/~sutner/CDM/resources/GoedelvonNeumann.pdf) or the [German text and translation at Charles University](https://www.karlin.mff.cuni.cz/~krajicek/goedel-letter.pdf).

These letters anticipate related questions about computational effort. For the modern formulation and the role of NP-completeness, see [Stephen Cook’s problem description](https://www.claymath.org/wp-content/uploads/2022/06/pvsnp.pdf) and the [Clay Mathematics Institute overview](https://www.claymath.org/millennium/p-vs-np/).
