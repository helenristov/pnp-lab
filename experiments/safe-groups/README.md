# Boolean Lock Lab · Research note 04

**How many dials can we set safely?** 13 December 2026. Prepared with ChatGPT as an exploratory follow-up to [One Safe Dial](https://github.com/helenristov/pnp-lab/blob/91cb9b9344b060a0afe0f10852ef59d1b7ebdb59/papers/One-Safe-Dial.pdf). The code makes no claim of priority or a resolution of P versus NP.

Read [the paper](../../research-notes/LockLab-Note-04.pdf) or open a downloaded copy of [Five-Dials.html](Five-Dials.html) in a browser. Both work offline. Flip dial 8. The first block drops from 18 settled rules to 17. Now dial 10 has to read 1. The remaining valid keys fall from 7,546 to 3,773. Under **Trace the search**, compare limits four and five. The trace always starts with a fresh copy of the 76 rules.

## What changed since note 03

The earlier probe looked for a contradiction, a complete key or a forced dial. It stalled on this 28-dial lock with 26,411 keys. Two of those keys are complements, so no individual dial has to take one specific value. The new procedure can commit a group of settings when they satisfy every rule that mentions them. It finds the five settings from the formula. The group size limit is a parameter, and the solver does not know the construction.

| First move on the 28-dial input | Verified outcome |
| --- | --- |
| Try every signed group of one through four dials | 0 of 355,376 qualify |
| Try every signed group of five | 20 of 3,144,960 qualify |
| Run the bounded search with limit five | Dials 5–9 take `01000`. All 18 rules they touch pass |
| Continue until no clauses remain | `1100 010000 010000 010000 010000` passes all 76 |

Only the independent audit enumerates every small group. The actual bounded search visits 671 partial choices over six successful rounds in the supplied order. The number of visited nodes depends on the order. With 100 deterministic permutations and polarity flips, every run still needed limit five and succeeded with that limit.

## Quick start

Run from this directory with Python 3.12, tested with 3.12.16. The experiments use only the standard library. Leave assertions enabled.

```sh
python check.py
python safe_groups.py instances/blocks28.cnf --cap 4
python safe_groups.py instances/blocks28.cnf --cap 5
python solve.py instances/blocks28.cnf
python check.py --full
```

The fast check exercises 858 tiny formulas, the three small triangle systems and the main trace. The full run also regenerates all five saved result files under a temporary directory and compares their text with the copies here. The independent exact counter may take exponential time. The scripts do not fetch data.

To check the HTML calculations and controls as well, run `python check_walkthrough.py` with Node.js available, tested with Node 24. This executes the included page script using a small DOM test double. It compares the 32 five-bit settings, 128 pairs of neighbor settings, search limits and all six moves with Python. Run only on trusted copies of these files. No external packages are needed.

## What the answers mean

- **SAT** includes a complete bit string checked against the original constraints. Dial 1 is first.
- **UNKNOWN** means the selected procedure left clauses unresolved. Even a satisfiable ring with exactly two keys can have this outcome.
- **UNSAT** from the optional probe means every branch for one tested panel was contradicted. The default reductions never announce UNSAT. They may reduce an unsatisfiable input to a smaller unsatisfiable input.

Supply a DIMACS CNF file with a `p cnf n m` header and zero-terminated clauses. Use at most three distinct variables per clause, numbered 1 through n. Positive literals ask for 1. Negative literals ask for 0. The CLI also accepts shorter or empty clauses. Examples of a second stage are `python solve.py instances/S.cnf --probe 2` and `python solve.py instances/U.cnf --probe 2`. The two-dial setting is the optional panel budget in the older degree-three probe. It has a separate meaning from the fixed group limit.

## Where the shortcut breaks

Use the [six-dial ring](instances/equal6.cnf) to test the difference between keeping a solution possible and settling every touched rule. Each 1 forces the next dial to be 1, wrapping around to the first at the end. To write the first implication as 3-SAT, use these two rules.

- `NOT x1 OR x2 OR x3`
- `NOT x1 OR x2 OR NOT x3`

If dial 1 reads 1 and dial 2 reads 0, the rules demand opposite values for dial 3. For every other setting of the first two dials, both rules pass. The pair therefore enforces exactly `x1 implies x2`. Repeat around the ring. One 1 forces all ones. If there are no ones, all dials are zero. Both strings pass.

```sh
python solve.py instances/equal6.cnf --cap 5
python solve.py instances/equal6.cnf --cap 6
```

| Fixed group limit | Result | Clauses remaining | Key returned |
| --- | --- | ---: | --- |
| 5 | UNKNOWN | 12 | None |
| 6 | SAT | 0 | `000000` |

The [control record](results/controls.json) under `equal6` stores the two runs as `full` and `with_cap_six`. The `verified_keys` array records the exhaustive check of all 64 assignments. Both initial dial settings are safe. Yet fixing a 1 would require a forward chain to settle all touched rules, and fixing a 0 would require a backward chain. Either way the group reaches all six dials. A seven-dial ring defeats the limit of six, which [the quick check](check.py) also tests.

The same effect appears within a solvable block. Setting dials 5–9 to `01010` still admits 3,773 keys, but the rule `NOT x6 OR NOT x8 OR x10` forces dial 10 to 1. Setting the group to `01000` instead leaves that choice open. [The saved counts](results/threshold.json) include both cases under `walkthrough`.

## Methods and validity

**Fixed groups.** A partial assignment on active variables is an autarky when every touched clause contains a true assigned literal. Delete those clauses, solve what remains and restore the assigned values. This preserves satisfiability but can discard some keys. To find a group of size at most k, start at every signed dial. Branch only on an unmet touched clause. It already has a false literal, leaving at most two choices. Following the true literals of any qualifying group proves completeness for the bounded test. There are at most 2n(2ᵏ − 1) search nodes in one pass. The implementation stores no target key.

**Deferral.** Set aside a group only if every setting of its outside neighbors admits an inside setting satisfying the touched rules. Outside-only constraints are solved separately. For one dial this is equivalent to all opposing clause pairs having tautological resolvents. For larger groups, `boundary.py` tests whole connected components after removing at most two vertices of the co-occurrence graph. It requires at most two inside literals per touched clause. Each of at most four boundary rows is then checked by an implication-graph 2-SAT solver. This is a sufficient recognition test and can miss other groups.

**Parity.** Four distinct forbidden words of equal parity on a triple force its opposite parity. Recover every such equation, and pivot over GF(2) on dials that occur only in these equations. Delete the subsystem only if no restriction on outside dials and no contradiction remains. Keep the pivot rows for reconstruction. A failed projection leaves the entire input in place. One restrictive component can prevent removal of an unrelated one.

**Order.** The default `solve.py` tries parity once, exhausts the boundary tables, then searches for fixed groups up to size five, using a single deferral when that search fails. It repeats the last two checks until they stall. An optional probe runs on a compactly relabeled remainder. Choices are restored in reverse order. A different order or more preprocessing may improve these incomplete procedures.

## Controlled changes of representation

Use fresh filenames for the generated cases. The generator refuses existing targets.

```sh
python design.py blocks blocks224.cnf --size 32
python safe_groups.py blocks224.cnf --cap 5
python design.py linked linked244.cnf
python boundary.py linked244.cnf --tables
python design.py triangles triangles406.cnf
python solve.py triangles406.cnf
```

| Input | Dials | Rules | What the experiment tests |
| --- | ---: | ---: | --- |
| blocks28 | 28 | 76 | The exact five-dial threshold, proved for every number of blocks from three up |
| plain244 | 244 | 940 | Eight copies of each neighboring XOR, recoverable one by one |
| linked244 | 244 | 1,372 | Redundant implication cycles defeat single deferral. The 27 four-row tables recover 216 helpers |
| windows106 | 106 | 492 | Overlapping triples, 78 helpers recovered by parity |
| triangles406 | 406 | 14,692 | Rank 378, all original 28 dials remain after parity |
| S496 and U496 | 496 | 19,995 each | Parity restores the two 31-dial instances. Only the optional probe decides them here |

In the triangle construction, the original n dials label the star of a complete graph on n + 1 vertices. Every triangle has even XOR. Each original setting has exactly one extension to these equations. Thus this controlled expansion preserves the number of valid keys. It can hide all proper nonempty autarkies. For the triangle equations alone a nonempty deferred group works exactly when the outside edges form a forest. With original clauses on the star the smallest possible deferred group still has N − n edges, where N = n(n + 1)/2. The bounds apply to these definitions of a group. They impose no lower bound on other algorithms.

The combined tests also stall on the 12-, 30- and 60-dial equality rings at limit five. Resolving each padded pair immediately exposes the easy 2-SAT structure. The older files `ring.cnf` and `ringB.cnf` are different instances.

## Independent sampling and checks

At each size, use 100 draws of 4n distinct signed clauses from the eight sign choices on each increasing triple. Draw without replacement within each formula. Start one Python `Random` stream for each row and advance it through the sizes in order. Instances are unconditioned on satisfiability.

| Seed | n in stream order | Formulas |
| --- | --- | ---: |
| 20261213 | 4, 5, 6, 7, 8, 9 | 600 |
| 20261214 | 10, 12, 14, 16 | 400 |
| 20261215 | 20, 24, 32, 48, 64 | 500 |

The first 1,000 match the SHA-256 digests and solution counts of the earlier samples. The additional 500 extend the sizes. `oracle.py` uses unit propagation plus exhaustive binary splitting to count keys and independently checks traces. It verifies the presence or absence of a key after reduction and checks reconstructed witnesses. Exact counts never guide the search. The comparison uses clauses removed on matched inputs. There is no timing or average-case complexity claim.

Of 1,500 locks, 1,231 have keys. The combined reductions alone fully solved 197. Of 900 locks at 10–64 dials, 101 had some deletion, exactly the same number and extent of deletions as repeated pure-literal elimination. The other 799 had none. The new combination solved zero in that subset. An increase in the group limit can do more work and eventually becomes exponential.

## Data map

| File | Contents |
| --- | --- |
| `results/threshold.json` | Signed-group counts, per-gate counts, full trace, 100 renamings and scaling to 224 dials |
| `results/controls.json` | Original controls, attached blocks, XOR chains, equality rings, and selected optional probes |
| `results/transforms.json` | Helper encodings, rank and residual counts, verified witnesses, small exhaustive forest checks |
| `results/sample.csv` | One row per random formula, its digest, model count and paired results |
| `results/sample.json` | Per-size summaries, including strict improvements over the baseline |

In the CSV, `pure` is cap one, `five` is cap five and `both` adds one-dial deferral. `pipeline` prepends boundary tables. `all` also prepends parity. Suffixes `removed` and `left` refer to deleted clauses and still-active dials, respectively. `nodes` counts partial choices in the fixed-group search. Each digest is SHA-256 over the UTF-8 Python representation of the ordered list of signed tuples. Structured experiments can be regenerated with `python study.py` and the random trials with `python trials.py`. These two commands overwrite the corresponding result files. Use `check.py --full` for a read-only comparison.

## Source and further reading

Nine shared DIMACS inputs, `probe.py` and `algebraic_lock.py` come from [the earlier experiments](https://github.com/helenristov/pnp-lab/tree/91cb9b9344b060a0afe0f10852ef59d1b7ebdb59/experiments/safe-dial). The additional six-dial ring is generated by `design.equal_ring(6)`. The four columns in `instances/reference.csv` are from [the earlier algebraic sample files](https://github.com/helenristov/pnp-lab/tree/91cb9b9344b060a0afe0f10852ef59d1b7ebdb59/experiments/algebraic/results). The note uses the earlier series' typesetting conventions. The new steps are fully specified here and in the source. No connection to the live site or repository is needed.

- [Heule and van Maaren on autarkies](https://www.cs.cmu.edu/~mheule/publications/p01c05_lah.pdf#page=22) and [Kullmann and Marques-Silva on lean kernels](https://arxiv.org/abs/1505.02371)
- [Aspvall, Plass and Tarjan on 2-SAT](https://doi.org/10.1016/0020-0190(79)90002-4)
- [Soos and Bryant on algebraic reasoning in SAT](https://arxiv.org/abs/2304.04292)
- [Structural balance in signed graphs](https://courses.cit.cornell.edu/info204_2007sp/balance.pdf)
- [Clay Mathematics Institute on P versus NP](https://www.claymath.org/millennium/p-vs-np/)

The [published PDF](../../research-notes/LockLab-Note-04.pdf) and [layout source](../../research-notes/source/safe_groups.py) are in the research-notes directory. The [rendering instructions](../../research-notes/source/README.md) specify the optional fonts and ReportLab version. The numerical experiments run without those dependencies.
