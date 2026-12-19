# Boolean Lock Lab • Note 21

**What survives between groups?** Research draft, 15 December 2026.

Open [the nine-page paper](../../research-notes/LockLab-Note-21.pdf) for the results or [the offline proof index](LockLab-Reductions-Proofs.html) for the arguments, limitations and sources. [The Markdown appendix](THEORY.md) contains the same mathematics as the index.

After the signed-copy reduction in Note 20, a lock can still have thousands of groups. This study looks for constraints that tell us which local choices can be combined. It investigates two constructed families.

- **Rings.** Recover the column order, verify every triple and count walks through a transfer matrix with 216 states. The old 27-group cyclic example has 648 keys. Three different ways of joining a 21-group ring yield 0, 0 and 294 keys.
- **Coupled blocks.** Solve selected equations modulo three and verify the choices that survive across components. The largest full 3-SAT example has 248,832 dials and 6,635,520 clauses. It gave 3,072 groups, then 32 local systems with two free bits each. The solver tried 128 local settings, checked 1,017 option pairs, applied 32 repairs and checked the expanded key. Discovery took another 113,232 local search nodes. A separate check certified a subset of at least $6^{32}$ keys.

The proposed bound in section 5 concerns the available lists of local options. Its prerequisites include a small number of exceptional components. To decide general SAT we would still need to produce suitable lists efficiently and guarantee that they retain a key whenever one exists. Section 6 gives a proposed lower bound for particular exact representations of all completions. The proofs await independent review. P versus NP remains unresolved.

## Try the examples

Extract the archive and work from the directory containing this file. The following commands use Python's standard library. Use Python 3.12 with assertions enabled. The first command uses the Linux checksum utility.

```sh
sha256sum -c --quiet SHA256SUMS.txt
python -B replay.py --quick
python -B method.py results/bridge/old-cycle-27.nae
python -B method.py results/bridge/straight-7.nae
python -B method.py results/bridge/weave-32.nae fresh.json
python -B prior/mini.py
```

The quick check runs finite tests and eight saved group cases, including the six-alternative product check for 32 components. The optional JSON path must be new. The last command independently enumerates the small signed templates used for concealment.

A `.nae` input starts with the number of groups and number of rules. Each following line contains three distinct **zero-based** group IDs. Their values must include both 0 and 1. Zero is a variable ID, so omit DIMACS terminators. For example, the following system accepts the key `0101`.

```text
4 2
0 1 2
1 2 3
```

`SAT` includes a checked key. `UNSAT` requires an exact argument, such as a verified layout with zero walks or the pair-count cut obstruction. `OPEN` leaves the decision unresolved. A blank exact count indicates that no total is reported. An option count measures tuples in the chosen lists and may differ from the number of keys.

## Regenerate the results

```sh
# Group-level panels only, using Python's standard library
python -B replay.py --groups

# Full run, including discovery from signed 3-SAT and independent proof checks
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -B replay.py
```

The full run needs a C++17 compiler with 32-bit `int` and unsigned 128-bit support, available as `c++` or the executable named by `CXX`. Tested on Linux with CPython 3.12.16, NumPy 2.3.5 and GCC 14.2. Allow several minutes and sufficient memory for the original formulas. Both modes regenerate data in a temporary directory and compare against `results/`. The group-only mode skips the bridge files, full lift and guarantee tables, and failure review. The full rerun matched all 63 research files byte for byte after decompressing gzip streams. See [REPLAY.txt](REPLAY.txt). Parallel progress messages may arrive in a different order.

## Data and provenance

All inputs are synthetic. These experiments measure structural coverage and correctness. They provide no runtime ranking against Unified or external SAT solvers. Some panels reuse examples, so do not add their sizes.

| Entry under `results/` | What it records |
| --- | --- |
| `lifts.csv` and `bridge/` | 12 full signed formulas reconstructed by `lifts.py`. Nine checked witnesses and three impossibilities. Four input hashes match Note 20. Group inputs, proof traces, orientation maps, expanded keys and decision details are stored here. |
| `guarantees.csv` | Verified product lower bounds for the 1, 4, 16 and 32 component lifts. |
| `transfer.csv`, `rings.json.gz`, `paths.txt` | 90 ring cases with exact counts, recovered orders, witnesses where available, and paths for the counting argument. Read large counts as integers. |
| `products.csv` and `products/` | 68 group examples up to 49,152 groups. Modes `plain`, `first` and `both` change zero, one or two pairs of rows per component. Ten representative traces are saved. |
| `swap.csv` and `exchange.csv` | The first 96 key-preserving swaps informed the structural corrections. The second table includes those 96 and a follow-up of 36 ring and 96 block inputs. The structural passes solved 103 of the 132. |
| `controls.csv` and `controls-final.csv` | 144 degree-preserving randomized controls. Each of 24, 36, 48, 72, 96 and 120 groups uses 24 seeds. These differ from the earlier Note 20 controls. |
| `rescue.csv` and `rescue-keys.json.gz` | Final method and one random start with the same repair procedure. This panel reuses the 96 follow-up block cases and the 144 controls. The 120 fresh block systems have 768 or 3,072 groups and 1, 4, 8, 16, 32 or 64 exchanges, with ten seeds per combination. |
| `misses.csv` | First failure on each of the 31 fresh misses. Twenty exceeded the 12-bit cap, eight had no Boolean point and three were inconsistent over the field. |
| `checks.txt` and other `*-keys.json.gz` files | Finite checks, auxiliary witnesses and reference solutions. |

The final method solved 89 of 120 fresh block cases, including 48 recovered by local descent. A single random start solved zero. On the randomized controls the results reversed, with zero versus 121 of 144. Separate reference procedures verified keys for all these cases. The fresh block reference uses construction information. The controls use a branching reference. The two panels have different size distributions.

## Code map

- `families.py` generates the group inputs. Randomized controls begin with `three(n//3)` and attempt `16*n` incidence exchanges that preserve degree and pair uniqueness. We make no uniform sampling claim. The experiment drivers specify the seeds, ordering and perturbations.
- `prior/` contains the required Note 20 code and reference hashes. `lifts.py` regenerates the larger signed formulas from seeds, runs group discovery and verifies the local proof trees before reducing complementary clauses to NAE triples. The raw input hashes cover signed 32-bit triples. Group hashes cover the serialized `.nae` files with LF endings.
- `method.py` exposes three stages. `baseline` uses the cut test, `transfer.py` and `algebra.py`. `structural` adds `exceptions.py` and `near.py`. `decide` adds `distance.py` for local descent and bounded repair.
- `trials.py`, `stress.py` and `finaltest.py` reproduce the successive experiment panels. `check.py` checks counts and certificates. `review.py` examines failed local systems. `storage.py` and `replay.py` manage files and comparisons.

## Optional document rebuild

The paper and proof index are ready to open. Rebuilding the PDF uses ReportLab and Matplotlib, plus Inter and DM Mono fonts. Set `LOCKLAB_FONTS` to a directory containing `Inter_400Regular.ttf`, `Inter_700Bold.ttf` and `DMMono_400Regular.ttf`. The Linux fallback uses DejaVu. The index uses Pandoc and native MathML.

```sh
python -B paper.py rebuilt.pdf
pandoc THEORY.md -s -f markdown+tex_math_dollars -t html5 --mathml --toc --toc-depth=2 --metadata lang=en --metadata pagetitle="LockLab Note 21 | Proof index and mathematical appendix" --include-in-header proof-style.html -o rebuilt.html
```
