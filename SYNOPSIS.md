# What the Boolean Lock Lab found

**Boolean Lock Lab · Research synopsis · 16 December 2026**

[All 22 studies](research-notes/README.md#all-studies) · [Note 10](research-notes/LockLab-Note-10.pdf) · [Note 11](research-notes/LockLab-Note-11.pdf) · [Note 12](research-notes/LockLab-Note-12.pdf) · [Note 13](research-notes/LockLab-Note-13.pdf) · [Unified](benchmarks/unified/) · [Note 18](experiments/exception-choices/) · [Note 19](experiments/overlapping/) · [Note 20](experiments/concealed/) · [Note 21](experiments/reductions/) · [Note 22](experiments/screening/) · [Run the examples](RUNNING.md)

**Unified can recognize and exploit mathematical structure by combining rules that look unrelated.** In 40 benchmark locks, each dial appeared twice in the parity equations. That made the total count of ones across all the equations even, yet the rules required an odd total. That contradiction ruled out every possible key at once. The five external solvers took [about 47 to 129 times as long](benchmarks/unified/competition/results/sensitivity.csv) on average to reach the same conclusion on these 40 locks. [See the original ten-solver comparison](benchmarks/unified/competition/).

**[unified-256](benchmarks/unified-256/) extends the solver to four 64-bit words per dial set.** On 999 random SATLIB problems, no parity equation was extracted. Using signed scores and fewer trials saved 40.0% of CPU time at 150 variables and 65.5% at 250 relative to the original policy on the wider engine. It had the lowest median CPU time on all 200 impossible locks in the two largest groups. [See the results, data sources and limits](README.md#2-solver-benchmark-results).

Can the rules of a puzzle tell us how to open it without trying every combination? We built a series of programs to find out. The rules sometimes force a bit. Sometimes a bit is optional and we can prove that choosing one side keeps a solution. In the eighth study we found exact limits on one way of making a safe choice. We also caught the solver discarding working keys during proof attempts. Recovering those keys saved work, although direct search still used the fewest inference calls. In the ninth study, choosing the next question based on the previous answer shortened the proof on a 27-dial example.

Notes 10 and 11 ask whether a short repair rule can be discovered efficiently. The revised search proved a genuine turn on all 130 locks missed in Note 10. It missed five eligible examples on fresh inputs. The original 300 locks helped shape the method, so the new 200 are reported separately.

Note 12 recovered those five turns with a second split choice. On another 100 locks, it proved a turn on all 89 eligible cases. The additional attempts cost more than increasing the depth limit in the original search on the same sample. The main mathematical result concerns the limits of binary splitting and unit propagation. [See the comparison and proof](#how-deep-must-a-proof-go).

[Note 13](research-notes/LockLab-Note-13.pdf) combines parity, signed links, repairs and complete search. Unified solved all 2,160 locks in each of five rounds. Its mean PAR-2 of 0.471 ms ranked first of ten in this run. Removing 40 impossible parity locks moved it to third. [Benchmark and sensitivity check](benchmarks/unified/competition/)

[Follow the solver results](#solver-improvements) · [Follow the mathematical formulation](#mathematical-formulation) · [Review the remaining cases](experiments/combined/remaining.csv)

## How the question changed

The lock is a model of 3-SAT. Each dial is a Boolean variable. Each visible rule gives three alternatives, at least one of which must hold. A key must satisfy every rule. Checking a key takes one pass. Finding one requires choices that work across all the rules at once. The dials interact through shared rules.

1. **[All ones](research-notes/LockLab-Note-01.pdf).** Could we flip the labels on selected dials so the key always reads all ones? Any working key gives a way to do that. A successful choice of flips also gives a key, by reversing those flips. Finding the right labels carries the original search problem with it.
2. **[Algebra](research-notes/LockLab-Note-02.pdf).** We translated each rule into an equation over bits. Combining equations exposed dependencies that individual rules concealed. Limiting the degree of the equations kept the calculations manageable, but two 31-dial puzzles remained undecided.
3. **[One safe dial](research-notes/LockLab-Note-03.pdf).** Trying all eight settings of three selected dials before using algebra resolved both puzzles. One had a unique key and the other had none. A 28-dial lock with 26,411 keys defeated the bounded procedure. Every dial could take either value across the keys.
4. **[Safe groups](research-notes/LockLab-Note-04.pdf).** We looked for settings that satisfy every rule touching a small group. That lets us put the group aside. On the 28-dial lock, setting dials 5–9 to `01000` settled all 18 rules they touched. Six moves finished the lock. The same five-dial limit stalled on a simple six-dial ring.
5. **[Hidden links](research-notes/Hidden-Links.md).** The ring has just two keys, `000000` and `111111`. Neither value is forced on any one dial, yet every pair must agree. The new program recognized all 15 equalities in one sweep. A single choice now determines the whole ring.
6. **[Finding safe choices](research-notes/LockLab-Note-06.pdf).** Propose the settings forced by a trial. Check whether applying them to any key on the opposite branch would leave every rule satisfied. A successful check lets us keep the trial and its consequences.
7. **[Where the 41 locks stalled](research-notes/LockLab-Note-07.pdf).** Allow a bounded proof by cases. If no other move follows, try two dials together and keep their consequences only when they finish the lock.
8. **[One Safe Turn](research-notes/LockLab-Note-08.pdf).** Allow the repair to depend on a few other dials. Certify every case, then commit just the target. Test the cost of discovering a rule separately from the cost of verifying it.
9. **[The Information Cost of a Safe Turn](research-notes/LockLab-Note-09.pdf).** Let each answer determine which dial to read next. Measure how many questions a repair needs separately from the effort spent discovering the repair.
10. **[Can we discover a compact repair?](research-notes/LockLab-Note-10.pdf)** A stored key gives a short rule. Finding a rule with one fixed safe target for every solvable formula in polynomial time would already decide 3-SAT.
11. **[The 130 Missed Repairs](research-notes/LockLab-Note-11.pdf).** We changed how the proof search chooses its next variable, compared depth limits and tested the method on two new samples.
12. **[How Deep Is a Safe Turn?](research-notes/LockLab-Note-12.pdf)** We compared a different order of decisions with a stronger algebraic rule and bounded the worst-case depth of one-dial proofs.
13. **[How many choices remain?](research-notes/LockLab-Note-13.pdf)** The combined solver shares algebra and proven links. A separate substitution test asks how much search can be eliminated before choosing any values.
14. **[Logarithmic choices](research-notes/LockLab-Note-14.pdf)** asks when only a few independent bits need to be enumerated.
15. **[Repeated subproblems](research-notes/LockLab-Note-15.pdf)** exploits repeated pieces of the grid counterexample.
16. **[Coordinated reductions](research-notes/LockLab-Note-16.pdf)** tests simultaneous rewrites and table width on rings and archived formulas.
17. **[A key before a safe turn](research-notes/LockLab-Note-17.pdf)** separates the effort to find a key from the effort to prove a small substitution safe.
18. **[Many exceptions, few choices?](research-notes/LockLab-Note-18.pdf)** Seven free dials accounted for the parity of 545 rows on a lock with 50 keys. A small description can still take substantial work to find.
19. **[What parity leaves out](research-notes/LockLab-Note-19.pdf)** The same parity equations can correspond to 16, 12 or zero keys. Following signed neighbors also reduced the number of search nodes on random formulas.

## How Hidden Links works

Suppose we suspect that when A is on, B must be on. Only **A on and B off** could disprove that claim.

1. Try single settings and pairs of settings. Simplify the rules under each trial. Keep the short rules with one or two alternatives. Set aside the untouched triples for this test.
2. Turn short rules into arrows. For example, “A is off or B is on” gives “if A is on, B is on.” If the arrows force some dial from on to off and also from off to on, the trial is impossible. Even the short rules alone contradict it.
3. Record what the failed trial proves. Connect the arrows across the entire formula. If two settings force each other, represent them by one bit, reversing a label when needed. Simplify and repeat.
4. If progress stops, choose one frequently occurring dial and try its two values separately. Keep only links proved in every case that could still work. Check any complete key against the original rules. If neither a key nor an impossibility proof emerges, return `UNKNOWN`.

**A concrete example.** Dials 1 and 1,098 never share a rule in the 11,520-rule test. A five-step chain shows that setting dial 1 to 1 forces dial 1,098 to 0. A second chain shows that setting dial 1,098 to 0 forces dial 1 to 1. The first chain eliminates `11` and the second eliminates `00`. We verified complete keys with both `01` and `10`. One bit now represents both dials. [Follow the proof](research-notes/Hidden-Links.md#two-dials-that-never-share-a-rule).

## What Hidden Links can do

| Experiment | What the detector established |
| --- | --- |
| 1,152 dials and 11,520 shuffled rules | Recovered all 24 deliberately hidden groups of 48. Only 24 independent choices remained. |
| 1,120 dials and 11,276 rules | Recovered the earlier 28-dial puzzle. The safe-group method finished it. The expanded key passed every original rule. |
| 255 dials and 10,795 rules | All 130,050 initial trials missed. Splitting on one dial exposed exactly two complementary keys. |
| 1,500 random formulas with no planted groups | The one-split version found 999 keys, proved 251 formulas impossible and left 250 unresolved. It recovered 4,682 of 9,826 genuine pairs whose bits vary together. |
| The 100 random 64-dial formulas alone | It decided one and missed all 2,229 genuine pairs. |

This is useful as **preprocessing**. A configuration tool could replace two options that always agree with one switch, or explain why enabling one option rules out another. A SAT solver could hand the reduced puzzle to a second method and then expand its answer. The mixed 1,120-dial experiment demonstrates that handoff. Production performance and speed relative to existing solvers remain untested. The large examples were constructed controls. The random sample covered one clause density.

## When both settings work

In a [24-dial example](experiments/branch-repair/examples/case24-100.cnf), the rules force dial 20 off. They allow dial 5 to be on or off. Trying dial 5 off gives 20 settings that satisfy all 86 rules they touch. Just one rule remains. Setting dial 6 on and the two free dials off yields `101001010000000110000100`. A separate count found seven keys with dial 5 off and seventeen with it on.

In general a group can leave some touched rules unfinished. For each such rule, try to construct a failure by taking the opposite branch and making every unchanged alternative false. A contradiction proves that a key taking that branch cannot lose the rule when the group is changed. Require that proof for every affected rule before committing. [Read the algorithm and proof](experiments/branch-repair/README.md#algorithm-in-standard-notation).

Of the 250 cases left open by Hidden Links, an [earlier repair method](experiments/branch-repair/screen.py) resolved 30. We reran the remaining 220 original inputs. Stronger probing alone resolved 69. Adding one-dial repairs raised that to 141. Allowing the full inferred group raised it to 146, including 128 verified keys and 18 proofs of impossibility. This required about 4.56 times as many unit-propagation calls as stronger probing alone. On 100 fresh 64-dial inputs, the full procedure returned 42 keys, proved 12 impossible and left 46 unresolved. [Compare the seven configurations](experiments/branch-repair/results/summary.txt).

## What happened to the 120 unresolved cases?

The 74 earlier and 46 later cases came from two different samples. We resumed them from the [recorded stopping points](experiments/proof-gaps/inputs/stalls.jsonl). The combined procedure and direct search each produced 116 verified keys and four proofs of impossibility. We designed the pair step after seeing these cases, so this comparison cannot predict performance on unseen inputs.

In 41 of the 74 earlier cases, the old procedure had proposed a valid repair but lacked a proof. Two extra levels of case analysis justified a first move in every one. Repairs alone finished 22. Pair trials alone finished 30. Both finished the same 15. Repairs followed by pairs finished all 41. Across those 41, the combined method made 74,150 calls to the shared reasoning routine. Direct search made 433. These are operation counts, and individual calls vary in cost.

A [five-dial counterexample](experiments/proof-gaps/examples/five.cnf) needs a mixture of zeros and ones in both triples `(a,b,c)` and `(c,d,e)`. The combined method stalls after 40 pair trials. Yet `01001` works, and so do 17 other keys. Keeping a partial setting that settles all the clauses it touches can solve [this entire family](experiments/proof-gaps/family.py).

[Another replay](experiments/conditional-repairs/#supplementary-partial-repairs) examined 39 of the same cases where progress had stopped after at least one repair. Of 237 valid partial trials in the exact audit, a bounded check certified 234. Only three cases produced a certificate before pair search found a key. Total calls rose when the extra checks were included.

## How much information did one safe turn need?

Consider a fixed set of dials to read. For each possible reading, pick one set of bits to flip together on keys with the wrong target. Leave the dials read unchanged. This reasoning is hypothetical. After proving every case, we can set the target even without knowing a key.

| Example | Fewest dials read under this rule | Working keys before and after | How we found the rule |
| --- | ---: | --- | --- |
| [18 dials](experiments/conditional-repairs/final/challenge.cnf) | 1 | 92 to 60 | The program detected parity equations and tested flips from the clauses. |
| [27 dials](experiments/conditional-repairs/final/barrier.cnf) | 3 | 1,221 to 864 | Exhaustive analysis found eight patterns indexed by dials 1, 21 and 24. |

The [27-dial verifier](experiments/conditional-repairs/verify27.py) checked every pattern using only the clauses and the table. It also rejected an intentionally damaged copy. The [two independent counts](experiments/conditional-repairs/#full-finite-audit-of-the-number-of-guards) established that no pattern table of this kind using fewer than three readings works for any target on this lock. Even the all-zero key opens it. The lower bound concerns certifying the turn under this specific rule.

### What changes when the next question depends on the answer?

The [new search](experiments/safe-turns/discover.py) turns dial 18 on in the same 27-dial lock. For a key with dial 18 off, read dial 1. Read dial 21 if the answer was 0, or dial 27 if it was 1. The [four paths](experiments/safe-turns/#the-two-reading-rule) cover the 357 keys that need a repair. All 864 other keys already have dial 18 on. Two readings suffice on any path. One would be a fixed rule and is already ruled out.

[Note 09](research-notes/LockLab-Note-09.pdf) separates three costs.

- **Using the rule.** On a family of $5k+1$ dials, even an adaptive repair needs $2k$ readings in the worst case. With a uniform choice among source keys, the best adaptive rule reads $1.5k$ on average.
- **Representing its output.** On that family, $2^k$ different masks are necessary. Just $k$ XOR comparisons and a switch flip can generate them. This is a compact way to describe the repairs.
- **Accessing the input.** For a different construction with $4n$ clauses, a deterministic solver given only indexed access to clauses can be forced to inspect at least $2n$ of them before naming any safe setting. The bound allows unlimited computation between inspections.

A [four-dial lock](experiments/safe-turns/data/core.cnf) with six keys admits no conditional XOR repair that preserves each dial read on a path. One can still see a working key immediately. The experiment also found no first turn with either new detector on the 100 earlier 64-dial formulas. See the [controls](experiments/safe-turns/data/replay.json) and [the limits of checking a specified move](experiments/safe-turns/supplement.md).

## What did the compact repair study establish?

[Note 10](experiments/compact-repairs/) allows the repair to change inspected dials. This solves the four-dial obstruction with at most two changes. In general, storing one working key gives a linear-size circuit for a fixed turn. It returns the input if it already has the requested value, and the stored key otherwise.

Preserving most of a key is a stricter task. The [construction on PDF pages 8–10](research-notes/LockLab-Note-10.pdf#page=8) always admits the all-zero key. When a hidden formula is solvable, any rule changing at most one fifth of the dials on every key reveals a solution to the hidden formula. Longer groups of equal dials extend the argument to any fixed approximation factor for worst-case movement. These statements concern specific constructions.

## Why did the proof search miss 130 turns?

Among 269 solvable 64-dial inputs, 266 allowed a turn that changed one dial and preserved every key, with both values available beforehand. The other three required two, two and three changes respectively. The bounded search certified a one-dial move on 136. Its first certificate was genuine and preceded any working key in 17 cases.

[Note 11](experiments/one-dial/) examined all 130 misses. For 79, the always-true literals protected every threatened clause of at least one genuine turn. For the other 51, even the simplest repair needed a pair of alternatives that could vary separately but could never both be false. Scoring all unset dials at each split recovered 126 cases at depth eight and all 130 at depth nine.

The timing of a discovery matters. On these 130 cases, trying turns that threaten the fewest clauses first raised early genuine first certificates from 9 to 32 at depth nine. Another 60 early certificates in the second ordering involved forced targets. The full depth-nine scans scored approximately 47 times as many candidates as the earlier depth-eight scans. The [fresh results](experiments/one-dial/data/summary.json) were 87 of 88 eligible 64-dial locks and 85 of 89 eligible 80-dial locks. The separate audit can take exponential time.

## What improved the solver?

When a proof attempt found a complete key, the earlier routine reported only that it could not prove a contradiction. The revised routine restores earlier choices, verifies the candidate against the original clauses and stops on success. This recovered every one of the 87 keys missed by repairs alone on the same 120 stopping points. Two other conditional repair tests deliberately ignored such incidental keys. They completed 55 and 18 of those 87 cases, respectively.

| Sample | SAT | UNSAT | UNKNOWN | Calls with pair trials | Calls keeping keys | Direct search calls |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [120 old stops](experiments/conditional-repairs/final/captured.csv) | 116 | 4 | 0 | 164,354 | 33,759 | 1,117 |
| [100 new formulas](experiments/conditional-repairs/final/new.csv) | 92 | 8 | 0 | 173,632 | 66,665 | 1,209 |

The outcome columns describe immediate key verification. Both SAT and UNSAT count as resolved. The pair procedure decided 99 of the 100 new cases. Direct search decided all of both samples. Calls to P2 count invocations of a variable-cost routine. These sample results do not establish worst-case running time.

## How deep must a proof go?

In [Note 12](experiments/depth/) the same 50-dial lock required 16 splits along the longest path under the Note 11 rule and only five when the proof divided the chain near the middle. The tree shrank from 131,071 nodes to 63. Adding 32 parity equations cancelled all the internal variables. The two ends must disagree, so both settings of the target work.

The [depth bound](experiments/depth/proofs.md) takes the best genuine target and split choices on each eligible lock, then the worst lock of size $n$. The result is $D^\ast(n)=\Theta(n)$ for proof trees using only unit propagation and binary splits. Some such trees also need exponentially many leaves. Algebraic reasoning can bypass the construction. The parity checker recognized all 120 shuffled examples, but its required four-clause patterns did not occur in any of the 600 random formulas checked.

The [new test](experiments/depth/data/comparison.csv) used 100 fresh 80-dial inputs. All 89 solvable locks had a genuine repair. The original policy reached 86 at depth nine. Retrying the second choice reached 89 at 6.79 times the node visits. A [later depth-eleven test](experiments/depth/data/extra.csv) also reached 89, using fewer nodes than retries. These experiments measured proof coverage in complete scans. They did not test a complete solver for arbitrary 3-SAT.

## Where the combined solver helps

On the 100 deliberately linked examples, sharing signed links with the algebra decided every case before branching. On the standard 2,160, enabling all rules saved 8.7% of main splits relative to a restart in the same engine, while median runtime increased 9.8%. [Controlled experiments](benchmarks/unified/#timed-comparison)

The mathematical opportunity is to remove irrelevant choices before search. Each additional four-dial equality group doubled the number of leaves once the solver followed the full branching pattern. In a separate test, replacing linked dials with one representative removed all 65,535 main splits on a 69-dial example. It left 20 clauses on five dials. A polynomial-time procedure that always reduces a formula of length $N$ to at most $c\log_2 N$ free bits, with polynomial work to check each completion, would give a polynomial-time decision. [The conditional argument](benchmarks/unified/bound.md) also covers decomposition into independent pieces. No guarantee covers general 3-SAT.

## Two ways to read the latest results

### Solver improvements

On every round of the published benchmark, all 1,095 Unified SAT calls returned genuine keys and all 1,065 UNSAT calls matched independently certified impossibility labels. [SAT precision and accuracy were both 100%](experiments/combined/precision.csv) on this suite. The same 2,160 formulas were reused in each round. The [comparison with repeated blocks](benchmarks/reuse/) is a separate test of a possible optimization. The block method helped on selected impossible examples and slowed some solvable variants. It has not been added to the timed Unified implementation.

The [combined analysis](experiments/combined/) counts each shared formula once. At least one capped procedure gave a decision on 2,074 cases. Additional rank and elimination-order searches increased that to 2,088. The [remaining 72](experiments/combined/remaining.csv) include 63 solvable and nine impossible cases. Unified answered all 72. These results indicate where the simplified procedures still need search. They measure overlapping decisions, with no new speed ranking.

[Note 19’s search comparison](experiments/overlapping/results/summary.csv) uses a different benchmark from the Unified competition. On 144 new formulas, signed branching answered 141 decisions within the original node cap, up from 110. It finished 128 complete covers, up from 84. [The larger run](experiments/overlapping/results/followup.csv) established the remaining answers without giving the capped search credit for them.

[Note 22’s screening experiment](experiments/screening/results/new.csv) tested which triples to use before solving local equations. On 120 fresh altered problems the median largest local system shrank from 288 groups to 12. The procedure produced 120 checked keys, up from 92 with Note 21. It left all 30 problems open when a quarter of the rules changed in a separate test. A [random walk](experiments/screening/results/walk.csv) found a key on all 534 solvable problems. These are experiments in finding keys on group problems. Unified’s code and timing comparison are unchanged.

### Mathematical formulation

The [rank argument](experiments/choices/PROOFS.md) bounds the cost of conditioning on enough bits to leave a binary formula. A grid family requires linear rank by that route. The [block method](experiments/repetition/PROOFS.md) handles certain large grids because it only needs to remember the interaction of a small part with the rest. The [coordinated reduction](experiments/interfaces/PROOFS.md) can shrink an entire ring even when no pair of dials is forced to agree. Each result concerns a specific representation.

[Note 17](experiments/safe-moves/PROOFS.md) asks whether there is always an efficient proof of a useful first move. The draft argument constructs a class on which a unique key can be recovered by linear algebra, while justifying a small substitution in the specified resolution system requires exponential length. The argument also covers a separate family of impossible formulas. This distinction leaves room for methods that construct a key directly or use different proofs.

On a separate [128-dial random example](experiments/safe-moves/examples/lock128.cnf), the local proof search could not certify a first move. Subsequent complete analysis identified 50 working keys and 15,637 safe replacement maps. Only 996 of the maps actually changed a key. This finite test illustrates the difficulty of discovery. The asymptotic argument uses a different constructed family.

[Note 18](experiments/exception-choices/THEORY.md) found that a compact pattern can leave an NP-complete task when we try to recover a key. Its bounded cover search finished 300 of 328 random inputs. A larger diagnostic traversal counted every key on all 328, including nine previously unresolved inputs that proved impossible.

[Note 19](experiments/overlapping/THEORY.md) proposes an extension where the number of free cycles is logarithmic in the size of a specially constructed lock. On 256-dial controls, four choices determined 792 varying exception rows. Preserving the signs of the original clauses was essential. The algebraic shortcut assumes that the core is identifiable and uniquely forced. These finite checks do not prove the general mathematical claim.

[Note 20](experiments/concealed/THEORY.md) removed the difference in occurrence counts. On two constructed families the signs still revealed groups of copies and complements. One example reduced 209,952 dials to six choices. A different signing with the same parity information left 64 choices. In general the surviving rules can still encode an NP-complete problem.

[Note 21](experiments/reductions/THEORY.md) reconstructed the order of a ring of 27 groups and counted exactly 648 keys. A second method combined local options on a 248,832-dial construction. [Note 22](experiments/screening/THEORY.md) found a partial key for that same construction. Fixing 2,112 of the 3,072 groups leaves every possible completion of the other 960 groups valid. The $2^{960}$ completions represent freedom once a suitable partial key has been found.

The [conditional bounds](README.md#mathematical-results) identify two costs. We must find a useful representation efficiently, and we must bound the remaining search. One proposed bound covers a fixed substitution after logarithmically many restricted edits. The substitution can exclude every key. A separate solvable family forces a linear cover for this screen.

## What a proof would still need

A **forced** setting occurs in every key. A **safe** setting leaves at least one key possible. To commit a setting while looking for one key, the second guarantee suffices. In the six-dial ring, choosing either value is safe. In a lock with no keys, neither choice can succeed.

A proof of P = NP could give a deterministic procedure that always runs in polynomial time and always preserves at least one key whenever a key exists. Repeat on the simplified puzzle at most once per dial, then check the final string. If a solution existed, the procedure preserved one throughout. If none existed, the final check must fail. This would decide 3-SAT, an [NP-complete problem](archive/README-archive-01c488b.md#why-3-sat-is-np-complete).

**The missing step is guaranteed progress at bounded cost.** Fixed-depth tests can stop with no conclusion. Allowing an unrestricted sequence of two-way splits can produce an exponential search tree. Detecting every equality is itself a demanding target. For any puzzle F, make a new lock that opens when two fresh dials agree **or** F opens. The new lock always opens. The two dials must agree in every key exactly when F has no key. A complete polynomial-time equality detector would therefore already decide 3-SAT. [The three-literal construction](research-notes/Hidden-Links.md#what-would-a-perfect-detector-imply) makes this precise.

The [three-dial counterexample](experiments/branch-repair/examples/three.cnf) rejects only `000` and `111`. Changing one dial can turn a working key into one of those failures. No dial forces a second setting. Choosing two different values together would solve the puzzle, yet our trial rule cannot propose that pair. The follow-up tries that pair successfully. Note 08 investigated how cheaply useful partial results could be retained. An exact audit found 164 valid partial pair trials across 14 of the 19 stalls left after stronger repairs. These may include additional implied settings. The experiments establish neither P = NP nor P ≠ NP.

[Reproduce the work](README.md#6-code-to-reproduce-the-work) · [Research references](README.md#7-research-references) · [Historical letters](README.md#8-historical-letters-of-interest)
