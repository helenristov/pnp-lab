# Typesetting the nineteen notes

The [PDFs](../) are ready to read. [Notes 01–05](#notes-01-to-05), [Note 07](#note-07), [Note 08](#note-08), [Note 09](#note-09), [Notes 10–11](#notes-10-and-11), [Note 12](#note-12), [Note 13](#note-13), [Notes 14–17](#notes-14-to-17) and [Notes 18–19](#notes-18-and-19) use ReportLab. [Note 06](#note-06) uses LaTeX. Use this directory only to edit or render the notes. The Python renderers for Notes 01–05 specify the narrative, illustrations, tables and citations. Notes 01–03 use fixed values in the layouts. [Note 04](safe_groups.py) also reads the six-dial block definition and the saved [threshold, transformation and sample data](../../experiments/safe-groups/results/). [Note 05](hidden_links.py) loads the [paired measurements](../../experiments/hidden-links/results/trials.json) and checks both paths against the [recorded deductions](../../experiments/hidden-links/results/shuffled1152.json). A separate [Markdown edition](../Hidden-Links.md) adds the first arrow’s six original clauses. To recompute the measurements separately, run [verify.py](../../verify.py) with `--full`.

## Notes 01 to 05

Use Python 3.12 and ReportLab 4.4.9. Install the following **static TrueType** fonts under `research-notes/fonts/`, or point the `PNP_FONTS` environment variable to their parent directory. The loader also searches `/usr/share/fonts/truetype`. The fonts are external dependencies and are unnecessary for the SAT experiments.

| Family | Faces |
| --- | --- |
| Lora | Regular, Bold, Italic |
| IBM Plex Sans | Regular, Bold, Italic |
| DM Mono | Regular |
| DejaVu Sans | Regular, Bold |

[typeset.py](typeset.py) lists accepted filenames. Subdirectories are fine. Font versions and metrics can affect line breaks.

From the repository root, with your preferred virtual environment active, run

```sh
python -m pip install reportlab==4.4.9
python research-notes/source/orientation.py
python research-notes/source/algebra.py
python research-notes/source/safe_dial.py
python research-notes/source/safe_groups.py
python research-notes/source/hidden_links.py
```

The scripts write four, five, six, six and six pages respectively into `research-notes/build/`. They leave the published PDFs intact. PDF metadata, compression and file hashes can vary between builds.

## Note 06

[Finding Safe Choices in 3-SAT](../Branch-Repair.pdf) has a [LaTeX manuscript](branch-repair/Branch-Repair.tex) and an optional [finishing script](branch-repair/finish.py). Run these commands from the repository root with TeX Live installed. The first two LaTeX passes produce a readable PDF with bookmarks. The final command adds page headers and numbers.

```sh
python -c "from pathlib import Path; Path('research-notes/build').mkdir(exist_ok=True)"
pdflatex -halt-on-error -output-directory=research-notes/build -jobname=plain research-notes/source/branch-repair/Branch-Repair.tex
pdflatex -halt-on-error -output-directory=research-notes/build -jobname=plain research-notes/source/branch-repair/Branch-Repair.tex
python -m pip install reportlab pymupdf
python research-notes/source/branch-repair/finish.py research-notes/build/plain.pdf research-notes/build/Branch-Repair.pdf
```

These tools are optional. The [experiment](../../experiments/branch-repair/) runs with the Python standard library alone.

## Note 07

[Where the 41 Locks Stalled](../Examining-41-Locks.pdf) uses [proof_gaps.py](proof_gaps.py) and the [41-key table](../../experiments/proof-gaps/results/41-Lock-Keys.csv). The script checks the 22 repair completions, the two call totals and the final pair in the worked example. It reads the printed key from the table. The other figures and narrative are part of the manuscript.

Use Python 3.12 and ReportLab 4.4.9. Supply static Lato Regular and Bold, Lora Regular and Bold, DejaVu Sans Regular and DejaVu Sans Mono Regular in the font locations described above. These commands write `research-notes/build/Examining-41-Locks.pdf` without modifying the published copy.

```sh
python -m pip install reportlab==4.4.9
python research-notes/source/proof_gaps.py
```


## Note 08

[One Safe Turn](../One-Safe-Turn.pdf) is a six-page illustrated report. The [renderer](one_safe_turn.py) contains the diagrams, certificate, results and text. From the repository root, use the ReportLab and static fonts described under [Notes 01 to 05](#notes-01-to-05).

```sh
python research-notes/source/one_safe_turn.py
```

The output is `research-notes/build/One-Safe-Turn.pdf`. To verify the underlying data separately, run `python experiments/conditional-repairs/check.py`. See the [full audit instructions](../../experiments/conditional-repairs/) to regenerate the results.

## Note 09

[The Information Cost of a Safe Turn](../Safe-Turn-Bounds.pdf) uses [safe_turn_bounds.py](safe_turn_bounds.py) for its nine pages, including the adaptive tree and core truth table. Use the ReportLab and font setup above. Render from the repository root.

```sh
python research-notes/source/safe_turn_bounds.py
```

The renderer writes `research-notes/build/Safe-Turn-Bounds.pdf` and leaves the published copy unchanged. The figures and counts are part of the manuscript. Reproduce the evidence separately with `python experiments/safe-turns/check.py`.

## Notes 10 and 11

The revised [compact repair paper](../Compact-Repairs.pdf) has 11 pages, including the 0101 example and the 130 missed turns. [The 130 Missed Repairs](../The-130-Missed-Repairs.pdf) follows up on those cases in five pages. Both renderers use the ReportLab and static font setup described above.

```sh
python research-notes/source/compact_repairs.py
python research-notes/source/missed_repairs.py
```

The sources [compact_repairs.py](compact_repairs.py) and [missed_repairs.py](missed_repairs.py) write to `research-notes/build/`. Their tables are part of the manuscript. Use the [Note 10](../../RUNNING.md#run-compact-repairs) and [Note 11](../../RUNNING.md#run-the-130-missed-repairs) commands to regenerate the underlying data separately.

## Note 12

[How Deep Is a Safe Turn?](../Safe-Turn-Depth.pdf) has eight pages. Its [renderer](safe_turn_depth.py) uses the same fonts and ReportLab version as the other Python renderers above. Run from the repository root.

```sh
python research-notes/source/safe_turn_depth.py
```

The output goes to `research-notes/build/Safe-Turn-Depth.pdf`. The proof outline and numbers form part of the manuscript. See the [full proof](../../experiments/depth/proofs.md) and [reproduction instructions](../../RUNNING.md#run-the-depth-experiment) to check the evidence separately. The standalone ZIP has a self-contained renderer that reads fonts from `FONT_ROOT`.

## Note 13

[How many choices remain?](../LockLab-Unified.pdf) uses the same fonts and ReportLab installation as Notes 01–05. The [renderer](unified.py) reads the archived study, ten-way ranking and stress results in [benchmarks/unified](../../benchmarks/unified/). Rebuild the six pages from the repository root.

```sh
python -B research-notes/source/unified.py
```

The output is `research-notes/build/LockLab-Unified.pdf`. The [mathematical supplement](../../benchmarks/unified/bound.md) gives the complete recurrence and the proposed bound.

## Notes 14 to 17

The renderers for Notes 14–17 live beside the experiments whose data they read. Use the fonts above and ReportLab. Run from the repository root.

```sh
python -B experiments/choices/paper.py
python -B experiments/repetition/paper.py
python -B experiments/interfaces/paper.py
python -B experiments/safe-moves/paper.py
```

Each renderer writes to the corresponding experiment’s `build/` directory. The archived PDFs are in [papers](../). The [combined report](../../experiments/combined/) links the four mathematical appendices, raw evidence and commands for checking the underlying runs.

## Notes 18 and 19

Use Python 3.12, ReportLab and Matplotlib. Point `LOCKLAB_FONTS` at a directory containing `Inter_400Regular.ttf`, `Inter_700Bold.ttf` and `DMMono_400Regular.ttf`. From the repository root, the following commands write to a separate build directory for each study.

```sh
python -B experiments/exception-choices/paper.py
python -B experiments/overlapping/paper.py
```

The published papers are [Note 18](../LockLab-Exception-Choices.pdf) and [Note 19](../LockLab-Overlapping.pdf). The longer [Note 18](../../experiments/exception-choices/THEORY.md) and [Note 19](../../experiments/overlapping/THEORY.md) proof appendices are Markdown. In either study folder, `python -B proof_reader.py` uses Pandoc to rebuild the local MathML reading copy.
