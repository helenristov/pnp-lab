# Boolean Lock Lab · Note 22

**Which equations should wait?** Research draft, 15 December 2026.

- [Illustrated paper](../../research-notes/LockLab-Note-22.pdf) for the summary and full paper.
- [Offline proof index with a live key](LockLab-Screening-Proofs.html) for the worked example, proposed bounds, proofs, limits and sources. Download and open it locally if scripts are disabled in the preview. No network or installation is required for the demonstration.
- [Mathematical appendix in Markdown](THEORY.md) for the same proofs without the demonstration.

### What changed

Before solving any field equations, score each triple by the number of its pairs that have a second common neighbor. Select triples with at least two supported pairs. Only those triples initially join components. After coloring each local system, choose opposite Boolean values on two vertices of each selected row and keep the third flexible. All rows are checked. The method can return `SAT` or `OPEN`. Open includes both unsupported inputs and failed restrictions.

On the 120 fresh altered examples, the median largest selected system fell from 288 groups to 12. The new procedure found 120 keys and the previous procedure found 92. The first pass deferred 98.5% of modified rows, but only 6.95% of deferred rows were modified. This screen is intended to find useful local structure. It is unreliable as an edit classifier.

On the clean family with $n=96h$ groups, the proposed sharp maximum number of independently free group coordinates is $30h$. The 3,072-group example has a checked 960-star template. The larger product of compatible choices contains $2^{928}3^{64}$ distinct keys. These are group coordinates, each expanded to 81 signed physical copies.

A random walk also found a key on all 534 test inputs. The tables below report coverage. They establish no speed advantage. The package does not modify Unified or claim a proof of P versus NP.

## Quick start

Use CPython 3.12 with assertions enabled, from the extracted folder. These commands need only the Python standard library. The optional first command uses Linux checksum tools.

```sh
sha256sum -c --quiet SHA256SUMS.txt
python -B replay.py --quick
python -B solve.py results/earlier-miss.nae
python -B solve.py results/no-support.nae
python -B cube.py old/weave-32.nae my-template.txt
```

The prior miss should yield a key. The low-support example should yield `OPEN` despite having an easy key. The cube procedure should find 960 free groups. Optional output filenames must be new. To save a key with its decisions, append a new JSON filename to a `solve.py` command.

A `.nae` file starts with `n m`, followed by exactly `m` triples of distinct zero-based IDs. Each triple must contain both bit values. Zero is an ID. Do not use DIMACS terminators. For example, the key `0101` satisfies this input.

```text
4 2
0 1 2
1 2 3
```

### Reproduce all experiments

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -B replay.py
```

The full run includes the signed lift and uses NumPy 2.3.5. Tested on Linux with CPython 3.12.16. Allow several minutes and enough memory for a 6.6-million-row array plus intermediate copies. Set `WORKERS=1` to lower the concurrency of the experiment drivers. The program regenerates results in temporary storage and compares each file to the saved copy. All 26 outputs matched byte for byte after decompression in a second run of the component scripts. Source hashes for the new solver at the start of the fresh runs are in `FROZEN.txt`. `SHA256SUMS.txt` covers the package except itself.

### Provenance and results

All five panels are synthetic. All 534 inputs have checked satisfying keys. The 120 fresh locks use new seeds on the same construction as the 120 development examples. They test generalization within that distribution.

| Results basename | Input source | Note 21 | Note 22 | One random walk |
|---|---|---:|---:|---:|
| `prior` | Note 21's 120 altered block systems, including 31 earlier misses used in development | 89 | 120 | 120 |
| `new` | 120 new altered blocks, no key-preservation condition | 92 | 120 | 120 |
| `density` | 120 new altered blocks with a known key preserved | 19 | 90 | 120 |
| `small` | Note 21's 144 randomized controls, 24 through 120 variables | 0 | 17 | 144 |
| `large` | 30 new randomized controls with 768, 3,072 or 6,144 variables | 0 | 0 | 30 |

- `panels.py` gives the seed formulas and panel sizes. `data.py` regenerates Note 21's switches by testing only affected pairs. Every reused input and prior main key is compared with its saved record. `old/families.py` generates all base instances. Helpers log the edited rows and construction only for reference checks. Neither solver receives the seed, row labels or planted key.
- Each switch exchanges two incidences in previously unused rows, preserving degree four and pair uniqueness. The fresh panel uses 1, 4, 8, 16, 32 and 64 switches at each of 768 and 3,072 groups, with ten seeds per setting. The density panel changes 1/32, 1/16, 1/8 and 1/4 of rows at three sizes. It restricts swaps to equal bits of a known key. Both panels shuffle variable IDs, row order and within-row order.
- Randomized controls start with a regular three-partite system, then attempt `16*n` incidence switches. There is no uniformity claim. The independent random walk uses the same rule on all panels, including the larger controls that have no generator-supplied witness. Columns labeled `ref` describe a separate reference available during the first five panel runs. The walk was added afterward. Two impossible locks and the shift counterexamples are separate from the coverage tables.
- `results/*.csv` contains the labels and metrics. Matching `.json.gz` logs hold solver keys, attempted maps, selected opposite pairs and reference keys where available. In the main tables `max_size` and `old_max` are the largest selected components. `max_d` records the first-pass local dimension even when over cap. `q` is the largest cover in the successful map, or the smallest available width after a miss. Empty cells indicate an inapplicable measurement. All hashes of group inputs cover the serialized zero-based triples in original order with LF endings.
- `ablate.py` tests alternative choices on the same fresh inputs. Its `previous` column means the old row mask with the new downstream algorithm. `norest` omits the matching step, `onepass` keeps just the first map and `static` omits color improvement. The six comparisons share inputs and must not be added to the sample count.
- `obstruction.py` saves disjoint triples within single residual components for 180 attempts on the 30 hardest density cases. `packing.json.gz` uses signed, one-based residual literal IDs. `walk.py` is a separate mixed random walk with a ten-flips-per-variable total budget. `audit.py` checks the stored keys directly on regenerated inputs. Its 2,111 witness checks include repeated input cases and overlapping solutions across methods.

### Mathematical evidence

- `screen.py` handles support, local elimination and flexible colors. `solve.py` tries up to six maps. `residual.py` handles parity, private variables, alternating paths, a greedy cover and exact 2-SAT completion within that cover. The given cap can cause `OPEN` even on solvable locks.
- `cube.py` recovers the clean-family partial assignment directly from the quotient. `upper.py` independently enumerates the local upper-bound cases. `verify.py` checks 1,200 tiny signed substitutions against exhaustive enumeration, two impossible locks, damaged certificates, ten clean constructions through 49,152 groups, and a family with no supported rows. See `results/upper.txt` and `results/checks.txt`.
- `old/weave-32.nae` and `old/aliases.json.gz` are the original Note 21 quotient and the signed mapping and orientation extracted from its saved proofs. `liftcheck.py` regenerates the complete signed input and checks both its original SHA-256 digest and the symbolic expansion. It reuses the earlier alias discovery. `results/free-960.txt` is the group template, `cube-32.json.gz` is the product certificate, and `expanded.txt` is one physical key. Each star specifies a completely independent bit within this template.
- `old/` also includes the relevant Note 21 code, saved development rows and witness material. It is a reproduction dependency. The full mathematical assumptions and bibliography are in the appendix.

### Optional publishing tools

The included documents are ready to open. To rebuild them, use Pandoc for the offline index, ReportLab and Matplotlib for the paper, and Node for the optional test of the inline JavaScript. The test uses a minimal DOM harness and covers all 960 individual flips, all-zero and all-one settings, shuffle and table-of-contents targets.

```sh
python -B index.py rebuilt.html
node test-demo.cjs rebuilt.html
python -B paper.py rebuilt.pdf
```

The PDF builder uses Inter and DM Mono. Point `LOCKLAB_FONTS` at a directory containing `Inter_400Regular.ttf`, `Inter_700Bold.ttf` and `DMMono_400Regular.ttf`. The Linux fallback is DejaVu. The document rebuild is separate from the research replay.

