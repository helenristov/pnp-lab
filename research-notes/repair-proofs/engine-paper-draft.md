# Checkable certificates for a repair-based SAT engine: proof logging LockLab in DPR

> **Superseded.** This is the earlier Markdown draft. The current version is [Working paper 11](../../research-papers/11/) ([PDF](../../research-papers/11/LockLab-11-Checkable-Certificates.pdf)).

*Working draft, 28 December 2026. For a SAT-conference tool or
experimental paper. Not reviewed. Every number below comes from the
result files in this folder, which are named next to it. Author list to
be decided.*

## Abstract

LockLab's engine commits a value before splitting whenever it can show
that any solution can be repaired to one with that value. Its earlier
papers gave the repair semantics and a Coq model, but no certificate in
a standard format, so an UNSAT answer could not be checked by tools
outside LockLab. We describe a **proof-logging build of the existing
engine** that writes every UNSAT answer as a DPR proof, and we check those
proofs with two independent checkers:

* a new stand-alone checker, `check_dpr.py`;
* Heule's dpr-trim.

Each repair becomes one propagation-redundant (PR) line. All other
reasoning becomes unit-propagation (RUP) lines. Results:

* **Benchmark.** All 1,025 SATLIB and mixed UNSAT cases of LockLab's
  benchmark now have independently checked proofs, including 767 repair
  steps. On those cases the proofs are no longer than the benchmark's
  stored Glucose proofs.
* **Genuine PR steps.** A variant that repairs inside the search produces
  PR steps that no SPR witness can replace. Few solvers make such steps
  automatically.
* **Costs and fixes.** We report the cost of switching off Gaussian
  elimination to stay within DPR. We also report a stand-alone
  cycle-flip prototype that gives checked polynomial-size proofs where
  the logged engine's are exponential.

## 1. What is new, and what was already there

This section is part of the paper, not only a note for co-authors.
Reviewers will ask, and the answer should be plain.

**Already there, from LockLab's own work:**

* **The engine.** It is the released Native engine,
  [`solvers/engine/solver/locklab.cpp`](../../solvers/engine/solver/locklab.cpp).
  Its search, propagation, repairs and heuristics are LockLab's.
* **The repair semantics.** Safe commitment, the failure-preimage clause
  test, one-sided refutation and guarded commitment are from Papers 03
  and 07, with a Coq model in `LockLabRepair`.
* **A replay certificate.** Paper 09, Study 40B, replays fallback UNSAT
  answers in a LockLab-specific JSON format with its own verifier. It did
  not show that the C++ engine itself took those steps.

**New in this work:**

* **The mapping** from each engine step to a standard proof rule (§3).
* **A proof-logging build** of that same engine.
  [`logging_build.py`](logging_build.py) builds a patched copy of the
  released source and leaves the released source unchanged. The patch
  adds logging calls at each step, so the engine writes its own proof as
  it searches.
* **An independent checker**, [`check_dpr.py`](check_dpr.py), which
  imports nothing from the solvers, and a cross-check against dpr-trim.
* **The measurements** in §5.
* **A stand-alone prototype**, [`cycle_flip.py`](cycle_flip.py), for
  Tseitin formulas (§5.6). It is a separate Python program, not part of
  the engine, and not a new solver.

**How the logging build differs from the released engine.** It is not
the engine unchanged. To keep every step inside DPR, it differs in four
ways:

1. **Gaussian elimination is off.** Extracted equations are dropped and
   no links are learned. Parity reasoning is not unit propagation, and
   DPR cannot express it.
2. **Group flips are off.** They are SR steps, not PR steps.
3. **Depth-1 repair checks are off by default.** When switched on, each
   is logged as two RUP lemmas before its PR line.
4. **It is built from the plain engine with the improved settings**,
   without the pair pass of Native-SCC's matched build.

On pigeonhole formulas its node counts equal the released engine's
(*h* = 5–7: 125, 765 and 5,919). On parity formulas it is far slower,
because Gaussian elimination is off (§5.1).

## 2. Background

* **DPR proofs.** A DPR proof adds and deletes clauses. Each added clause
  must be RUP, or PR with a stated witness. PR (Heule, Kiesl and Biere)
  generalizes RAT and blocked clauses.
* **Discrepancy.** We use Buss and Thapen's term: the number of variables
  a witness assigns outside its clause. SPR is the case of discrepancy 0.
* **Checking.** dpr-trim checks DPR proofs. Our `check_dpr.py` is a
  second, independent implementation, strict about deletions and about
  the final empty clause.

## 3. From engine steps to proof lines

The mapping is set out with source line references in
[`NOTES.md`](NOTES.md), sections "How the engine commits a repair" and
"The mapping".

| Engine step | Proof line |
|---|---|
| Failed probe, common unit, extracted binary clause, closed search node | RUP |
| Single repair | PR with witness {ℓ} (a RAT line) |
| Block overwrite | PR with witness ℓ plus what the repaired state newly forces |
| Guarded repair | one PR line per guard case, then a RUP line |
| Depth-1 check | two RUP lemmas, the two sides of the split |
| Group flip | SR, not logged in this build |
| Gaussian elimination | not expressible in DPR; off in this build |

**The everywhere + deep variant.** Repairs can also be made inside the
search, as in the variant on `frontier/tractable-families`. There a repair
at an internal node adds the clause ℓ ∨ ¬guards ∨ ¬decisions, which is
deleted when the node closes.

## 4. Checking

Every proof is checked by `check_dpr.py`. Unless noted, it is also
checked by dpr-trim in forward mode (`-f -w`).

## 5. Results

### 5.1 Correctness and coverage

* **Brute-force test**
  ([`test_proofs.py`](test_proofs.py)). 5,000 random formulas with up to
  12 variables, plus pigeonhole *h* = 2–7:
  * every answer matched brute force;
  * all 2,538 UNSAT proofs passed;
  * on SAT runs, all 168 repair lines written before the solution was
    found passed, and adding them kept each formula satisfiable, as PR
    requires.
* **Benchmark UNSAT cases**
  ([`proofs-summary.md`](proofs-summary.md)), 2-minute limit for solving
  plus checking:

| Family | Cases | Verified | Timeouts | Median lines | Repair (PR) lines |
|---|---:|---:|---:|---:|---:|
| SATLIB, 50 variables | 1,000 | 1,000 | 0 | 31 | 763 |
| Mixed | 25 | 25 | 0 | 53 | 4 |
| Parity | 40 | 20 | 20 | 12,287 | 0 |

  The parity timeouts are the cost of switching Gaussian elimination
  off. The released engine decides all 40 without search. The logging
  build needs 2⁹ − 1 nodes at 24 variables and 2¹³ − 1 at 36, and times
  out at 48 and 60.

### 5.2 Agreement between the two checkers

* **Valid proofs**
  ([`crosscheck-summary.md`](crosscheck-summary.md),
  [`crosscheck-variant-summary.md`](crosscheck-variant-summary.md)).
  Both checkers verified every proof:
  * 3,583 from the default build;
  * 3,583 from the everywhere + deep build.

  There were no disagreements.
* **Corrupted proofs** ([`corrupt-summary.md`](corrupt-summary.md)).
  We damaged 3,563 proofs in six ways and checked every copy with both
  checkers.
  * `check_dpr.py` never accepted a copy that dpr-trim rejected.
  * Every disagreement went the other way: dpr-trim accepted copies that
    `check_dpr.py` rejected.
  * Those cases come from dpr-trim's documented conventions. It ignores
    deletions of unit and reason clauses, stops at the first top-level
    conflict, and tries RAT on every literal.
  * With `check_dpr.py` set to follow the same conventions, 53
    disagreements remain. None of them is an unsound acceptance: in every
    one, removing all deletions gives a proof that `check_dpr.py` also
    accepts.
* **A caveat on the corruption test.** Dropping a witness literal usually
  leaves a valid witness: both checkers accepted 451 of 457 such copies.
  This shows how much slack the engine's witnesses have, not a gap in
  checking.

### 5.3 Proof size

The benchmark stores a Glucose RUP proof for each of its 1,025
RUP-certified UNSAT cases. Counting added lines, with neither proof
trimmed:

| Family | Logged DPR: median / total | Glucose RUP: median / total | Logged proof shorter |
|---|---|---|---:|
| SATLIB | 31 / 32,376 | 64 / 65,479 | 984 of 1,000 |
| Mixed | 53 / 1,399 | 72 / 2,121 | 24 of 25 |

These compare line counts only. Lines differ in width and in checking
cost.

### 5.4 How much the repairs use PR

**Default build** ([`discrepancy-summary.md`](discrepancy-summary.md)).
We searched for the smallest valid witness of each of the 2,847 repair
lines; all of them were valid.

* Almost all need no extra variables.
* A few SATLIB, mixed and test-formula lines need one extra.

**Everywhere + deep** (NOTES.md, "Repairs inside the search"). On
pigeonhole, repairs inside the search need real discrepancy.

* **Exact search** ([`discrepancy-exact-summary.md`](discrepancy-exact-summary.md))
  over subsets of the engine's witness finds steps that need 5 or more
  extras: 10 at *h* = 6 and 102 at *h* = 7.
* **SPR witnesses** ([`spr-check-summary.md`](spr-check-summary.md)). For
  those steps we tried every witness on the clause's own variables.
  * At *h* = 6, 2 lines have no SPR witness; at *h* = 7, 30 do.
  * Those 32 lines need discrepancy at least 1 for *any* witness. That is
    the one lower bound here that does not depend on the engine's choice.
* **Search size.** The variant also cuts pigeonhole search 8–21×.

### 5.5 Parity families with Gaussian elimination off

**Random 3-XOR** ([`xor-scale-summary.md`](xor-scale-summary.md)). At
density 2 the engine refutes systems with up to 48 variables at the root,
in about 20 lines.

**Tseitin formulas** on random cubic graphs
([`xor-scale-tseitin-summary.md`](xor-scale-tseitin-summary.md),
[`tseitin-trim-summary.md`](tseitin-trim-summary.md)) are the hard case.

* **Default build.** Node counts are 2^(*k*) − 1 at each size, for example
  8,191 at 36 variables and 131,071 at 48.
* **Everywhere + deep build.** It needs far fewer nodes, for example 63 at
  36 variables, but its proofs are longer. Trimming to the core keeps
  46–58% of lines from 15 variables up.
* **Steps outside SPR.** At 36 variables, 965 core lines in the
  everywhere + deep proofs have no SPR witness.

### 5.6 A stand-alone cycle-flip prototype for Tseitin

Buss and Thapen give polynomial SPR⁻ refutations of Tseitin formulas by
flipping cycles. [`cycle_flip.py`](cycle_flip.py) is a separate Python
prover, not part of the engine, that writes such proofs. Its results are
in [`cycle-flip-summary.md`](cycle-flip-summary.md).

* **Same formulas.** It uses the same graphs and seeds as §5.5, checked
  against the engine's generator (0 mismatches on 30 graphs).
* **All proofs verified.** All 96 proofs passed both checkers.
* **Size.** Proofs grow polynomially: medians of 42 lines at 12
  variables, 220 at 36 and 6,234 at 192. The default build's median
  *added* lines are 12,383 at 36 variables, a different count from the
  table in §5.5.

Moving this repair into the engine is the natural next engineering step.
We have not started it.

## 6. Limitations

* **Gaussian elimination is off.** Logging it needs a format beyond DPR,
  such as VeriPB, which we have not tried. Until then, parity formulas
  cost the logged engine exponential search where the released engine
  needs none.
* **Group flips (SR) are not logged.**
* **Only the logging build is checked.** The released engine's own runs
  are not certified. The logging build's answers matched brute force on
  every test formula, and its node counts equal the released engine's on
  pigeonhole. Node counts have not been compared on other families.
* **The checker is Python.** `check_dpr.py` is slow on large proofs.
  dpr-trim is the fast check.
* **Small sizes.** The benchmark's instances are small (50–60 variables),
  and the scaling studies stop at 36–192 variables.

## 7. Related work (to expand)

* **Rules and systems.** Heule, Kiesl and Biere introduced PR and SPR;
  Buss and Thapen analysed the systems without new variables.
* **Tools.** dpr-trim checks DPR proofs. SaDiCaL and PReLearn are solvers
  that generate PR clauses (citations to check).
* **LockLab's own work.** Papers 03, 07 and 09 (Study 40B) supply the
  semantics, the Coq model and the replay certificate.
* **Parity.** VeriPB-style proofs are the route for Gaussian elimination.

## 8. Conclusion

A repair-based engine can produce standard, independently checkable
proofs with modest changes. Its repairs map onto PR steps, some with real
discrepancy. Its proofs on the benchmark are as short as a CDCL solver's.
The main gap is parity reasoning, which needs a stronger format or a
cycle-flip repair built into the engine.

## Reproducing

Run under Linux or WSL with g++.

* Proofs: `test_proofs.py`, `bench_proofs.py`
* Checker agreement: `crosscheck.py`, `crosscheck.py --variant`,
  `corrupt_test.py`
* Discrepancy: `discrepancy.py`, `discrepancy_exact.py`, `spr_check.py`
* Parity families: `xor_scale.py`, `tseitin_trim.py`
* Cycle-flip prototype: `cycle_flip.py`

dpr-trim is built from https://github.com/marijnheule/dpr-trim.
