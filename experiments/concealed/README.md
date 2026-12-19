# LockLab Note 20 · Finding hidden groups of dials

**15 December 2026 · Research draft for review**

Can we recover the groups that matter after removing Note 19's frequency clue? Yes, on two deliberately constructed families. In the dense family every pair of dials occurs together once. Different signings can preserve every triple of dial IDs, its sign product and all single-dial counts while changing the number of keys, the groups, their orientations or even satisfiability.

The detector uses all three signs in each clause. It knows how to propose sets of 81 dials but receives no list of members, coordinates, planted keys or links. It proves local relations, joins them and checks what remains. The hard part can survive that last step. Even when every intended copy group is found, the remaining constraints can encode an NP-complete decision problem.

Read the [nine-page paper](../../research-notes/LockLab-Note-20.pdf) or open the full [mathematical appendix](Proofs.html) in a browser with MathML support. The [Markdown source](THEORY.md) includes the proofs, explicit sign changes, references and limitations. The proof arguments depend on a reproducible finite check and still need independent review.

## Three results to try

| Input ID | What to look for |
| --- | --- |
| `dense-2-20261215-free` | 6,561 dials contract to groups of 6,480, 80 and 1. All eight group assignments work. |
| `network-32-20000032-free` | 209,952 dials and 5,598,720 clauses leave six independent bits and exactly 64 keys. Changing `free` to `wide` leaves 64 independent bits. Both versions have the same parity summary. |
| `residual-three-27` and `residual-cycle-27` | Each has 2,187 dials and contracts to 27 groups. A three-color test finds a key on the first example. It returns OPEN on the second even though the exact reference count is 648. |

**Scope.** These are synthetic structure tests with repeated relabelings. The logarithmic bounds rely on the construction. All 144 random controls were outside the detector's filters. No solver timing comparison or claim about Unified's performance follows from these data. P versus NP remains open.

## Run it

Use the extracted `LockLab-Concealed` directory. The finite check needs only Python's standard library. On Linux the following commands verify the package files, reconstruct the common 1,074 clauses and check the four 1,080-clause versions.

```sh
sha256sum -c SHA256SUMS.txt
python -B mini.py
```

Expect 47 search nodes for the common part. The complete free, equal, opposite and conflict versions have 4, 2, 2 and 0 keys respectively. To export them into a new directory run `python -B mini.py fresh-examples`. Compare these with [examples](examples/). The appendix numbers points from 0. DIMACS numbers the same variables from 1.

The full experiment was tested on 64-bit Linux with CPython 3.12.16, NumPy 2.3.5 and GCC 14.2.0. Use a C++17 compiler supporting `__uint128_t` and 32-bit `int`. The default executable is `c++`. Set `CXX` to an alternative compiler executable if needed. The scripts compile the C++ helpers in a temporary directory. Leave Python assertions enabled.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -B demo.py
python -B demo.py dense-2-20261215-free
python -B demo.py residual-three-27
python -B demo.py residual-cycle-27
python -B replay.py 2
```

- `demo.py` reconstructs one input, checks its stored proof and runs the optional coloring test on residual cases. Pass an ID from [runs.csv](results/runs.csv) or `residual-plane-9`, `residual-three-12`, `residual-three-27` or `residual-cycle-27`. To save a fresh DIMACS file, add `--dimacs example.cnf`. The larger files contain millions of rows.
- `replay.py` runs the **discovery** algorithm again, checks the deductions and compares all 77 files in [results](results/). Gzip streams are compared after decompression. A deliberate `Rejected at 41` message is expected in the tampering test. The last line should read `Identical results (gzip after decompression) 77`. See [REPLAY.txt](REPLAY.txt) for a successful four-worker run. Progress lines can arrive in a different order.
- The number following `replay.py` is the worker count. Use 1 to reduce peak memory. Allow several minutes on a typical workstation. To create only the 64 main results and their proofs in a new directory, use `python -B run.py fresh-results 2`.

## Where the data came from

[construct.py](construct.py) and [template.py](template.py) generate the main inputs. Each matched set shares the same renaming, variable complements, clause shuffle and permutations within clauses. The solver receives only the number of dials and the resulting signed integer triples. The generator's private mapping is used for validation when applicable.

| Suite | Generation | Interpretation |
| --- | --- | --- |
| Dense | 25 inputs at $n=81$ using seeds 20261215–20261219 and 15 at $n=6561$ using 20261215–20261217 | Five signings per seed. The special point or nested spaces can move. The other versions impose agreement, reversal or contradiction. |
| Network | 24 inputs across $T=2,4,8,16,32$ tiles with seed $20000000+T$ | The linked versions have $1+\lfloor\log_2 T\rfloor$ choices. Moving cuts, reversing a phase, inserting a conflict or releasing all links changes the answer. The shift is omitted for $T=2$. |
| Residual | Four lifts in [residual.py](residual.py) with $s=9,12,27,27$ and seed $77700+s$ | Each variable in a not-all-equal problem gets 81 copies. A separate exhaustive search counts source keys. The two 27-group problems have different triples. |
| Random | [controls.py](controls.py) regenerates the 144 random controls from [Note 19](https://github.com/helenristov/pnp-lab/tree/01c488b3d387ba25fc9de4dd76fb64e542f741ae/experiments/overlapping) | For $n=96,128,160,192,224,256$, use $19000000+100n+j$, $j=0,\ldots,23$. Draw three distinct IDs per clause with independent fair signs and round $4.26n$ to the nearest integer for the clause count. |

There are 13 matched sets in the main suite. All 51 satisfiable inputs and 13 contradictions were checked. The regularity filter proposed no local sets on the random suite. Deleting just the row on variables 1, 40 and 79 in `free.cnf` also defeats this filter while preserving all four keys. **OPEN means the test made no decision.** A failed coloring test gives the same answer.

## How to read the evidence

1. [discover.py](discover.py) proposes sets using pair completion or common neighborhoods. The complete mathematical algorithm can try every five-point start and exhaust each fixed-size local formula. The experimental implementation uses a 512-node limit per local search. It discards every unfinished search. Dense discovery uses a pair table for $n\le10000$ and samples at most $4n$ starts with seed 200021, favoring isolated dials. It can stop after 64 stalled starts or when few singletons and groups remain. It can also derive links from reduced binary clauses. Sparse discovery looks for degree 80 and uses common neighborhoods. These engineering limits can miss valid groups.
2. [build.py](build.py) wraps the search in `branches.cpp` to record complete local models. [audit.py](audit.py) and `check.cpp` verify the split trees and replay each merge with separate implementations. The two C++ sources come from Note 19. The checker tests whether every substituted clause contains a complementary pair. If so all $2^r$ group assignments work, even above the search limit. Otherwise the code enumerates only when $r\le\lfloor\log_2(96m)\rfloor$, with $m$ the number of clauses. Here $96m$ counts bits of packed input triples.
3. [coloring.py](coloring.py) optionally tries a sufficient three-color condition on residual groups. It enumerates $3^d$ candidates after elimination and component shifts only when $3^d\le96m$. Every returned key is checked against the original rows. Reference counting is separate from discovery.

### Records and formats

- [runs.csv](results/runs.csv) gives one row per main input. `nodes` includes the budgets of abandoned searches. `proofs` counts retained inference events. Neither measures elapsed time. `keys` is an exact integer, which can exceed the range of a spreadsheet's exact numeric representation.
- [residual.csv](results/residual.csv) separates the group solver's answer, the optional coloring answer and `independent_count`. A blank count means undecided by that method. The `key-*.txt` files are coloring witnesses and `reference-*.txt` files are independently generated source witnesses expanded into hidden-variable order. Each line starts at dial 1.
- [scope.csv](results/scope.csv) and [deletion.txt](results/deletion.txt) document the scope tests. Random hashes use plain DIMACS with LF line endings. Main and residual input hashes use little-endian signed 32-bit integers in row order, without a header. `summary_sha256` uses absolute IDs with the product of row signs attached to the first ID. `partition` and `signed_partition` hash the absolute and signed group maps respectively.
- [proofs](results/proofs/) contains 68 gzip-compressed JSON records. Entry zero of `mapping` is a placeholder. Positive group IDs copy a bit and negative IDs invert it. A local or cycle contradiction leaves the map empty. Each local event contains 81 variable IDs, zero-based clause indices and a prefix traversal. An empty index list tells the checker to reconstruct the internal rows in original order. Positive tree entries split on a local variable, true branch first. Zero means a contradiction after propagation and −1 means a complete local model. A two-index event refers to a pair of original rows used for a binary inference.

The PDF and HTML are already included. Optional rendering uses `paper.py` with ReportLab, Matplotlib and the fonts listed at the top of that file. The following commands write new output paths. Pandoc packages the equations as offline MathML.

```sh
python -B paper.py rebuilt.pdf
pandoc THEORY.md -s -f markdown+tex_math_dollars -t html5 --mathml --toc --toc-depth=2 --metadata lang=en --metadata pagetitle="LockLab Note 20 | Mathematical appendix" --include-in-header proof-style.html -o rebuilt.html
```
