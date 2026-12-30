# LockLab repairs as redundancy proof steps

*Working draft, 27 December 2026. A design with a first proof-logging
test build (see "Proof-logging test build"); not independently reviewed. The literature section was checked against the
sources listed at the end on 27 December 2026. The section "Where this sits
in LockLab's own work" was added after reading all ten working papers, the
Paper 09 studies 40–42 and every research note; it corrects earlier drafts,
which did not credit that work.*

LockLab's engines commit a choice before splitting when they can show that
any solution with the opposite value can be *repaired* into one with this
value. In proof complexity the same idea is called **redundancy**: a clause
may be added to a formula, even though it does not follow from it, if
adding it cannot turn a satisfiable formula into an unsatisfiable one.
LockLab got there first for its own rule: Note 06 (13 December 2026)
already identifies the level-1 block repair as a propagation-redundancy
check for the unit ℓ with witness W, citing Buss & Thapen. This note
extends that identification to every repair type in the Native engine
([`solvers/engine/solver/locklab.cpp`](../../solvers/engine/solver/locklab.cpp),
the engine behind Native-SCC), whose semantics Paper 03 ("When one side of a decision is
enough") and Paper 07 Lemma 8 set out, and turns it into proofs that standard tools check. It
has two goals:

1. **Checkable answers in a standard format.** If each repair becomes one
   proof step, every "no solution" answer can be emitted as a proof and
   checked by an independent, widely used tool. The benchmark's UNSAT
   *labels* already carry Glucose RUP proofs, and Paper 09 Study 40B adds a
   LockLab-format refutation writer for fallback UNSAT answers. What was
   missing is a proof of the engine's own reasoning, repairs included, in
   a standard format: Paper 03 notes that "the Native command line emits
   no general certificate of unsatisfiability", and Paper 07 that its
   evidence is not identified "with a standard proof format".
2. **A precise proof system.** Writing the repairs down as rules defines a
   proof system, "LR" below, whose strength can then be studied. That is
   where the open problems are, and LockLab already has lower bounds for
   weaker systems on its own constructed families (see below).

## The open problem

Proving strong lower bounds for redundancy-based systems, PR in
particular, is a known hard problem. Buss and Thapen (SAT 2019; journal
version 2021) mapped part of this landscape for the variants without new
variables. A superpolynomial lower bound for full PR without new variables
(PR⁻) is still open: the literature check below (27 December 2026) found
none. The only proven exponential bound in this family is for the weaker
RAT⁻, and a recent preprint, not yet peer reviewed, claims one for SPR⁻
that by its own account does not cover PR⁻ steps with large discrepancy.
A result for PR⁻, even for a natural fragment, would be a significant
contribution to proof complexity. It would not settle P vs NP, but it would
be a real advance. Re-check the literature before relying on this, since
the area is active.

## Where this sits in LockLab's own work

I read the ten working papers (01, 02, 05 and 10 at the level of abstract,
structure and scope, since they concern representation and model counts
and contain no proof-system content; 03, 04, 06, 07, 08 and 09 in their
repair and proof sections; 04 and 08 in full), Paper 09's studies 40, 40A,
40B, 41 and 42 (the last through its audit table in the paper), and every
research note, 01–47. Notes 06, 08, 10, 12, 17, 26 and 47 I read in full,
and Note 09 through its main theorem. For the rest, Note 11 included, I
read the summary page and searched the text for proof-system terms. I also
read the Originality Shortlist, REVIEW.md, and the benchmark README's
certificate section. The unnumbered PDFs are editions of numbered
notes (89–99% the same text), and the 324-page report collects Notes
01–43. What overlaps:

| LockLab work | What it already has | How this note relates |
|---|---|---|
| **Note 06** (13 Dec) | Safe_j(G, ℓ, W): for each shortened clause D, P_j(G, ¬ℓ ∪ ¬D) = ⊥. States that at level 1 this **is a PR check for the unit ℓ with witness W**, and that level 2 needs failed-literal reasoning beyond unit propagation. Cites Buss & Thapen, Heule–Kiesl–Biere, Anders–Codel–Heule (SR). | The PR mapping started here. This note extends it to the released engine's guards, group flips, deeper checks and internal-node repairs. The level-2 point is why the logging build writes failed probes and deep-check lemmas as RUP lines *before* the PR line. |
| **Paper 03 ("When one side of a decision is enough"), Paper 07 Lemma 8** | The repair semantics: safe commitment, the failure-preimage clause test, one-sided refutation, guarded commitment (Coq: `LockLabRepair.guarded_images`, `chain_preserves_existence`). Both papers decline to identify the evidence with a standard proof format. | "How the engine commits a repair" below restates this semantics in PR terms. The Coq proof covers the model of the engine; a DPR proof checks one actual run. The two complement each other. |
| **Paper 06 §1–9** | Each logged repair map replayed on every discarded model by truth table (n ≤ 12): 152 accepted repairs, 1,790 image checks, two independent checkers, and 9 of 9 injected trace faults caught. | The corruption test below is the proof-checker version of these negative controls. It is not truth-table bound, so it runs on all 3,563 non-parity UNSAT proofs. |
| **Paper 09, Study 40B** (27 Dec) | A separate Python writer re-derives a refutation after a fallback UNSAT, with its own verifier and **a LockLab-specific JSON format, "not a standard LRAT or DRAT certificate"**. Rules: unit, split, close, XOR link, and repair, a substitution that may copy or negate input bits (SR-like). 120 of 120 fallback UNSAT calls replayed; 64 of 64 damaged certificates rejected. It does not show that the C++ engine took those steps. | The closest prior. Differences: here the patched C++ engine writes the lines itself as it searches; the format is standard DPR (a superset of DRAT), checked by dpr-trim; proofs are clausal, not split-tree replays; and discrepancy is measured. 40B's repair rule can copy bits, so it is closer to SR than to PR. |
| **Paper 09, Study 41** | A 37-clause formula on which the 40B writer needs 1,769,471 records with the pairs first and 26 with the core first, so the default budget withholds the answer. | Measured below: the logging build gives 21 lines in either order. |
| **Paper 08, Study II** | On S_k^-, the switch repair takes main search from 4·2^k + 3 nodes to 3, then to 1. Paper 08 notes that a procedure recognizing the redundant clause "could expose a pure variable". | Measured below: the whole refutation is 5 lines, with 2 PR lines, for every k up to 31. |
| **Notes 10–12** | Note 10: repair *radius*, the most bits any model must change. Deciding whether a target works within fixed radius r is coNP-complete, and approximating the radius is as hard as 3-SAT. Of 269 satisfiable random 64-variable formulas, 266 have a radius-1 repair. Note 11: a one-bit overwrite of t is valid iff F ⊨ D for every (¬t ∨ D) ∈ F. **Note 12: certifying such an overwrite with unit propagation and splits needs depth Θ(n), and exponentially many leaves, on an expander parity family** (the lower-bound half is marked as pending independent review). | Radius is the semantic counterpart of discrepancy. Note 10's census (radius 1 almost always suffices) matches what is measured below at the proof level (discrepancy 0 almost always suffices). Note 11's condition is RAT with the resolvents proved by splits: in proof form, RUP lemmas followed by one RAT line, as logged here. Note 12 is a tree-like lower bound for justifying exactly such a step. |
| **Notes 08–09** | Conditional XOR repairs that keep the bits they read: the exact minimum is 3 fixed reads or 2 adaptive reads on the 27-variable formula. On the 5k+1-variable family the minimum is 2k reads, with 2^k distinct masks. | A guarded repair is a PR clause ℓ ∨ ¬guards, so reads become clause width. PR is less restricted (the witness may change read bits), and SR with copies covers Note 09's family in one step (t ↦ 1, y_i ↦ c_i). |
| **Paper 04, Notes 17, 26, 47** | A strict 3-CNF with a unique model found by Gaussian elimination. **Every first substitution of 1 to ⌊n/8⌋ variables needs 2^Ω(n) resolution lines** (width and expansion). Paper 04 ("What a different certificate could do") notes that a PR witness equal to a full model makes the check vacuous. Note 47: an immediately satisfiable family whose forced literal needs exponential resolution. | LockLab already has lower bounds, for resolution and for tree-like propagation with splits, on certifying the very steps that become PR lines here. It has also noticed that PR with a whole model as witness escapes them. The open problem becomes concrete in LockLab's own terms: **on Paper 04's family, does a first substitution have a PR⁻ certificate of small discrepancy?** By Buss & Thapen Thm 20 that is the regime SPR⁻ lower bounds would reach. |
| **Note 33** | For equivalent encodings, minimum DAG-resolution length changes by at most 4, while the engine's splits range from 0 to 65,535 with the order of repair checks. | The engine's tree and its shortest proof are different measures. Both appear below. |
| **benchmarks/README.md** | 1,025 UNSAT labels checked by replaying 67,600 Glucose RUP steps; 40 by parity cancellation. | Those proofs certify the labels; the logged proofs certify the engine's answers. Sizes compared below. |

**So what is new here, relative to LockLab?** Not the idea that repairs are
redundancy steps: Note 06 had it. What is new:

* the mapping carried through for every released repair form, including
  internal-node repairs;
* proofs written by the engine itself in a standard format, at benchmark
  scale;
* agreement with an external checker, tested by corruption;
* discrepancy measurements, which place the repairs in the PR landscape;
* the connection, set out above, between LockLab's existing lower bounds
  for weaker systems and the open PR⁻ problem.

## Background: the redundancy rules

Notation: *F* is a CNF formula, *C* a clause, and α = ¬*C* the assignment
that falsifies exactly the literals of *C*. *F*|ω is *F* under a (partial)
assignment or substitution ω: satisfied clauses removed, falsified
literals deleted. *G* ⊢₁ *D* means unit propagation on *G* ∧ ¬*D* reaches a
conflict (*D* is a RUP consequence of *G*).

* **RUP** (reverse unit propagation): add *C* if *F* ⊢₁ *C*. Equivalent to
  resolution in proof strength.
* **RAT** (Järvisalo, Heule & Biere 2012): add *C* if some literal ℓ ∈ *C*
  satisfies: for every clause *D* ∈ *F* containing ¬ℓ, *F* ⊢₁ *C* ∪ (*D* \ {¬ℓ}).
  This is PR with the witness "α with ℓ flipped".
* **PR**, propagation redundancy (Heule, Kiesl & Biere 2017): add *C* if
  there is an assignment ω satisfying *C* with *F*|α ⊢₁ *F*|ω, meaning
  every clause of *F*|ω is a RUP consequence of *F*|α. Any model of *F* that
  falsifies *C* can be overwritten by ω to give a model of *F* ∧ *C*.
* **SPR**, subset PR: as PR, but ω assigns exactly the variables of α
  (it may flip some of them).
* **SR**, substitution redundancy (Buss & Thapen 2021): as PR, but ω may be
  a substitution, mapping variables to literals or constants; the condition
  is still ω ⊨ *C* and *F*|α ⊢₁ *F*|ω. Symmetries are substitutions.
* **Discrepancy** of a PR step: the number of variables ω assigns that α
  does not (Buss & Thapen 2021, Sec. 3.2).

The strength order is BC ≤ RAT ≤ SPR ≤ PR ≤ SR. A superscript ⁻ means no
new variables; a leading D means clause deletion is allowed.

## What is known (checked 27 December 2026)

* **Short proofs without new variables.** SPR⁻ has polynomial-size
  refutations of the pigeonhole principle (Heule, Kiesl & Biere 2017/2019),
  and of the bit pigeonhole, parity and clique-coloring principles and
  Tseitin formulas (Buss & Thapen 2021, Sec. 4). All of these are
  exponentially hard for resolution.
* **Equivalences.** With deletion, DBC⁻, DRAT⁻, DSPR⁻ and DPR⁻ are
  polynomially equivalent (Kiesl, Rebola-Pardo & Heule 2018; Buss & Thapen
  2021, Thm 16). PR⁻ steps of discrepancy δ can be replaced by SPR⁻ steps
  at cost 2^δ (Buss & Thapen 2021, Thm 20), so SPR⁻ simulates PR⁻ when
  discrepancy is logarithmic, but no polynomial simulation is known in
  general. With new variables, all of these systems are equivalent to
  extended resolution.
* **Lower bounds.**
  * RAT⁻: exponential, for the bit pigeonhole principle, when no input
    clause is deleted (Buss & Thapen 2021, Thm 33). This separates RAT⁻
    from SPR⁻ and DRAT⁻.
  * SPR⁻: listed as open by Yolcu & Heule (2022/23). A preprint
    (Podgorski, Zenodo, 8 December 2026) claims the first exponential
    lower bound: random 3-XOR formulas need 2^Ω(*n*) lines in SPR⁻ and in
    DSPR⁻ without deletion of input clauses. It is **not peer reviewed**;
    I read only its abstract. By its own account it does not cover
    deletion of input clauses or **PR⁻ with large discrepancy**, and its
    constant makes the bound vacuous below about 4·10¹³ variables.
  * PR⁻, SR⁻, DPR⁻, DSR⁻: no lower bounds found.
* **Open problems stated in the literature** (Buss & Thapen 2021, Sec. 6):
  whether SPR⁻ or SR⁻ simulates Frege; whether DPR⁻ or DSR⁻ simulates
  extended resolution; whether SPR⁻, DSPR⁻ or DSR⁻ refute all
  unsatisfiable 3-XOR formulas in polynomial size; the even coloring and
  graph pigeonhole principles for SPR⁻; how DPR⁻ and DSR⁻ compare.
* **Random 3-CNF.** Not addressed for any of these systems in the sources
  read. Nor is the fragment "add only redundant unit clauses, then
  resolution".
* **Symmetry.** A dominance rule for certified symmetry breaking (Bogaerts,
  Gocht, McCreesh & Nordström 2022) is stronger than these redundancy rules
  (Kołodziejczyk & Thapen 2024).

## How the engine commits a repair

This restates the semantics of Paper 03's section "When one side of a decision
is enough" and Paper 07 Lemma 8 in redundancy terms. In the released engines repairs run only at the root of the search
([locklab.cpp:397](../../solvers/engine/solver/locklab.cpp)). `try_repair`
([:317](../../solvers/engine/solver/locklab.cpp)) chooses a target
variable and value, the literal ℓ, and builds two states, both closed under
the engine's propagation:

* `src`: the current root state *s* plus ¬ℓ, a stand-in for "a model with ℓ
  false";
* `dst`: *s* plus ℓ.

`repair` ([:291](../../solvers/engine/solver/locklab.cpp)) then tries, in
order, the repair forms below, each checked by `safe`
([:278](../../solvers/engine/solver/locklab.cpp)). On success the engine
sets *s* := `dst`, which commits ℓ.

Because *s* at the root holds only literals implied by *F* and earlier
commitments, **each released repair adds one unit clause (ℓ)**. Then α = ¬ℓ.
That makes the mapping unusually clean. (The test-only builds that repair at
every node commit ℓ under the current decisions *d*; the added clause is
then (¬*d* ∨ ℓ), and everything below carries over with α = *d* ∧ ¬ℓ.)

### What `safe` checks

`safe(input, m, value, flip, depth)` looks at every clause *c* that
touches the variable set *m*. For an overwrite (`flip` false) it skips *c*
if the written values on *m* already satisfy it; otherwise it calls
`refute` ([:266](../../solvers/engine/solver/locklab.cpp)) on `input` with
the rest of *c* set false, and requires a conflict. With `depth` 0,
`refute` is one propagation (`extend`). In redundancy terms:

> for every clause *c* that the witness touches and does not satisfy,
> *F* ∧ α ⊢ (*c* restricted to the variables outside *m*).

That is the PR condition, clause by clause, under two provisos taken up
below: the engine's propagation is unit propagation **plus Gaussian
elimination**, and `depth` > 0 adds case splits.

## The mapping

| Repair (engine code) | Witness | Rule | Clause added |
|---|---|---|---|
| **Single** (code 1, `safe(input, target, …)`) | ω = {ℓ} | RAT on ℓ | (ℓ) |
| **Block overwrite** (code 2, `block = dest.k & ~keep`) | ω = ℓ plus every literal that propagation from *s* ∧ ℓ newly forces | PR | (ℓ) |
| **Group flip** (code 3, `toggle = (src.v ^ dst.v) & ~keep`) | substitution σ: *x* ↦ ¬*x* for *x* in the toggle set | SR (PR if every toggled variable is fixed in `src`) | (ℓ) |
| **Guarded** (code 4, splits on guard *g*) | one witness per guard value | two PR/SR steps and one RUP step | (ℓ ∨ *g*), (ℓ ∨ ¬*g*), then (ℓ) |
| **Symmetry** (test build only) | substitution σ⁻¹, a symmetry of *F* fixing *s* | SR | (ℓ) |

### Single repair = RAT

`safe(input, target, dst.v, false, 0)` checks each clause *c* containing
¬ℓ, the clauses that setting ℓ could break, and requires
*F* ∧ ¬ℓ ∧ ¬(*c* \ {¬ℓ}) ⊢₁ ⊥. That is exactly the RAT condition on ℓ for
the unit clause (ℓ). Single repairs are therefore DRAT steps, checkable by
`drat-trim` today.

### Block overwrite = PR with a propagation witness

The witness writes ℓ and every variable that `dst` newly forces. For each
clause the write touches and does not satisfy, `safe` requires its untouched
part to be refuted under `src`. This is the PR condition for (ℓ) with
ω = (`dst` restricted to `block`). The witness is not arbitrary: it is
*ℓ together with its propagation consequences*. That restriction is part of
what makes LR a specific fragment of PR⁻, not all of it.

### Group flip = SR with a negation substitution

`safe(input, toggle, 0, true, 0)` tests each clause *c* touching the
toggle set with those literals negated. That is the condition
*F* ∧ α ⊢₁ *c*∘σ for the substitution σ that negates the toggled variables.
The toggle set can include variables that `src` leaves unassigned, and for
those σ is a genuine substitution. So group flip is an SR step in general,
and a PR step only when every toggled variable is fixed in `src`, in which
case σ can be replaced by constants. It also has to check σ(*C*) = (¬ℓ);
that holds because α is ¬ℓ.

### Guarded repair = case split on a guard

For a guard *g*, `repair` extends both `src` and `dst` by *g* = 0 and,
separately, *g* = 1, and requires a repair in each case
([:304–310](../../solvers/engine/solver/locklab.cpp)); the two cases may use
different repair forms. In proof form:

1. add (ℓ ∨ *g*) by the repair found for *g* = 0, whose α is ¬ℓ ∧ ¬*g*;
2. add (ℓ ∨ ¬*g*) by the repair found for *g* = 1;
3. add (ℓ) by RUP, resolving the two.

Nested guards (the engine allows two levels) give at most four redundancy
steps and three RUP steps per committed literal.

### Depth-1 checks = extra RUP lemmas

When `safe` is called with `depth` 1, `refute` may split once on a
variable *b* and refute both sides. A redundancy checker only accepts
unit propagation, so the split must appear as lemmas first: for the
clause *c* being checked, add the RUP clause
(*C* ∨ (*c* \ *m*) ∨ ¬*b*), whose negation propagates to a conflict on the
*b* = 1 side; the *b* = 0 side then closes by propagation. Depth *k* needs
up to 2*ᵏ* − 1 such lemmas per checked clause.

### Symmetry repair = SR with a symmetry

The test-only symmetry build (on `frontier/tractable-families`,
`solvers/frontier/pigeonhole_repairs.py`) commits ℓ when a symmetry σ of
*F* fixes the current state *s* and *s* ∧ ¬ℓ propagates to σ⁻¹(ℓ). Take the witness τ: first apply σ⁻¹,
then set the literal σ⁻¹(ℓ) true. Then τ ⊨ (ℓ), and because σ⁻¹ maps *F*
onto itself, *F*|τ is *F* with σ⁻¹(ℓ) set true. Each of its clauses is a
RUP consequence of *F*|α: under ¬ℓ, propagation derives σ⁻¹(ℓ), which is
exactly the engine's check, and that closes every clause that lost the
literal ¬σ⁻¹(ℓ). So each symmetry repair is one SR
step. There is one complication: once earlier lemmas have been added, σ is
a symmetry of *F* but not of *F* plus the lemmas, and SR must check those
too. Lemmas from finished sibling subtrees can be deleted. Lemmas on the
current path are satisfied under *s*, and so are their images, because σ
fixes *s*; they then pass by propagation. This argument needs checking in
detail before implementation.

### The rest of the engine is RUP

* **Failed probes** (both values of a variable conflict,
  [:359](../../solvers/engine/solver/locklab.cpp)) and the forced value
  when one side fails: RUP units.
* **Common units** (*u* follows from both *x* and ¬*x*,
  [:371](../../solvers/engine/solver/locklab.cpp)): two RUP lemmas,
  (*x* ∨ *u*) then (*u*).
* **Learned links** (*x* ≡ *t* from probes,
  [:383](../../solvers/engine/solver/locklab.cpp)) and the binary clauses
  from complementary triples or the pair pass: RUP clauses.
* **The search tree**: the standard DPLL refutation, one RUP clause per
  closed node.

## Proof-logging test build (first version)

Files in this folder, run under Linux or WSL with g++:

* [`check_dpr.py`](check_dpr.py): an independent checker for DPR proofs
  (RUP, RAT and PR lines, with deletion). It imports nothing from the
  solvers.
* [`logging_build.py`](logging_build.py): builds a patched copy of the
  Native engine source (the released source is unchanged) that writes a
  DPR proof as it solves. Failed probes, common units, extracted binary
  clauses and closed search nodes become RUP lines; single repairs PR lines
  with witness {ℓ}; block overwrites PR lines with witness "ℓ plus what the
  repaired state newly forces"; guarded repairs one PR line per guard case,
  then a RUP line.
* [`test_proofs.py`](test_proofs.py) and [`bench_proofs.py`](bench_proofs.py):
  the tests below. Results: [`proofs.csv`](proofs.csv),
  [`proofs-summary.md`](proofs-summary.md).

So that every step is RUP or PR, this version differs from the released
engine in four ways: **Gaussian elimination is off** (equations are dropped
and no links are learned); group flips are off (SR steps); depth-1 repair
checks are off unless `ProofSolver(depth1=True)` is used (see below); and it uses the plain engine with the improved settings,
without the pair pass of Native-SCC's matched build. Repairs run only at
the root, as released. Its node counts on pigeonhole (h = 5–7: 125, 765,
5,919) equal the released Native engine's.

**Tests against brute force.** 5,000 random formulas with up to 12
variables, mixing 1-, 2- and 3-clauses, plus pigeonhole h = 2–7:

* all 5,000 random answers matched brute force and six pigeonhole answers matched preset UNSAT labels; every SAT key satisfied the formula;
* all 2,538 UNSAT proofs passed the checker;
* on SAT runs, the repair lines written before the key was found (168 PR
  lines in 78 runs) all passed, and adding them kept every formula
  satisfiable under brute force, as PR requires;
* 4 of those PR lines had a witness long enough to corrupt (one witness
  literal flipped); the checker rejected all 4. This corruption test is
  small and should be extended.

**The benchmark's UNSAT cases** (`benchmarks/data`, 1,065 cases, timeout
2 minutes for solving plus checking):

| Family | Cases | Proof verified | Timeouts | Median proof lines | Repair (PR/RAT) lines | Positive engine repair count |
|---|---:|---:|---:|---:|---:|---:|
| SATLIB (50 variables) | 1,000 | 1,000 | 0 | 31 | 763 | 199 |
| Mixed | 25 | 25 | 0 | 53 | 4 | 2 |
| Parity | 40 | 20 | 20 | 6,591 | 0 | 0 |

So every SATLIB and mixed UNSAT answer now has an independently checked
proof, including 767 PR lines (454 SATLIB cases and 3 Mixed cases), all checked as PR lines. The parity cases show the cost of
turning Gaussian elimination off: the engine needs 511 nodes with 24
variables and 8,191 with 36 (2⁹ − 1 and 2¹³ − 1), with proofs of up to
about 24,600 lines, and all 20 cases with 48 or 60 variables time out. The released engine decides them all without
search. Logging the elimination itself (VeriPB, below) is the way to keep it.

The median uses the midpoint for even samples. For provenance and the distinction between engine counters and logged lines, see the [review record](../../REVIEW-5-12.md).

### Cross-check with dpr-trim

[dpr-trim](https://github.com/marijnheule/dpr-trim) (Heule's DPR checker,
commit 2dff405, built with gcc in WSL) was run in forward mode (`-f`, every
lemma checked) on every proof: the 1,045 benchmark UNSAT cases the test
build solves (all but the 20 parity cases with 48 or 60 variables), the
2,532 UNSAT formulas of the brute-force test, and pigeonhole h = 2–7.
[`crosscheck.py`](crosscheck.py), results in
[`crosscheck-summary.md`](crosscheck-summary.md).

**All 3,583 proofs passed both checkers; there were no disagreements.**
dpr-trim reports the repair lines as PR lemmas (for example "5 PR lemmas
in core" on uuf50-010), so it checked them as redundancy steps, not as
plain clauses.

### Depth-1 checks

When the cheap repair checks fail, the engine tries `safe(…, depth 1)`: for
each clause that the repair touches, propagation alone is not enough, so it
splits on one variable *b* and needs a conflict on both sides. With
`ProofSolver(depth1=True)` each such clause is written as two RUP lemmas,
*C* ∨ *rest* ∨ *b* and *C* ∨ *rest* ∨ ¬*b* (*C* the clause being added,
*rest* the touched clause's other literals), before the PR line. The PR
check then closes that clause by propagation. The lemmas are deleted after
the repair commits, or when it fails.

Results with depth-1 checks on (`crosscheck.py --depth1`,
[`crosscheck-depth1-summary.md`](crosscheck-depth1-summary.md)):

| Family | Proofs | Verified by both | Proofs using depth-1 checks | Depth-1 checks | Their RUP lemmas |
|---|---:|---:|---:|---:|---:|
| SATLIB | 1,000 | 1,000 | 567 | 943 | 2,124 |
| Mixed | 25 | 25 | 7 | 10 | 42 |
| Pigeonhole | 6 | 6 | 2 | 4 | 8 |
| Parity (24, 36 variables) | 20 | 20 | 0 | 0 | 0 |
| Random (brute-force test) | 2,532 | 2,532 | 0 | 0 | 0 |

The brute-force test with depth-1 on (`test_proofs.py 5000 --depth1`) also
passed: every answer correct, every proof verified. Depth-1 checks pass
often on SATLIB and change the search a little: median nodes 15 → 13, total
14,300 → 13,990; 117 cases need fewer nodes and 46 more.

### Corruption test

A checker that accepted everything would also have "verified" every proof.
Paper 06 guarded against this for its repair audit with nine injected
trace faults, and Study 40B with 64 damaged certificates. Here
[`corrupt_test.py`](corrupt_test.py) tampers with the 3,563 non-parity
UNSAT proofs in six ways and runs both checkers on each tampered copy
(10,875 in all; [`corrupt-summary.md`](corrupt-summary.md)). A tampered
proof can still be valid, for example when a dropped lemma was not needed,
so acceptance alone is not an error; what matters is whether the checkers
catch the invalid ones and agree.

| Tampering | Copies | Both reject | Both accept | Only check_dpr.py accepts | Only dpr-trim accepts | dpr-trim DERIVATION |
|---|---:|---:|---:|---:|---:|---:|
| Flip one witness literal of a repair line | 382 | 370 | 12 | 0 | 0 | 0 |
| Remove a repair line's witness | 457 | 6 | 451 | 0 | 0 | 0 |
| Negate a repair line's clause | 457 | 454 | 3 | 0 | 0 | 0 |
| Drop one lemma | 3,008 | 915 | 1,891 | 0 | 104 | 98 |
| Replace one literal by another variable | 3,008 | 880 | 2,065 | 0 | 63 | 0 |
| Remove the final empty clause | 3,563 | 0 | 0 | 0 | 3,563 | 0 |

* **check_dpr.py never accepted a tampered proof that dpr-trim rejected.**
* Strict-mode differences go the other way. Relevant factors include dpr-trim's documented
  conventions, which make it more permissive but remain sound: it ignores
  deletions of one-literal clauses and of clauses that are the reason for a
  top-level assignment, it stops at the first top-level conflict (so it
  does not need the written empty clause), and when RAT fails on a clause's
  first literal it tries every other literal (dpr-trim.c, lines 924–979,
  and its "RAT check on proof pivot failed" warning). `check(…,
  drat_trim=True)` imitates these rules for comparison; it is approximate
  (53 copies accepted in compatibility mode were rejected by dpr-trim).
  With deletions removed, compatibility accepts 52. The exception is
  uuf50-0381 literal-swap. The archived 98 timing-only errors correspond
  to DERIVATION statuses on replay, which do not establish refutation.
* Both checkers accepted 451 of 457 copies after removing an entire witness.
  This result does not measure single-literal removal.

### LockLab's own constructed families

[`repo_families.py`](repo_families.py) runs two families from the papers
through the default logging build (root repairs, budget 32) and both
checkers ([`repo-families-summary.md`](repo-families-summary.md)):

| Case | Variables | Clauses | Main nodes | Proof lines | Of which PR | Both checkers |
|---|---:|---:|---:|---:|---:|---|
| Paper 08, S_k^-, k = 1, 4, 8, 15, 31 | 14 – 254 | 77 – 1,757 | 1 | 5 | 2 | verified |
| Paper 09 Study 41, pairs first | 39 | 37 | 1 | 21 | 18 | verified |
| Paper 09 Study 41, core first | 39 | 37 | 1 | 21 | 18 | verified |

* **Paper 08.** Without the switch repair the engine explores
  4·2^k + 3 nodes (131,075 at k = 15). With it, the refutation is five
  lines at every size: the switch *z* and the core repair *x*₄ (both PR
  lines), then the RUP lines ¬*x*₁, *x*₂ and the empty clause. A size-independent certificate for the
  family follows directly from Paper 08's search result, once the repairs
  are written as proof steps. (On the satisfiable S_k^+ the same two PR
  lines are written before the model is found, and both are valid.)
* **Study 41.** The 40B writer needs 1,769,471 records with the pairs
  first and 26 with the core first. The engine's own trace gives 21 lines
  in either order: 17 units *x*₁, *x*₃, …, *x*₃₃ (each occurs only
  positively, so each is a pure-literal PR line), one PR line in the core
  (*x*₃₅), then the RUP lines ¬*x*₃₆, *x*₃₇ and the empty clause. So on this formula the clause-order sensitivity is in the 40B
  writer, not in the engine's reasoning.

### Size compared with the benchmark's Glucose proofs

The benchmark already stores a Glucose RUP proof for each of its 1,025 RUP-
certified UNSAT cases. Counting added lines (deletions excluded, neither
proof trimmed):

| Family | Cases | Logged DPR proof: median / total lines | Glucose RUP proof: median / total lines | Logged proof shorter |
|---|---:|---|---|---:|
| SATLIB | 1,000 | 31 / 32,376 | 64 / 65,479 | 984 |
| Mixed | 25 | 53 / 1,399 | 72 / 2,121 | 24 |

These are lengths only. Lines differ in width and in the cost of checking
them, and the Glucose proofs were not written to be short. The point is
modest: on this benchmark, writing the engine's own reasoning, repairs
included, gives proofs no longer than a CDCL solver's.

## Discrepancy of the repair witnesses

Where a repair sits among the known results depends on its witness's
**discrepancy**, the number of variables the witness sets beyond those of
the added clause. Discrepancy 0 with only ℓ flipped is a RAT step, the
weakest rule, which has a known exponential lower bound (Buss & Thapen,
Thm 33, on the bit pigeonhole principle). PR steps of discrepancy δ can be
replaced by SPR steps at cost 2^δ (Thm 20), so small discrepancy stays
within reach of known techniques. Large discrepancy is the part that known
and claimed lower-bound methods do not cover.

[`discrepancy.py`](discrepancy.py) replays every proof to each repair line
and records the discrepancy of the witness the engine wrote, then the
smallest valid witness: RUP (no witness needed), 0, or the smallest number
of extras that still works, found by trying every subset of size up to 3.
Families: the benchmark UNSAT cases, the brute-force test formulas,
pigeonhole, and the frontier generators (random 3-SAT at four ratios,
hidden Horn, banded, sparse, and the Horn + XOR + banded mixture, 20 each),
read from the `frontier/tractable-families` branch. Repair lines count
whether or not the repair was then committed (a failed attempt's lines are
written and then deleted), and in SAT runs as well as UNSAT runs. Results:
[`discrepancy-summary.md`](discrepancy-summary.md),
[`discrepancy.csv`](discrepancy.csv).

| Family | Repair lines | Written: median / max | Smallest witness: discrepancy 0 | Discrepancy 1 | More |
|---|---:|---|---:|---:|---:|
| Benchmark SATLIB UNSAT (50 variables) | 763 | 0 / 7 | 756 | 7 | 0 |
| Benchmark mixed UNSAT | 4 | 4 / 4 | 2 | 2 | 0 |
| Brute-force test formulas (1-, 2-, 3-clauses) | 168 | 0 / 2 | 166 | 2 | 0 |
| Random 3-SAT n = 100, ratios 3.0, 3.8, 4.26, 5.0 | 65 | 0 / 0 | 65 | 0 | 0 |
| Hidden Horn n = 200 | 355 | 0 / 0 | 355 | 0 | 0 |
| Sparse 3-SAT n = 200, ratio 0.8 | 1,405 | 0 / 0 | 1,405 | 0 | 0 |
| Horn + XOR + banded mixture n = 180 | 87 | 0 / 0 | 87 | 0 | 0 |
| Banded n = 200; pigeonhole h = 2–7 | 0 | – | – | – | – |

Default build: 2,847 repair lines in 6,191 formulas, all valid, every
minimum exact. The depth-1 build gives the same picture: 3,665 lines, 3,659
with discrepancy 0 (8 of them need no witness at all), 6 with discrepancy
1, none higher.

**What this shows.** The released repairs, which run only at the root,
are RAT steps in all but 11 of 2,847 cases. This is the proof-level
counterpart of Note 10's census, in which 266 of 269 satisfiable random
64-variable formulas had a repair changing one bit. The other 11 need one extra
variable, and by Thm 20 a discrepancy-1 step costs at most a factor 2 in
SPR. The long block witnesses the engine writes (up to 7 extras) are
almost never needed. Discrepancy does not grow with the formula size: it is
0 at n = 200. So on these families the released engine's proofs lie in the
part of the landscape that known techniques already reach, and **its
repairs do not enter the open territory.** That is consistent with the
measurements of the frontier work: root repairs do not change how the
search grows.

Where large discrepancy could appear is repairs at internal search nodes,
once the path's decisions let one literal force many others. The next
section measures that.

## Repairs inside the search: the "everywhere + deep" variant

On `frontier/tractable-families` this variant of Native tries repairs at
every search node, with 4 guard readings instead of 2, the deeper check at
depth 3 instead of 1, and a budget of 32,768 checks instead of 32. It cut
pigeonhole search 8–21×. The test build now logs it:
`ProofSolver(everywhere=True, deep=True, fuel=32768)`.

* A repair at an internal node adds its clause under the current path:
  *C* = ℓ ∨ ¬guards ∨ ¬decisions. The line is deleted when that node
  closes.
* A deep check writes one RUP lemma for each closed branch of its
  case-split tree, deepest first, so each lemma is RUP when written.

**Checks.** The brute-force test (`test_proofs.py 5000 --variant`) passed:
every answer correct and all 2,538 UNSAT proofs verified, with 3,093 PR
lines inside them (the default build has none). Both checkers verified all
3,583 variant proofs, with no disagreements (`crosscheck.py --variant`,
[`crosscheck-variant-summary.md`](crosscheck-variant-summary.md)). The test
build's pigeonhole node counts, 11, 91 and 599 for h = 5–7, equal the
variant's unlogged ones.

**Discrepancy** (`discrepancy.py --builds "everywhere + deep"`,
[`discrepancy-variant-summary.md`](discrepancy-variant-summary.md)): 25,430
repair lines in 6,191 formulas, all valid.

| Family | Repair lines | Written extras: max | Smallest witness: 0 | 1–3 | More than 3 |
|---|---:|---:|---:|---:|---:|
| Benchmark SATLIB UNSAT | 12,548 | 16 | 12,514 | 33 | 1 |
| Benchmark mixed UNSAT | 481 | 8 | 477 | 4 | 0 |
| Random 3-SAT n = 100, four ratios | 5,255 | 19 | 5,223 | 31 | 1 |
| Hidden Horn n = 200 | 2,264 | 42 | 2,260 | 4 | 0 |
| Horn + XOR + banded mixture | 215 | 24 | 207 | 0 | 8 |
| Pigeonhole h = 2–7 | 3,093 | 25 | 2,627 | 328 | 138 |
| Sparse, banded, brute-force test | 1,574 | 0 | 1,574 | 0 | 0 |

("Smallest witness: 0" includes the 241 lines that need no witness at
all.)

**Exact search on pigeonhole.** For a witness with many extras,
`discrepancy.py` stops trying subsets early.
[`discrepancy_exact.py`](discrepancy_exact.py) tries every subset with no
cutoff ([`discrepancy-exact-summary.md`](discrepancy-exact-summary.md),
[`discrepancy-exact-h8-summary.md`](discrepancy-exact-h8-summary.md)):

| h | Nodes | Repair lines | Smallest sub-witness: 0 | 1 | 2 | 3 | 4 | Proven larger | Upper bound (greedy) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 5 | 11 | 39 | 37 | 0 | 0 | 2 | 0 | 0 (exact max 3) | 3 |
| 6 | 91 | 346 | 302 | 16 | 6 | 10 | 2 | 10 need ≥ 5 | 7 |
| 7 | 599 | 2,701 | 2,281 | 118 | 62 | 114 | 24 | 102 need ≥ 5 | 9 |
| 8 | 57,115 | 3,281 | 2,631 | 109 | 140 | – | – | 401 need ≥ 3 (searched to 2) | 11 |

At h = 8 the test build needs far more nodes than the variant's unlogged
run (5,095): the budget of 32,768 checks is per problem, and here it runs
out, so most of the search runs without repairs. The h = 8 lines are still
valid measurements.

These numbers are over **sub-witnesses of the witness the engine wrote**.
A different witness could flip variables of the clause itself instead, as
the known short SPR proofs of the pigeonhole principle do. So
[`spr_check.py`](spr_check.py) tried, for each line proven to need more
than 4 extras, every assignment to the clause's own variables
([`spr-check-summary.md`](spr-check-summary.md)):

| h | Lines | Clause length | SPR witness exists | No SPR witness | Not tried (clause longer than 14) |
|---:|---:|---|---:|---:|---:|
| 6 | 10 | 8–11 | 8 | 2 | 0 |
| 7 | 102 | 8–18 | 52 | 30 | 20 |

A line with no SPR witness needs discrepancy at least 1 for **any**
witness; that is the only lower bound here that does not depend on the
engine's choice.

**What this shows.**

1. **Repairs inside the search do produce genuine discrepancy.** The
   engine's pigeonhole repairs include steps that need 5 or more extra
   variables within the engine's witness. The largest such need grows with
   the number of holes: at most 3 at h = 5, then upper bounds 7, 9 and 11.
   With 32 of these steps having no SPR witness at all, the variant's
   proofs are not simply SPR proofs.
2. **But pigeonhole is the wrong family for a lower bound.** SPR⁻ already
   has polynomial-size pigeonhole proofs, and many of these steps (60 of
   the 112 checked) can be rewritten as SPR steps. Large discrepancy here
   shows the engine's reasoning goes beyond SPR step by step, not that
   pigeonhole is hard for PR⁻.
3. **On random 3-SAT, where a lower bound would matter, even the variant
   stays close to RAT.** 99.4% of its repairs there have discrepancy 0;
   one line had no witness within 3 extras in the (cut-short) search, at
   n = 100. So far there is no sign of the
   engine making large-discrepancy steps on the candidate hard family.

So the open territory is reachable by the engine's repairs (point 1), but
on the formulas that matter for the open problem it barely uses it
(point 3). The next measurement, random 3-SAT at larger *n*, follows.

### Random 3-SAT at larger *n*

[`discrepancy_scale.py`](discrepancy_scale.py) runs the everywhere + deep
variant with an unlimited check budget on 20 random 3-SAT formulas per size
at ratio 4.26, *n* = 100 to 250, with a 15-minute limit per formula
([`discrepancy-scale-summary.md`](discrepancy-scale-summary.md),
[`discrepancy-scale.csv`](discrepancy-scale.csv)):

| n | Solved (SAT / UNSAT) | Timeouts | Median nodes | Repair lines | Smallest witness: 0 extras | 1–3 | More than 3 | UNSAT proofs verified by dpr-trim |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 100 | 20 (14 / 6) | 0 | 28 | 2,089 | 99.62% | 8 | 0 | 6 of 6 |
| 125 | 20 (11 / 9) | 0 | 80 | 6,754 | 99.36% | 42 | 1 | 9 of 9 |
| 150 | 20 (10 / 10) | 0 | 158 | 16,411 | 99.57% | 71 | 0 | 10 of 10 |
| 175 | 20 (12 / 8) | 0 | 485 | 39,357 | 99.56% | 174 | 0 | 8 of 8 |
| 200 | 20 (13 / 7) | 0 | 504 | 71,819 | 99.67% | 237 | 0 | 7 of 7 |
| 225 | 17 (13 / 4) | 3 | 2,287 | 136,884 | 99.66% | 456 | 7 | 4 of 4 |
| 250 | 7 (7 / 0) | 13 | 1,729 | 52,840 | 99.60% | 208 | 1 | – |

All 326,154 repair lines were valid. 31 minima are upper bounds, because
the subset search was cut short; the lines needing more than 3 extras are
among them, so their largest values (7 at *n* = 125, 5 at 225 and 250) are
upper bounds too.

**What this shows.** The share of repairs needing no extra variable stays
flat at 99.4–99.7% from *n* = 100 to 250, while the number of repair lines
grows about 65-fold. The lines needing more than 3 extras stay rare: 9 of
326,154. So the one such line at *n* = 100 in the earlier run was not the
start of a trend: on random 3-SAT, even repairs at every node stay almost
entirely RAT-like as *n* grows. The search itself still grows quickly
(median nodes 28 → about 2,000), consistent with the earlier finding that
repairs do not change its growth. Two limits: the timeouts at *n* = 225 and
250 fall mostly on formulas the run never decided, likely UNSAT ones, so
the largest sizes under-sample UNSAT cases (none at 250); and 20 formulas
per size is a small sample.

### Random 3-XOR with Gaussian elimination off

The Podgorski preprint claims an SPR⁻ lower bound on random 3-XOR, and
PR⁻ with large discrepancy is exactly what it leaves open, so this is
where large-discrepancy repairs would matter most.
[`xor_scale.py`](xor_scale.py) generates random 3-XOR systems, keeps only
unsatisfiable ones (checked by Gaussian elimination in Python), writes
each equation as its 4 clauses, and runs both logging builds with
elimination off ([`xor-scale-summary.md`](xor-scale-summary.md): density
2, 10 systems per size, *n* = 12–48;
[`xor-scale-probe-summary.md`](xor-scale-probe-summary.md): density 1,
3 systems per size, *n* = 32–96, default build).

| Setting | Systems | Refuted | Nodes: median (max) | Proof lines: per-size medians (max) | Repair lines | Needing > 3 extras | dpr-trim |
|---|---:|---:|---:|---|---:|---:|---:|
| Density 2, *n* = 12–48, default build | 90 | 90 | 1 (7) | 5–21 (47) | 110 | 1 | 90 of 90 |
| Density 2, *n* = 12–48, everywhere + deep | 90 | 90 | 1 (1) | 5–38 (97) | 133 | 0 | 90 of 90 |
| Density 1, *n* = 32–96, default build | 9 | 9 | 15 (191) | 45–109 (765) | 7 | 0 | 9 of 9 |

**What this shows.** At sizes that can be run, random 3-XOR is **easy**
even without Gaussian elimination: almost every system is refuted at the
root by failed-literal probes and common units, in a few dozen lines (the
logging build learns no links).
At density 2, many equations share two variables, so adding two of them
gives an equivalence between two variables, which failed-literal probing
exploits. The
unsatisfiable systems at density 1 tend to contain a small contradictory
subsystem. The exponential lower bounds for resolution and the claimed
SPR⁻ bound are asymptotic, and they do not show at these sizes. So the
measurement cannot reach the regime the open problem is about, and the
engine had no reason to make large-discrepancy steps (one line in 333
needs more than 3 extras). The family that stays hard at small sizes is
Tseitin formulas on random cubic graphs, where each variable is in exactly
two equations; that measurement follows.

### Tseitin formulas on random cubic graphs

`xor_scale.py --family tseitin` builds odd-charge Tseitin formulas on random
connected simple cubic graphs (one edge variable per edge, 4 clauses per
vertex) and runs both logging builds with Gaussian elimination off: 6
graphs per size, 8–32 vertices (12–48 variables), 5 minutes per formula
([`xor-scale-tseitin-summary.md`](xor-scale-tseitin-summary.md)). These
are hard for resolution from small sizes, they are the family on which
Buss & Thapen give polynomial-size SPR⁻ refutations (Thm 4.10), and they
are the subject of the Podgorski width preprint.

| Variables | Default: nodes | Default: proof lines | Everywhere + deep: nodes | Everywhere + deep: proof lines | Its repair lines needing > 3 extras |
|---:|---:|---:|---:|---:|---:|
| 12 | 31 | 93 | 1 | 187 | 0 |
| 18 | 127 | 381 | 1 | 871 | 0 |
| 24 | 511 | 1,533 | 3 | 3,613 | 6 |
| 30 | 2,047 | 6,909 | 11 | 14,245 | 12 |
| 36 | 8,191 | 24,765 | 63 | 43,485 | 1,280 |
| 42 | 32,767 | 123,901 | 255 | 236,541 | 384 (5 of 6 refuted) |
| 48 | 131,071 | 425,997 | 767 | 691,181 | 1,024 (2 of 6 refuted) |

(Medians per size; the last column is a total.) dpr-trim verified every
proof of the 127 runs that finished; the other 5 runs, all of the variant, timed out.

**Large-witness steps without SPR witnesses.**
[`tseitin_spr.py`](tseitin_spr.py) took the variant's repair lines whose
smallest sub-witness needs more than 3 extras (all 88 lines at 24–33
variables, the first 300 at 36) and tried every assignment to the
clause's own variables as a witness
([`tseitin-spr-summary.md`](tseitin-spr-summary.md)):

| Variables | Lines tested | Clause length | SPR witness found | No SPR witness |
|---:|---:|---|---:|---:|
| 24 | 6 | 2 | 0 | 6 |
| 27 | 22 | 3 | 0 | 22 |
| 30 | 12 | 3 | 0 | 12 |
| 33 | 48 | 5 | 0 | 48 |
| 36 | 300 | 6–10 | 156 | 144 |

So 232 of these 388 steps are genuine PR steps: no witness on the
clause's own variables works, so any witness needs at least one extra
variable, and the engine's needs 4–11 (upper bounds). A scratch check of
the 88 such steps at 24–33 variables then asked whether they are
redundant for the **Tseitin formula itself**, without the proof's earlier
lines. None is: none is RUP, none is PR with the engine's witness, and
none has an SPR witness. They are PR only relative to the lemmas and
path clauses written before them.

**What this shows.**

1. **The default build's search is exactly 2^(*n*/3+1) − 1 nodes**, the
   textbook exponential behaviour of DPLL on Tseitin formulas. It makes no
   repairs.
2. **Repairs at every node cut the search 50–170-fold but not the proof.**
   The variant's proofs are longer than the default build's and roughly
   double with every 3 variables, like the default's. The deep checks
   write a RUP lemma for every closed branch, so the work moves from
   search nodes into proof lines (compare Paper 06 and Note 33: search
   size and proof size are different measures). Buss & Thapen's
   polynomial SPR⁻ refutations exist for this family, so the engine's PR
   proofs are far from optimal here.
3. **The engine does make PR steps that SPR cannot make, on the family
   central to the SPR⁻ lower-bound work.** That is new compared with
   pigeonhole, where the corresponding SPR⁻ proofs are well known. But
   the steps are redundant only in the context of the engine's own
   lemmas, not for the input formula, so they do not bear on the
   preprint's statement that narrow non-RUP clauses have no SPR witness
   for the Tseitin formula itself. Also, random cubic graphs with 16–24
   vertices have small girth, while the preprint's results need large
   girth.

**Trimmed to their core.** The proofs above count every lemma the search
writes. [`tseitin_trim.py`](tseitin_trim.py) runs dpr-trim in backward
mode with `-l`, which keeps only the lemmas the refutation uses, checks
the trimmed proof again with both checkers, and measures it
([`tseitin-trim-summary.md`](tseitin-trim-summary.md); 6 graphs per size,
both builds, 12–36 variables; line counts are added lemmas, deletions
excluded):

| Variables | Default: core lines (share kept) | Everywhere + deep: full → core lines (share kept) | Core PR lines still needing a witness | Core lines needing > 3 extras | of which no SPR witness |
|---:|---|---|---:|---:|---:|
| 12 | 43 (92%) | 94 → 68 (74%) | 22 | 0 | 0 |
| 18 | 185 (97%) | 436 → 262 (58%) | 20 | 0 | 0 |
| 24 | 759 (97%) | 1,807 → 886 (50%) | 89 | 6 | 6 |
| 30 | 3,273 (93%) | 7,123 → 3,530 (52%) | 346 | 3 | 3 |
| 33 | 6,132 (96%) | 14,119 → 6,614 (46%) | 268 | 17 | 17 |
| 36 | 12,333 (98%) | 21,743 → 11,326 (49%) | 2,150 | 1,235 | 965 |

(Medians per size for lines; totals over the 6 graphs for the last three
columns.) All 108 trimmed proofs passed both checkers.

**What trimming shows.**

1. **Half of the variant's lemmas are unused.** Trimming keeps 46–58% of
   its lines, against 92–99% for the default build: most deep-check
   lemmas never contribute to the refutation.
2. **Trimmed, the variant's proofs are the same size as plain search's.**
   At 33 variables 6,614 lines against 6,132; at 36, 11,326 against
   12,333. Both roughly double with every 3 variables. So on Tseitin
   formulas, repairs at every node shrink the search tree but not the
   proof, and the engine's proofs stay exponential although polynomial
   SPR⁻ proofs exist (Buss & Thapen, Thm 4.10).
3. **The genuine PR steps are part of the core.** At 36 variables 1,235
   core lines need more than 3 extras and 965 of them have no SPR
   witness, so the refutation really depends on PR steps that SPR cannot
   make (relative to the proof's own earlier lemmas, as above).

So the engine's PR reasoning is real, used, and checkable on this family,
but its search order does not find the short proofs that exist: Buss &
Thapen's short SPR proofs flip every edge around a cycle at once, a
global move that a repair committing one literal at a time does not
propose. This is a statement about the engine, not about PR⁻. A natural
engine experiment is a cycle-flip repair for parity constraints, the
parity analogue of the pigeon-swap symmetry repair on
`frontier/tractable-families`.

**A cycle-flip repair.** [`cycle_flip.py`](cycle_flip.py) prototypes
that move as a standalone proof generator (in Python, not in the C++
engine). Flipping every edge around a cycle keeps every vertex parity,
so a model with an edge set to 1 can be repaired by flipping a cycle
through it: the edge can be committed to 0. In engine terms this is a
group flip whose toggle set is a cycle. The prover peels degree-1
vertices by unit propagation, picks a shortest cycle (counting paths
through degree-2 vertices as one edge), and logs the flip as in Buss &
Thapen's Theorem 4.10: one SPR line per consistent assignment of the
cycle (2^(m−1) for a cycle of *m* paths), then RUP shortenings and
resolvents down to the unit. It uses no new variables and deletes only
its own intermediate lemmas. Same graphs and seeds as above
([`cycle-flip-summary.md`](cycle-flip-summary.md); medians of 6 graphs;
added lines):

| Vertices | Variables | Cycle-flip proof lines | of which SPR | Cycle flips | Longest cycle (paths / edges) | Default build lines (from above) |
|---:|---:|---:|---:|---:|---|---:|
| 8 | 12 | 42 | 8 | 5 | 4 / 7 | 47 |
| 16 | 24 | 106 | 26 | 9 | 4 / 13 | 759 |
| 24 | 36 | 220 | 66 | 13 | 5 / 19 | 12,383 |
| 32 | 48 | 408 | 130 | 17 | 6 / 20 | ~426,000 (full proof) |
| 64 | 96 | 1,310 | 456 | 33 | 6 / 38 | – |
| 96 | 144 | 3,164 | 1,084 | 49 | 7 / 45 | – |
| 128 | 192 | 6,234 | 2,128 | 65 | 7 / 75 | – |

All 96 proofs, 8 to 128 vertices, passed both checkers, and each took
under 0.2 seconds to generate. The number of flips is always
*N*/2 + 1, the number of independent cycles of a cubic graph. Proof size
grows polynomially: doubling the graph from 64 to 128 vertices roughly
quintuples the proof, while the search-based proofs grow by a factor of
about 2 for every 2 vertices. At 36 variables the cycle-flip proof is 56
times shorter than the default build's; at 48 variables, about 1,000
times shorter.

**What this shows.** The engine's repair framework can produce the short
proofs that its current search misses, once the repair proposes the
right move. The check side is already there: a cycle flip changes only
satisfied clauses into satisfied clauses, which is what the Native
engine's group-flip check verifies. What is missing in the engine is
the proposal: finding a short cycle in the parity structure it already
extracts for Gaussian elimination. This is the parity counterpart of the
pigeon-swap result on `frontier/tractable-families`. It is not a new
proof-complexity result: polynomial SPR proofs of Tseitin formulas are
Buss & Thapen's theorem, and this is a working implementation of it,
checked end to end. Moving it into `locklab.cpp` is the next engine
step.

## Paper 04's family: one-step PR certificates of a first move

Paper 04 samples a strict 3-CNF on *n* variables with 36*n* rows, whose
only model (with high probability) is all ones, and proves that every
valid first substitution of 1 to ⌊*n*/8⌋ variables needs 2^Ω(*n*)
resolution lines. It also notes that a PR witness equal to the whole model
makes the PR check vacuous. So the natural question is whether the first
move *x*ᵢ := 1, the unit clause (*x*ᵢ), has a PR certificate whose witness
sets **few** variables besides *x*ᵢ.

[`paper04_pr.py`](paper04_pr.py) answers this exactly for one PR step. With
α = {*x*ᵢ = 0}, a clause that the witness touches without satisfying must
have its remaining literals RUP from *F* ∧ α. If that fails, it fails for
every larger witness that does not satisfy the clause: the remainder only
shrinks, and RUP is preserved by adding literals. So any valid witness
must set one of that clause's remaining literals true, and a search that
branches on those literals (at most two per clause), with iterative
deepening, finds the minimum. Every witness found passes check_dpr.py's PR
check. On 72 first moves at *n* = 20–40, brute-force enumeration of all
witnesses with at most 2 extras agreed with the search in every case.

The test also has the default logging build refute *F* ∧ ¬*x*ᵢ, which gives
a full DPR proof of *x*ᵢ. Rows were not deleted on short cycles; instead,
uniqueness was checked directly: every *F* ∧ ¬*x*ᵢ tried was refuted.
Results ([`paper04-pr-summary.md`](paper04-pr-summary.md), 3 formulas per
size, 8 first moves each; [`paper04-pr-bigcap-summary.md`](paper04-pr-bigcap-summary.md),
cap raised to 120 extras):

| n | Clauses | Smallest one-step witness: extras (median; range) | As a share of the other variables | Logged DPR proof of *x*ᵢ: lines (median; max) | Both checkers |
|---:|---:|---|---:|---|---:|
| 20 | 668 | 0; 0–1 | – | 2; 2 | 24 of 24 |
| 30 | 1,031 | 0; 0–12 | – | 2; 3 | 24 of 24 |
| 40 | 1,412 | 1; 0–18, one over 24 | – | 2; 3 | 24 of 24 |
| 60 | 2,142 | 20 of 24 over 24; exact on 4: 34–47 | 58–80% | 2; 3 | 24 of 24 |
| 80 | 2,869 | all over 24; exact on 4: 58–65 | 73–82% | 2.5; 3 | 24 of 24 |
| 120 | 4,313 | all over 24; exact on 4: 101–114 | 85–96% | 3; 4 | 24 of 24 |
| 160, 240 | 5,753, 8,634 | all over 24 | – | 3–4; 10 | 48 of 48 |

**What this shows.**

1. **A single PR step needs nearly the whole model.** From *n* = 60 on,
   the smallest witness for a first move sets most of the variables. At
   *n* = 120 it sets 85–96% of them, all to their model value 1, and the
   share grows with *n*. This is the PR-step analogue of Paper 04's
   theorem, measured exactly at these sizes, and it confirms Paper 04's
   remark: in one step, PR helps only through a witness close to the full
   model, the case where the check says little. By Buss & Thapen Thm 20,
   rewriting such a step in SPR could cost up to 2^(discrepancy).
2. **But at these sizes the family is easy with lemmas.** The engine
   proves every *x*ᵢ in 2–10 lines, nearly all RUP units from failed
   literals (for example `236 0`, `122 0`, `96 0`, then the empty clause),
   with 1–3 search nodes. Paper 04's bound is asymptotic (its δ = 2⁻⁵⁶),
   and with 36 clauses per variable, propagation is very strong at
   *n* ≤ 240. So a short resolution proof exists here, and the large
   one-step discrepancy reflects what a single PR step can do, not the
   difficulty of certifying the move.
3. **What this leaves open.** The question that matters for PR⁻ is
   whether a proof with lemmas and small-discrepancy PR steps can certify
   a first move once *n* is large enough for Paper 04's resolution bound
   to apply. That regime cannot be reached by computation. It needs an
   argument. The measurement suggests a concrete, possibly provable
   statement: **on this family, any single PR step adding (*x*ᵢ) needs
   discrepancy Ω(*n*)**. A draft proof is in
   [`one-step-bound.md`](one-step-bound.md): from Paper 04's Theorem 1
   properties, every PR witness for (*x*ᵢ) is an all-ones autarky with
   more than ⌊*n*/8⌋ variables, so (*x*ᵢ) is neither RAT nor SPR. With
   high probability the bound is exact: the only witness is the full
   model, of discrepancy *n* − 1 (Theorem 2 and Lemma 6). On an
   unsatisfiable variant, *F* plus one all-negative row, no unit clause
   is PR at all (Theorem 3). These are statements about one step, not
   proof-size lower bounds, and they apply only where Paper 04's
   properties hold, which is far beyond the sizes that can be sampled. Two other natural extensions are substitution
   moves (*x*ᵢ ↦ ±*x*ⱼ, which are SR steps) and sparser variants of the
   family, on which propagation is weaker at feasible sizes.

## What proof logging still needs

1. **Gaussian elimination.** The engine's propagation (`extend`) includes
   GF(2) elimination over the extracted equations. Units it derives that way
   are usually not RUP consequences of the clauses. Writing XOR reasoning
   in clausal proofs can blow up exponentially in the length of the
   intermediate equations. Known remedies are BDD-based DRAT for XOR
   (Philipp & Rebola-Pardo 2016) and pseudo-Boolean proofs (Gocht &
   Nordström 2021), which are polynomial. **Recommendation: target the
   VeriPB format.** It has RUP-style reasoning, cutting planes for parity,
   and a redundance rule with substitution witnesses, which covers PR, SR
   and symmetry. The alternative is a proof mode that turns elimination off
   inside repair checks and logs DPR proofs for `dpr-trim`.
2. **A proof-logging build.** A first version exists (above), with its
   own checker, cross-checked with dpr-trim, and logs depth-1 checks
   optionally. Still to do: log group flips (SR) and the symmetry repair,
   and run it on the frontier benchmark's UNSAT formulas.
3. **Order of steps.** Each redundancy step is checked against everything
   added before it, so lemmas must be emitted before the step that uses
   them, and sibling-subtree lemmas deleted when their subtree closes.

## The proof system LR, and the open questions

Define **LR** as the proof system whose lines are clauses, added by:

* RUP;
* the repair rules above: single (RAT), block overwrite (PR with
  witness "ℓ plus its propagation"), group flip (SR with a negation
  witness), guards (case splits over these), each with checks of bounded
  depth;
* optionally, symmetry repair (SR with a symmetry witness), giving LR+sym.

From the mapping, LR is a fragment of SR⁻, and LR without group flip and
symmetry is a fragment of PR⁻: no rule introduces a new variable. Questions:

1. **Root-only repairs: resolution plus redundant units.** The released
   engines add only unit clauses by repair, then search. Call this
   *Res + LR-units*. Two cases differ sharply.
   * *Small discrepancy.* Measured (see "Discrepancy of the repair
     witnesses"): on every family tried, the released repairs are RAT
     steps except for 11 of 2,847 with discrepancy 1. Proving that
     **Res + RAT/SPR units still needs exponential size on random 3-CNF**
     looks reachable with known methods: the width arguments behind Buss &
     Thapen's RAT⁻ bound and the simulation idea in the Podgorski preprint
     both replace a redundancy step whose witness flips few variables by a
     short resolution derivation. This would be a solid result explaining
     why the released repairs cannot change the exponential growth, but
     not a breakthrough. It is not in the outside sources read; a wider
     search is still needed. LockLab's own results come close from two
     sides. Note 12 proves that *justifying* one such RAT-like step with
     unit propagation and splits needs linear depth and exponentially many
     leaves on an expander family. Paper 04 proves that every small first
     substitution on its family needs exponential resolution. Neither
     bounds a proof that may add the redundant units freely, which is the
     question here.
   * *Large discrepancy.* Once binary clauses exist (learned links, the
     pair pass, repairs at internal nodes), the block witness "ℓ plus its
     propagation" can assign many variables. **PR⁻ with large discrepancy
     is exactly what the known and claimed lower-bound techniques leave
     out.** Lower bounds here, even for this restricted kind of witness,
     would be new. Large discrepancy is also what lets PR escape Paper 04's
     resolution bound. On a satisfiable family a whole model is a valid
     witness (Paper 04, "What a different certificate could do"; Note 47's family solves with all ones). So a
     useful lower bound has to restrict the witness, by discrepancy or by
     LR's "ℓ plus its propagation" form, or work on unsatisfiable
     formulas, as Note 17's UNSAT extension does for resolution.
2. **Where LR sits.** Does LR (repairs at every node) simulate RAT⁻ or
   SPR⁻? Is it strictly weaker than PR⁻? The block witness can change
   variables outside α, so LR is not obviously inside SPR (the PR fragment
   whose witness only flips variables of α).
3. **Which hard families LR solves.** Note that the engine's Gaussian
   elimination puts it outside these systems: by the XOR note on
   `proof/xor-zero-nodes`, Native decides every complete random 3-XOR
   formula without search, while the Podgorski preprint claims SPR⁻ needs
   exponential size on them. (That is expected, since Gaussian elimination
   is a different kind of reasoning, not a stronger redundancy rule.) The
   interesting measurements are for LR without algebra. This can be
   measured now:
   pigeonhole (done: plain repairs no, symmetry yes), ordering principles,
   clique-coloring, Tseitin formulas (Gaussian elimination makes them easy
   for the engine, so the interesting case is LR without algebra), and
   random 3-SAT. Each result is a data point on question 2.
4. **Lower bounds for PR⁻ and SR⁻.** The general open problems. The
   symmetry repair is an SR step, so it sits in the least understood
   system. Answers to questions 1–3 for LR fragments are natural steps
   toward them.

## Suggested next steps

0. **Use LockLab's own hard families as the test bed.** They were built
   to make certifying a safe step expensive in weaker systems, which is
   exactly the question one level up:
   * Paper 04 / Note 17's family (unique model, every small first
     substitution exponential in resolution). *Measured* (see "Paper 04's
     family"): one PR step needs a witness covering most of the model,
     while at feasible sizes a few RUP lemmas suffice. The one-step bound
     in `one-step-bound.md`, pending review, is now exact (discrepancy
     *n* − 1 with high probability), and on an unsatisfiable variant no
     unit clause is PR. Next: extend that to clauses of width 2–3 and to
     SR substitution moves, then check Podgorski's conditions (U) and (W).
   * Note 12's expander parity family: Note 12's tree-like bound is
     Θ(n) depth for the RAT-like step. How long are the logged proofs
     with algebra off? This tests what LR finds, not a PR⁻ lower bound:
     the family is Tseitin-like, and SPR⁻ already has polynomial-size
     Tseitin refutations (Buss & Thapen 2021, Sec. 4).
   * Note 09's 5k+1-variable family: SR with copies settles the switch in
     one step. Does it have polynomial-size PR⁻ proofs? A gap there would
     be a concrete PR⁻/SR⁻ data point on LockLab's own construction. Check
     the literature on PR versus SR separations first.
   * Study 40B: emit its proofs as DPR or VeriPB too, so that both writers
     can be checked by the same external tools.
1. Search wider for "redundant units then resolution" and random 3-CNF
   before working on question 1; read the Podgorski preprint in full and
   watch for its review.
2. *Done* (see "Proof-logging test build" and "Discrepancy of the repair
   witnesses"): DPR proofs for single, block and guarded repairs and
   depth-1 checks, cross-checked with dpr-trim and tested by corruption;
   the released repairs measured as RAT steps with discrepancy at most 1;
   the "everywhere + deep" variant logged, checked and measured (see
   "Repairs inside the search"). Random 3-SAT up to n = 250 measured
   (still 99.4–99.7% at no extra variables). Next: random 3-XOR with Gaussian elimination off.
3. Add guards, group flip and symmetry; move to VeriPB once Gaussian
   elimination is included.
4. Run the LR-without-algebra engine on the families in question 3 and
   tabulate proof sizes.

## Sources

LockLab (this repository; all working drafts pending independent review):
Paper 03 ("When one side of a decision is enough" and "Interpretation and
reproducibility"); Paper 04 (Theorem 1 and its two comparison sections);
Paper 06 §§1–15, 20–22; Paper 07 (repair sections and Lemma 8); Paper 08; Paper 09 with Studies 40, 40A, 40B
and 41; Notes 06, 08, 09, 10, 11, 12, 17, 26, 33 and 47; the Originality
Shortlist; `benchmarks/README.md` (certificates).

Outside sources:

* S. Buss, N. Thapen. DRAT and propagation redundancy proofs without new
  variables. *Logical Methods in Computer Science* 17(2):12, 2021.
  [arXiv:1909.00520](https://arxiv.org/abs/1909.00520)
* M. Heule, B. Kiesl, A. Biere. Strong extension-free proof systems.
  *Journal of Automated Reasoning* 64:533–554, 2020 (CADE 2017).
  [PMC7089731](https://pmc.ncbi.nlm.nih.gov/articles/PMC7089731/)
* E. Yolcu, M. Heule. Exponential separations using guarded extension
  variables. [arXiv:2211.12456](https://arxiv.org/abs/2211.12456), 2022/23.
* N. Podgorski. Exponential lower bounds for subset propagation redundancy
  without new variables. Zenodo preprint, 8 December 2026, not peer
  reviewed. [doi:10.5281/zenodo.24883938](https://doi.org/10.5281/zenodo.24883938)
* L. A. Kołodziejczyk, N. Thapen. The strength of the dominance rule.
  *SAT 2024*. [arXiv:2406.13657](https://arxiv.org/abs/2406.13657)
* Also cited: Järvisalo, Heule & Biere 2012 (RAT); Kiesl, Rebola-Pardo &
  Heule 2018 (DRAT⁻ and DBC⁻); Philipp & Rebola-Pardo 2016 and Gocht &
  Nordström 2021 (XOR proof logging); Bogaerts, Gocht, McCreesh &
  Nordström 2022 (dominance); not re-read for this draft.
