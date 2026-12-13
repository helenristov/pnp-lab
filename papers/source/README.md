# Typesetting the three notes

The [PDFs](../) are ready to read. Use this directory only to edit or render the notes. The narrative, illustrations, tables and citations are specified in the three Python files. The numbers in the layouts are fixed text. To recompute the measurements separately, run [verify.py](../../verify.py) with `--full`.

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
```

The scripts write four, five and six pages respectively into `papers/build/`. They leave the published PDFs intact. PDF metadata, compression and file hashes can vary between builds.
