# Boolean Lock Lab · P vs NP

[Try the 12-dial lock](https://boolean-lock-lab.helen-ristov.chatgpt.site/) · [Run the code](#reproduce-the-work) · [Eight papers](#research-papers) · [Archived full README](README-archive-48ae1fc.md) · [References](#research-references) · [Historical letters](#historical-letters)

## Summary

**Can we prove a dial is safe to turn before we know a working combination?** Sometimes. On an 18-dial lock, the solver proved it could turn dial 1 on and still leave 60 working keys. On a 27-dial lock, we could verify a similar rule quickly once an exhaustive search had found it.

Across the two latest samples, the solver found **208 working keys and proved 12 locks impossible**. It resolved all 220 cases. Direct search used fewer calls to the same reasoning routine. **P versus NP remains open.** The missing step is a guarantee that covers every possible input at a polynomial cost.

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

| Constructed lock | Fewest other dials read | Safe turn | Working keys before → after |
| --- | --- | --- | ---: |
| [18 dials](experiments/conditional-repairs/final/challenge.cnf) | One, dial 4 | Dial 1 on | 92 → 60 |
| [27 dials](experiments/conditional-repairs/final/barrier.cnf) | Three, dials 1, 21 and 24 | Dial 18 on | 1,221 → 864 |

These minimums apply only to rules that leave the dials read unchanged and use one fixed flip pattern per reading. The 27-dial lock even accepts the all-zero key. The difficult part was [discovering the repair rule](experiments/conditional-repairs/#full-finite-audit-of-the-number-of-guards). A [separate verifier](experiments/conditional-repairs/verify27.py) checked all eight readings from the clauses alone.

## Experimental results

The latest solver keeps verified keys as soon as they appear. The first sample resumes 120 earlier stopping points. The second starts from scratch on 100 new 64-dial formulas. Earlier studies reuse some inputs, so the totals below cover only these two distinct samples.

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

## What would settle the question?

### Why 3-SAT is NP-complete

**P** contains decision problems solvable deterministically in polynomial time. **NP** contains those whose yes answers can be verified in polynomial time given a short certificate. A working key is such a certificate. Every problem in NP can also be [translated into 3-SAT](README-archive-48ae1fc.md#why-3-sat-is-np-complete) with polynomial overhead. That makes 3-SAT NP-complete.

### What remains open

- **To prove P = NP**, give a deterministic algorithm that correctly decides every 3-SAT formula in polynomial time. For our approach, prove that the solver can always find a safe next setting on every solvable remainder and finishes within the same polynomial bound on impossible inputs. At most $n$ such turns would produce a key if one exists.
- **To prove P ≠ NP**, show that no deterministic polynomial-time algorithm can decide 3-SAT, or establish such a lower bound for another problem in NP. A [counterexample to one shortcut](README-archive-48ae1fc.md#where-the-shortcut-breaks) only rules out that shortcut.

**Open research question.** Can we discover a useful repair efficiently whenever one is needed? A table reading $k$ dials may have $2^k$ rows. The experiments give no general bound on the size of the table or the work needed to find it.

## Reproduce the work

Use Python 3.12 with assertions enabled. The demo and saved-result checks use only the standard library.

```sh
git clone https://github.com/helenristov/pnp-lab.git
cd pnp-lab
python demo.py 8
python verify.py
```

Run `python demo.py` for all eight studies. The [run guide](RUNNING.md) covers full regeneration, including the two independent C++ audits. The [archived README](README-archive-48ae1fc.md) preserves the full report and [detailed comparisons](README-archive-48ae1fc.md#experimental-results).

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

[Experiment code and data](experiments/) · [Paper source](papers/source/) · [Full research archive](README-archive-48ae1fc.md)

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
