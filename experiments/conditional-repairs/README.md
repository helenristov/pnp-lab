# One safe turn

[Note 08 PDF](../../research-notes/LockLab-Note-08.pdf) · [Research report](../../README.md) · [Previous study](../proof-gaps/) · [Saved results](final/)

This study asks whether the settings of a few other dials can tell us which bits to flip to keep a solution. We establish exact minimums for one restricted repair rule on two constructed locks. We also test a separate improvement to the solver. P versus NP remains open.

## First two minutes

From the repository root, run `python demo.py 8` for the main examples and `python experiments/conditional-repairs/check.py` for a quick audit. To work through the individual scripts, first change into this study’s directory. Use Python 3.12 with assertions enabled. On Windows, `py -3.12` also works.

```sh
cd experiments/conditional-repairs
```

Run all commands below from this directory.

```sh
python demo.py
python verify27.py
python validate.py --repo ../..
python audit_masks.py
```

* **demo.py** starts with two five-dial examples. It then discovers a safe turn on the 18-dial lock from the clauses. It enumerates keys only after the turn to check the result. The expected counts are 92 original keys and 60 survivors. It also counts keys for the 27-dial example using the grid structure.
* **verify27.py** checks a supplied three-dial reading table by contradiction, directly on the 81 clauses. It needs no solution list. It also rejects a deliberately damaged table.
* **validate.py** independently checks the new 100 cases and the structured witnesses. Passing `--repo ../..` includes the earlier cases. It verifies each key on the original clauses and checks the claimed impossibilities by a separate complete search.
* **audit_masks.py** exhaustively checks the small guard sets. Every signed target and every choice of zero, one or two other dials fails on the 27-dial example. The exact audit uses the solution set. The verifier does not.
* **grids.py** is an additional diagnostic for local truth tables and parity equations. Its weaker, purely local filter misses the repair for the 92-key lock. The clause-level proof in **flips.py** detects it.

For the full discovery audit, compile the two independent C++ implementations below. The PDF can be read separately. All clause and data files use one-based dial IDs. Read keys as text to retain leading zeros. A negative literal means the indicated dial is off. Numbers in the flip table mark positions to toggle.

## Results at a glance

| Evidence | What we checked |
| --- | --- |
| [18 dials](final/challenge.cnf) | One unchanged dial selects a safe pattern. The first move keeps 60 of 92 keys. |
| [27 dials](final/barrier.cnf) | Three unchanged dials suffice and fewer always fail for this rule. The first move keeps 864 of 1,221 keys. |
| [Replay of the earlier 120 cases](final/captured-summary.json) | Immediate verification recovered the 87 keys missed by repairs alone. Total outcomes were 116 SAT and 4 UNSAT. |
| [100 new formulas](final/new-summary.json) | Immediate verification and direct search each gave 92 SAT and 8 UNSAT. The earlier method missed one key. |
| [Exhaustive audit](final/all-guards.txt) and [independent check](final/quotient.txt) | Both covered 3,623,878,656 potential choices of target, bit and unchanged dials. Exactly 1,201,192 permitted a table. |

## What the experiment establishes

Write `S` for the set of working keys, `t` for a desired signed literal and `G` for a fixed subset of other dials. For keys that already satisfy `t`, do nothing. For each possible reading of `G`, choose one fixed XOR mask that flips the target, leaves every member of `G` alone, and carries every key with that reading and the opposite target into a valid key. If all readings pass, then restricting to `t` preserves satisfiability. This test works without knowing which reading will occur. Only the target is committed.

The minimum is over **all targets, desired values, fixed sets of unchanged dials and tables of masks**. Each mask can change arbitrarily many of the other bits. This minimum does not bound methods that overwrite bits, choose different guards adaptively, change a guard, solve the entire instance, or use more general transformations. The number of readings can grow as 2 to the power of the guard count. No general bound on efficient discovery follows.

On the two-grid challenge, a single mask cannot force any target from all keys. One unchanged dial suffices. The three-grid example needs exactly three. These two instances do not establish a trend with size. The latter also admits the all-zero key. The difficulty of certifying this particular repair is distinct from the difficulty of finding a key.

### Definitions and construction

* **five.cnf** uses two overlapping triples of dials. Each triple must contain both a zero and a one.
* **even_odd.cnf** requires even parity on the first triple and odd parity on the second. It has eight keys.
* **control.cnf** and **challenge.cnf** have two 3 by 3 grids. Each row and each column has even parity. Each parity relation excludes the four odd assignments, one clause per exclusion. Additional ordinary clauses appear in each grid and a clause joins the grids. The control has 157 keys and the challenge has 92.
* **barrier.cnf** has three such grids and nine cross-grid clauses. Each grid has 16 keys before those nine clauses. The product of 4,096 possibilities leaves 1,221 keys. The archive keeps the exact clauses in DIMACS format in `final/`.
* The examples were designed while examining failures, including inspection of solution sets. The extra clauses are fixed explicitly in grids.py and audit_masks.py. The 18-dial algorithm obtains its candidates from clauses alone on replay. The three-guard table for the 27-dial lock was discovered using the full solution set. Its independent proof requires only the formula and certificate.

### Three candidate rules

1. **One helper dial when a clause would break.** For trial literal t consider each clause containing its opposite. Write D for the other literals. For an old key with the opposite target and every literal of D false, setting only t breaks this clause. Try one literal of D along with t. For every shortened, unsatisfied clause, refute the possibility that all remaining literals were false under the original trigger. The joint move must protect every clause. If several clauses would break, the first applicable certified move suffices. A zero helper in the log means the trigger itself was refuted. The solver commits only t. See trigger.py.
2. **Two overwrites selected by one unchanged dial.** For each target and each distinct guard, run P2 under the target and each guard sign. For the corresponding opposite-target input branch, prove every shortened clause keeps a true alternative. Require both candidate blocks to be consistent and partial. Use the matching block if needed. A control keeps the original target-only block while splitting the proof on a guard. This control passed on 4 of the 87 stalls. See conditional.py.
3. **Flip patterns from parity equations.** Recognize complete parity tables by grouping clauses on identical scopes. A flip must preserve parity in those groups, which gives homogeneous linear equations over bits. Elimination yields a basis. The bounded implementation tests individual basis vectors and pairwise sums. It tries no guard and then one guard. A flip is certified only if every possible failed output clause contradicts the original formula under the branch assumptions. The full-run experiment alternates this rule with the previous two-level repairs. See flips.py, demo.py and stress.py.

P2 propagates unit clauses and tests both values of each unset variable with unit propagation. On a contradiction it fixes the other value and repeats. Inconclusive checks never establish safety. On fixed proof budgets and guard counts the bounded routines run in polynomial time and may return UNKNOWN. The exhaustive audits and unrestricted search are separate.

## Supplementary partial repairs

The [39-case replay](partial.py) connects the earlier pair search with conditional repairs. It selects the Note 07 cases that still returned UNKNOWN after making at least one move with two extra levels of proof. For each pair of trial settings, it collects the implied settings and attempts to certify each incomplete block. Each shortened clause gets a fresh allowance of three proof levels. The exact audit checks proposed moves afterward. The solver does not use the audit labels.

| Earlier sample | Stalls | Valid partial trials | Certified trials | Distinct blocks | Locks with a certificate | Certificate before first complete trial |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Selected | 19 | 164 | 164 | 38 | 14 | 3 |
| Previously fresh | 20 | 73 | 70 | 40 | 13 | 0 |

All 27 first partial blocks led to keys on resuming the earlier repairs. In the original trial order, ordinary pairs reached all 39 keys in 24,426 P2 calls. Testing partial blocks as well took 30,750 calls through the first result. This excludes work before the recorded stopping points, diagnostic scanning after success and the exact audit.

```sh
python partial.py --example-only
python partial.py --workers 4
```

Add `--native` on Linux with a C++17 compiler. Use `--jsonl` for the machine-readable rows. The input IDs labeled `fresh` come from the earlier experiment, separately from the 100 new cases generated here.

The five-dial example in this test requires even parity on (1, 2, 3) and odd parity on (3, 4, 5). None of the 210 nonempty, incomplete fixed overwrites preserves all eight keys. Flipping dials 1 and 2 only when dial 1 is on preserves both parities and leaves four keys. This is a different example from the overlapping triples in Note 07.

## Full finite audit of the number of guards

Use a C++17 compiler with optimizations and assertions enabled. The first program groups equivalent sets using the linear structure of the grids. The second performs a separate count and direct translation search, and can take several minutes. Neither needs files from another directory.

```sh
c++ -std=c++17 -O3 quotient.cpp -o quotient
./quotient
c++ -std=c++17 -O3 all_guards.cpp -o all_guards
./all_guards
```

The two implementations cover 54 times 2^26 = 3,623,878,656 target and guard-set choices. They agree that 1,201,192 admit a rule. There are three successful choices of size three and none smaller. The minimum example uses target 18 on and guard bit mask 9437185, whose set bits in one-based indexing are 1, 21, 24. The integer pair on each output row encodes the subset of guards that are on and the set of dials to flip. The human-readable table is in verify27.py.

Each guard reading divides keys into a source group and a destination group. Two distinct source keys under the same reading must give different results because flipping the same bits twice restores the original key. A source group larger than its destination rules out every refinement of the same set of guards. For all remaining groups take any source key x. Every valid mask equals x XOR y for some destination y. Testing those differences on the whole source group is exhaustive. Empty source groups impose no constraint.

The second argument for reducing the search uses the parity grids. Two words agree on guards exactly when their difference vanishes on those guards. A grid difference belongs to the same 16-word even-parity subspace. Two guard sets defining the same vanishing subset therefore make identical partitions, and any valid shift between two keys in one cell preserves both sets. The quotient checker weights each partition by its multiplicity. It does not assume the nonlinear cross-grid clauses are themselves linear.

## Reproduce the repository comparisons

The scripts read the adjoining [Note 07](../proof-gaps/) inputs and modules at [the recorded hashes](final/inputs.json). The single-command replay uses a temporary folder. Python alone regenerates 26 files, including the supplement. On Linux or WSL with a C++17 compiler, add `--native` to regenerate both exhaustive guard counts as well.

```sh
python reproduce.py --workers 4
```

Alternatively, run the pieces separately. These commands write to `rerun/` in this directory. Omit `--native` for the slower Python path on any platform.

```sh
python keep_keys.py --repo ../.. --native --workers 4
python stress.py --repo ../.. --native
python study.py --repo ../.. --native --workers 4
python validate.py --repo ../.. --results rerun
```

Both solver comparisons use the same starting points for each method. Note 07 supports inputs with up to 64 dials.

* **keep_keys.py** stops on the first proof call covering all clauses, restores earlier commitments, sets unused dials to zero, and checks every original clause. The older solver used those calls only to disprove proposed counterexamples. This is an engineering improvement. The new random input generator uses Python's Random(321947), sampling 256 distinct signed triples on 64 variables for each of 100 cases without filtering them after generation. The results include one case, new-64-44, that the earlier capped pair method left UNKNOWN.
* **study.py** and **compare.py** measure conditional overwrite and clause repair respectively. They first rerun the earlier procedure. On the 87 stalls they intentionally ignore complete keys seen inside probes, to isolate how far certification alone gets. First-hit statistics refer to the new scan only. The earlier proof routine had already encountered a key in every one of these 87 cases. Neither repair result represents an additional set of 87 new locks or a speed improvement.
* **stress.py** runs the original routines, two proposed repair rules and the parity-based method on the five constructed examples. The flip column in structured.json deliberately starts with the parity rule. Its UNKNOWN on a lock without any recognized parity table is expected. The standalone 27-dial table is a separate certificate.
* **validate.py** checks answers using a separate implementation with ordinary unit propagation and complete branching on the original clauses. The cost tables count P2 invocations only. The older 120 cases start after prior commitments, and the new 100 start from scratch. No wall-time comparison is implied.

## Saved results

| File under final/ | Contents |
| --- | --- |
| [captured.csv](final/captured.csv), [new.csv](final/new.csv) | Original status, captured key, direct and pair results, P2 calls |
| [captured.jsonl](final/captured.jsonl), [new.jsonl](final/new.jsonl) | Full-key probe assumptions, earlier fixed dials and inferred values |
| [new-inputs.jsonl](final/new-inputs.jsonl) | All 100 fresh formulas |
| [partial.jsonl](final/partial.jsonl) | Supplementary pair trials, first keys and early-stop comparisons on 39 cases |
| [results.csv](final/results.csv), [certificates.jsonl](final/certificates.jsonl) | Conditional overwrites, repeated repairs and exact checks |
| [triggered.csv](final/triggered.csv), [triggered.jsonl](final/triggered.jsonl) | One-helper repairs and audited trigger counts |
| [structured.json](final/structured.json), five DIMACS files | Constructed cases and traces |
| [masks.json](final/masks.json), [all-guards.txt](final/all-guards.txt), [quotient.txt](final/quotient.txt) | Independent checks and all-size counts |
| [inputs.json](final/inputs.json) | SHA-256 digests of the reused Note 07 files |

All CSV keys should be imported as text. In the audit counts a variable no longer occurring in the residual formula is excluded from the active-key totals. In the five constructed examples the reported totals refer to complete original keys. Several repairs can send different source keys to the same destination. A proof preserving existence need not preserve the number of keys.

## Sources

* [Boolean Lock Lab, Note 07](https://github.com/helenristov/pnp-lab/tree/main/experiments/proof-gaps) supplies the comparison methods.
* [Bordeaux, Cadoli and Mancini, A Unifying Framework for Structural Properties of CSPs](https://cse.unl.edu/~choueiry/Documents/Bordeaux-Cadoli-Mancini-JAIR2008.pdf) discusses fixability and related properties.
* [Heule, Kiesl and Biere, Short Proofs Without New Variables](https://www.cs.cmu.edu/~mheule/publications/spr.pdf) discusses satisfiability-preserving redundancy witnesses.
* [Trevisan, complexity notes](https://theory.stanford.edu/~trevisan/notes/complexitynotes01.pdf) gives the classical 3-SAT reduction.
* [Clay Mathematics Institute, P versus NP](https://www.claymath.org/millennium/p-vs-np/) describes the open problem.

See the [paper build instructions](../../research-notes/source/README.md#note-08). The experiments require no PDF tools. Run `python illustration.py` to regenerate [the two example keys](turn.svg) and check that every before and after assignment satisfies every original clause.
