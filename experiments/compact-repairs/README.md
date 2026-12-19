# Boolean Lock Lab · Can we discover a compact repair?

Exploratory research note 10, prepared with ChatGPT. The [illustrated paper](../../research-notes/LockLab-Note-10.pdf) gives the proofs and a four-dial example. The [mathematical supplement](supplement.md) records the quantifiers and the assumptions behind the reductions. These results leave P versus NP open. They have not been peer reviewed.

[Root commands](../../RUNNING.md#run-compact-repairs) · [Standalone ZIP](../../downloads/Compact-Repair-Experiments.zip) · [Paper source](../../research-notes/source/compact_repairs.py)

**Follow-up.** [Note 11](../one-dial/) retested the 130 misses and measured the revised search on 200 new formulas. The results below are the original baseline.

## Start here

From the repository root, run `cd experiments/compact-repairs` or open the extracted standalone folder. Run these commands with Python 3.12 and assertions enabled. On Windows, `py -3.12` can replace `python`. The experiments use only the standard library and can run offline.

```sh
python example.py
python repair.py
python stretch.py
python check.py
python check.py --full
```

- [example.py](example.py) discovers the repair and then prints all six four-dial keys before and after it. Read dial 1 at the left. Both 1011 and 1101 become 0001. The third key needing a change, 1110, becomes 0110.
- [repair.py](repair.py) prints the verified decision tree behind the example. Each branch gives a one-based clause number, a signed target for the next change and a subtree. A negative target sets a bit to 0. A positive target sets it to 1. Internally a key is an integer with dial 1 at the least significant bit.
- [stretch.py](stretch.py) tries four different allowances on two hidden formulas. It checks the longer control groups, the repair and fallback rules, the closest possible outputs for competing targets on selected obstructing keys, and the solutions extractable from the zero key.
- [check.py](check.py) rechecks the original three examples, the saved decision trees, the summaries and the small truth tables. With `--full` it also regenerates 11 data files in a temporary folder and compares their text with the delivered files. Allow a few minutes for this step. The separate stretch demonstration prints its results to the terminal.
- The standalone ZIP includes a SHA256SUMS.txt manifest. Inside the extracted folder, with GNU coreutils you can run `sha256sum --check SHA256SUMS.txt`.

## The question

A turn fixes one dial to a chosen value. A repair is a rule that maps **every working key** to a working key with that value. It preserves keys already on the requested side. The target is chosen from the formula before receiving any key.

There is always a linear-size repair for a solvable lock. It can store a key. Finding a fixed safe turn on all solvable inputs in deterministic polynomial time is equivalent to P = NP. A solver only needs the guaranteed target to simplify the formula, so it can ignore the circuit during self-reduction.

The experiments ask a stricter question about the number of dials a repair **changes** on its worst input. [Note 09](https://github.com/helenristov/pnp-lab/tree/2e516eb934e6ce0e8b07c21d4cad06e54e4dcff8/experiments/safe-turns) counted **readings** in a narrower family of conditional flips. Those bounds measure different quantities.

## Results on 300 formulas

Each input has 64 dials and 256 distinct signed triples. A two-sided target has at least one working key on each side. This qualification is established by the audit after the search. It excludes already forced dials and empty locks.

| Sample | Solvable | A two-sided one-bit repair exists | At least one certified | First certificate two-sided and before any key encounter |
| --- | ---: | ---: | ---: | ---: |
| Prior 100 | 92 | 92 | 48 | 4 |
| New A | 87 | 85 | 44 | 6 |
| New B | 90 | 89 | 44 | 7 |
| All 300 | 269 | 266 | 136 | 17 |

The 136 count scans all certified targets. In 78 cases the first certificate was two-sided. In 146 it concerned an already forced dial, in 31 the input had no key, and in 45 no certificate was found. Of the 17 early two-sided results, nine had no opposing clause. Eight required additional reasoning. A branch counts as a key encounter as soon as every clause holds, even if some bits remain free. The timing test is specific to the implementation and trial order.

The three exceptions to radius one among solvable locks were fresh-015 and fresh-037 at radius two, and additional-072 at radius three. The audit identified 130 additional locks with a two-sided radius-one rule that the depth-eight procedure missed. The audit can take exponential time. These are first-move measurements and supply no worst-case bound for complete SAT solving.

## How the methods work

1. [repair.py](repair.py) tries settings with few opposing occurrences first. For a proposed set of changes, assume an output clause fails. Translate that failure into conditions on a hypothetical original key. Unit propagation may refute those conditions. Otherwise try an additional change in that clause. A separate verifier rechecks every branch. UNKNOWN means the search failed to certify a turn.
2. [study.py](study.py) runs this procedure at budgets 1 through 4, stopping at the first certificate on each of the first 200 formulas. Of 55 certificates, 38 were two-sided, 14 already forced and three vacuous. Its [records](data/audit.jsonl) and [summary](data/summary.json) belong to this first procedure.
3. [probe.py](probe.py) specializes to changing only the target. For each clause that the change could break, it attempts to refute the corresponding failure using unit propagation and at most eight binary splits on a path. It tries targets in the order −1, +1, −2, +2 and so on. Both children of every split must be refuted. [probes_run.py](probes_run.py) runs this second procedure on all 300 inputs. Its [records](data/proofs.jsonl) give targets and depths, enabling deterministic replay. They do not contain full proof trees. See the [summary](data/proofs.json) for counts by depth.
4. [census.py](census.py) enumerates keys after discovery. [local.py](local.py) checks a given key, target and radius by changing the target and branching on a broken clause. [crosscheck.py](crosscheck.py) uses a second enumerator, compares counts per formula, tests recorded two-sided targets directly with Hamming neighbors, and excludes every smaller radius on the three exceptional locks. The enumerators counted 7,678,499 keys. The [small checks](data/crosscheck.json) include 180 truth tables, 4,716 tree certificates and 200,100 individual repair tests.

### Sampling and record fields

The [prior formulas](inputs/new-inputs.jsonl), [18-dial challenge](inputs/challenge.cnf) and [27-dial barrier](inputs/barrier.cnf) are from Note 09. The [four-dial file](inputs/core.cnf) encodes its six-key example. The first two batches informed the design of the follow-up procedure. New B was generated after fixing that procedure. Use CPython 3.12 for the same sampling sequence.

For A and B use separate random generators seeded with 14012613 and 78300641. Loop over increasing triples of variable IDs from 1 through 64, then over signs in the order returned by `product((1,-1), repeat=3)`. For each of 100 formulas per batch, take one sample of 256 clauses without replacement from this ordered list. Keep the returned clause order. There is no satisfiability filter.

In the second procedure's records, `hindsight` gives the audited minimum radius and one signed target achieving it. `proofs` gives pairs of certified settings and split depths. `live` keeps the two-sided settings. `pure` lists those with no opposing occurrence. `solutions_seen` counts completed branches up to the first certificate, or is null if no certificate was returned. It is an event count, so a repeated key can contribute more than once.

## More commands

```sh
python repair.py inputs/challenge.cnf --radius 4
python repair.py inputs/barrier.cnf --radius 4
python gate.py data/hidden-no.cnf --write example-lock.cnf
python study.py --out rerun
python probes_run.py --out rerun
python fixed.py --out rerun
python check_gate.py --out rerun
python crosscheck.py --records rerun/proofs.jsonl --out rerun
```

For custom inputs use DIMACS with a header, one zero-terminated clause per line and distinct variable IDs within each clause. The planner accepts clauses of up to three literals. The reduction programs use exactly three. Keep generated results separate from the delivered data directory.

[fixed.py](fixed.py) checks the fixed-radius decision reduction at radius one. [gate.py](gate.py) builds the growing-radius example. [check_gate.py](check_gate.py) tests it and generates both examples. Both studies use all 256 subsets of the eight signed triples on the same three variables. The [fixed-radius log](data/fixed.json) counts 1,542,912 working keys and the [growing-radius log](data/gate.json) counts 775,424. The two tests address different questions. The proofs on pages 6–9 cover arbitrary input sizes.
