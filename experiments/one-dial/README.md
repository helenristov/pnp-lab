# Boolean Lock Lab · The 130 missed repairs

Read the [five-page research note](../../research-notes/LockLab-Note-11.pdf) or open the [130-case table](data/missed-130.csv). This is an exploratory follow-up to [Note 10](../compact-repairs/). All input formulas have three distinct variables in every clause. No program in this package enumerates the complete set of keys. The earlier counts in the Note 10 baseline came from a separate enumeration.

[Root commands](../../RUNNING.md#run-the-130-missed-repairs) · [Standalone ZIP](../../downloads/One-Dial-Experiments.zip) · [Paper source](../../research-notes/source/missed_repairs.py)

## Run the experiment

From the repository root, run `cd experiments/one-dial` or open the extracted standalone folder. Use Python 3.12 with assertions enabled. On Windows, replace `python` with `py -3.12` if necessary. The programs use the standard library and work offline.

```sh
python example.py
python example.py additional-027
python example.py holdout-090 --target 54
python example.py holdout-090 --target 54 --cap 11
python check.py
python controls.py
python check.py --full --workers 4
```

The first command proves a safe setting for dial 5 without encountering a working key. The second proves a relationship between dials 27 and 35. The next two illustrate a fresh case that exceeded the depth limit. The target in those commands was selected after the audit. The depth-11 result is diagnostic and still counts as a miss in the depth-nine evaluation.

The quick check verifies the evidence, checks consistency against the earlier experiment and regenerates the three result tables. The control run executes the fewest-threats-first policy independently on all 500 inputs and tests corrupt proof records. A full check takes several minutes. It runs all four searches, reconstructs the audit and evidence, verifies them, and compares all 12 generated data files to the delivered records. Reduce the worker count on smaller machines. The standalone ZIP includes a SHA256SUMS.txt manifest for the packaged files. The shorter frozen.sha256 covers the definitions used to generate and search the new batches.

## How to read the results

For each signed target t, the search considers every clause containing its opposite. In such a clause let a and b be the other two literals. A turn is safe exactly when every key satisfies each remaining pair (a OR b). To prove it, assume a and b false. The clause forces the opposite of t. Seek a contradiction through unit propagation and bounded binary splits. Both children need refutations. If a branch remains open, the procedure returns UNKNOWN for this test. Success alone does not prove that any keys exist.

The [search](search.py) takes no working keys, group labels or audit data. It tests negative then positive settings for each variable in order. The local rule scores just the variables in the first shortest open clause. The global rule scores every unset variable. Both use the same weighted product given on page 3. Scores break ties by variable ID, and the more frequent weighted sign is visited first, preferring the positive sign on ties. A cap of d allows at most 2^(d+1) − 1 nodes per pair and at most 3m pair tests in one complete scan of m strict triples. The work is polynomial at a fixed cap, with no completeness guarantee.

[Input generation](locks.py) uses the original 100 formulas from [Note 09](https://github.com/helenristov/pnp-lab/tree/2e516eb934e6ce0e8b07c21d4cad06e54e4dcff8/experiments/safe-turns) and the two Note 10 seeds 14012613 and 78300641. The [evaluation plan](protocol.md) specifies the two new seeds. The original 300 formulas informed the choice of depth nine. The new batches each contain 100 independently sampled formulas at four clauses per variable, without filtering. Each draw samples distinct signed triples from an ordered pool. The earlier per-lock proof depths, visited node counts, key encounters and two-sided target sets are checked against [Note 10](inputs/note10.jsonl).

### Discovery, audit and proof checking

- [audit.py](audit.py) uses separate SAT queries with a different branching rule. It stops at the first witness per query and reuses witnesses. It determines which literal settings are forced and which two-sided targets work. Its worst-case cost can be exponential.
- [certify.py](certify.py) saves refutations and witnesses after discovery. A signed integer in a flattened preorder proof marks a choice. The first child assumes this signed literal, the second assumes its negation. A zero marks a unit-propagation conflict. Depth limits do not affect pivot selection, so a full successful tree gives the exact depth used by this heuristic. It need not be a shortest proof.
- [verify.py](verify.py) independently checks all stored clauses against witness strings, replays proof trees with sets of signed literals and verifies every excluded flexible turn using a concrete failing key. For each eligible turn it checks the entire list of opposing clauses. Forced settings are proved separately. Impossible formulas have a refutation with no assumptions. The verifier checks that all genuinely two-sided global results agree with the corresponding depth caps.
- [summarize.py](summarize.py) joins the records only after discovery. All candidate tests start independently. This permits exact replay in both target orders. [controls.py](controls.py) also confirms the order counts by stopping at the first certificate during a separate run. The audit class is never supplied to the discovery algorithm.

### Files and definitions

[All cases](data/cases.csv) lists each trial. [Summary](data/summary.json) gives grouped statistics. The JSON Lines files use one line per formula. Filenames beginning with original, holdout and larger refer to the 300 earlier inputs, fresh 64-dial inputs and fresh 80-dial inputs respectively. The suffixes search, audit and evidence refer to separate stages.

- A positive target sets the corresponding dial to 1. A negative target sets it to 0. Read key strings from left to right, starting at dial 1. Clause numbers start at 1.
- A genuine turn is safe and both target settings occur on working keys. A forced turn is already true on every key. An impossible lock makes a safety implication vacuously true and never counts as a genuine repair.
- Structure is classified across **all** genuine turns in a lock. Pure means that some setting has no opposing clause. Forced support means some turn has an always-true supporting literal in every threatened clause. Pair needed means every genuine turn has at least one clause where neither supporting literal is forced. The classes are assigned in that order. The minimum count of paired clauses is over individual turns. Distinct clauses are counted separately.
- The first verified global9 column gives the first genuine target in numeric order after auditing the entire scan. Its support can differ from the easiest available explanation. The first columns for id and few give the actual first safety certificate in numeric and fewest-threats-first order. The before columns count completed branches before that certificate, with a blank when there was no certificate. A completed branch satisfies every clause even if some variables are unset. Repeated encounters can include the same key.
- The global best depth column is the smallest depth used on a genuine target under that particular rule, reconstructed in the audit. Five fresh cases exceeded depth nine. Larger diagnostic depths were not credited to the original search.

The result concerns the first turn on each input. It does not establish a runtime improvement or show that repeated application solves all of 3-SAT. The published research background is linked on the last page of the note.
