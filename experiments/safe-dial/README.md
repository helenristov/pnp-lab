# One safe dial

Code and measured results for Boolean Lock Lab research note 03. Use Python 3.12 with the standard library. Run commands from the `experiments/safe-dial` directory.

## Try the 31-dial pair

```sh
python probe.py instances/S.cnf --panel 1 2 5 --strict
python probe.py instances/U.cnf --panel 1 2 5 --strict
```

Each command tries all eight settings of dials 1, 2 and 5. The strict flag requires either a proof of contradiction or enough linear equations to force every remaining dial. The display reads left to right from dial 1 to dial n, so 010 in this panel specifies only positions 1, 2 and 5. On S, those positions lead to the sole key 0110000011001111000010111001101. U has no key. Discovering this group took additional work. The strict scan is in check.py.

## Get an answer on a different lock

```sh
python exact.py instances/twin.cnf
python exact.py instances/S.cnf
python exact.py instances/U.cnf
python exact.py instances/blocks28.cnf --tables-only --trace
```

Supply a DIMACS CNF file with at most three distinct variables per clause. A positive number requests a 1, a negative number requests a 0, and the terminator 0 ends each clause. The header gives the variable and clause counts. SAT returns a verified combination. UNSAT means none exists.

- The default first tries the polynomial-time procedure on page 2, covering groups of up to three dials. When that returns UNKNOWN, the exact solver starts from the original rules.
- Use `--tables-only` to skip the probes, which can be expensive even at fixed degree. The 28-dial counterexample is much quicker this way.
- Exact elimination stores one permissible bit per feasible row. The default width cutoff of 15 replaces large tables with case splits to reduce memory use. Lower it with `--cutoff 6` or remove it with `--cutoff -1`. Full tables need exponential space in the induced width. The split version can take exponential time.
- Use `python probe.py instances/blocks28.cnf` for the polynomial-time attempt alone. UNKNOWN never establishes that a lock cannot open. This particular test can take several minutes. Python can run out of time or memory on large instances.

The code uses flip coordinates m = 1 + x over the two-element field, as in note 02. A preference for x = 0 is expressed by m = 1. This change of coordinates is invertible, preserves bounded-degree row spaces and maps each bit-fixing constraint to its corresponding constraint. Input settings, command output and CSV key strings use the original dials. Keep leading zeros when reading keys.

## Reproduce the results

```sh
python check.py edge examples blocks sample
python check.py scan
python geometry.py
```

Keep assertions enabled. The tests regenerate files in results. The full 28-dial scan is separate because it is the slowest test. The results directory already contains all three runs.

| File | Purpose |
| --- | --- |
| algebraic_lock.py | Algebra routines from note 02, including the degree-limited Boolean row space |
| probe.py | Group tests, verified candidate keys, two greedy preferences and forced moves |
| family.py | Constructor for the connected example in the note and the two local certificates |
| exact.py | Minimum-degree table elimination, reverse reconstruction and optional case splitting |
| check.py | Reproduction and independent search by unit propagation and binary splits |
| geometry.py | Transformation to one signed clause per binary projective line |
| instances | Matched 31-dial locks S and U, 28-dial example and earlier six- and twelve-dial controls |
| results/examples.json | Known locks, counts, automatic probes and strict scan for S and U |
| results/blocks.json | Local keys, prefixes, full table trace for 28 dials, and larger table sizes |
| results/scan.json | All groups of up to three dials on the 28-dial lock |
| results/sample.csv and sample.json | Trial records and totals for the same 1,000 formulas as in note 02 |
| results/geometry.json | Five source formulas checked under the reduction |

Sampling uses 100 formulas at each size, each with 4n distinct signed clauses sampled without replacement. The first stream uses seed 20261213 and sizes 4 through 9. The second uses seed 20261214 and sizes 10, 12, 14 and 16. The counterexample was constructed separately, using a six-variable block selected specifically to defeat both greedy preferences. This adversarial test measures a specific failure mode.

## Inspect the general reduction

```sh
python geometry.py instances/A.cnf encoded.cnf
```

The command writes a new file and refuses to overwrite an existing one. The encoding accepts exactly three different variables per input clause. Each comment records which original variable an active occurrence copies. The example tests in geometry.py check the fixed zero-forcing instance by independent search, project every encoded clause back onto its source, and compare every source assignment with its canonical extension. They do not enumerate all assignments to the large encoded formulas. The reverse implication is proved on pages 5 and 6.

This encoding exhibits a single family of wiring patterns sufficient for general 3-SAT. Its output can grow as the fourth power of the source clause count. Use small examples. It supplies no general speedup and does not settle P versus NP.
