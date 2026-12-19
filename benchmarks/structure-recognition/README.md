# Mathematical structure recognition · Notes 28–30

Each archive includes the study source, input data, results, saved keys, checksums and instructions for a fresh run. The archives preserve the original filenames and directory structure.

| Study | Report | Complete package | Results |
|---|---|---|---|
| 28 · Which features help Adaptive? | [Report](../../research-notes/LockLab-Note-28.pdf) | [LockLab-28.zip](LockLab-28.zip) | [Coverage and splits](results.csv) · [elapsed replay](elapsed.csv) |
| 29 · What changes when equations are hidden? | [PDF](../../research-notes/LockLab-Note-29.pdf) | [LockLab-29.zip](LockLab-29.zip) | [Concealment levels](note29-results.csv) |
| 30 · Can the solver recognize equivalent dials? | [PDF](../../research-notes/LockLab-Note-30.pdf) | [LockLab-30.zip](LockLab-30.zip) | [Experimental adapter and paired results](../unified-256-rewrite/) |

## Check the original runs

From this directory on Linux or WSL with Python 3.12, extract into a fresh temporary directory. Normal Python assertions must be enabled.

```sh
work=$(mktemp -d)
for n in 28 29 30; do
  python -m zipfile -e "LockLab-$n.zip" "$work"
  (cd "$work/LockLab-$n" && sha256sum --quiet -c SHA256SUMS)
done
(cd "$work/LockLab-28" && python -B check.py)
(cd "$work/LockLab-29" && python -B check.py)
(cd "$work/LockLab-30" && PYTHONPATH=. python -B reference/verify29.py && python -B verify30.py && python -B audit.py)
```

The checks validate saved answers against reference labels and recheck SAT witnesses. They do not regenerate proof traces for every UNSAT answer. Use the extracted READMEs for live benchmarks. Compare timings within each run. For Note 28 use elapsed.csv because the process clock registered zero for many short calls. Note 29 reuses the 80 parity controls from Note 28. Note 30 reruns those panels. Adding their counts would overstate the independent evidence.
