# Typesetting the four notes

The [PDFs](../) are ready to read. Use this directory only to edit or render the notes. The four Python files specify the narrative, illustrations, tables and citations. Notes 01–03 use fixed values in the layouts. [Note 04](safe_groups.py) also reads the six-dial block definition and the saved [threshold, transformation and sample data](../../experiments/safe-groups/results/). To recompute the measurements separately, run [verify.py](../../verify.py) with `--full`.

## Optional build

Use Python 3.12 and ReportLab 4.4.9. Install the following **static TrueType** fonts under `papers/fonts/`, or point the `PNP_FONTS` environment variable to their parent directory. The loader also searches `/usr/share/fonts/truetype`. The fonts are external dependencies and are unnecessary for the SAT experiments.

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
python papers/source/orientation.py
python papers/source/algebra.py
python papers/source/safe_dial.py
python papers/source/safe_groups.py
```

The scripts write four, five, six and six pages respectively into `papers/build/`. They leave the published PDFs intact. PDF metadata, compression and file hashes can vary between builds.
