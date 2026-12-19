# Unified-256-Adaptive with the experimental equality rewrite

[Note 30](../../research-notes/LockLab-Note-30.pdf) · [Full study ZIP](../structure-recognition/LockLab-30.zip) · [Reference configuration](../unified-256-adaptive/)

This optional Python adapter runs the earlier [signed equality rewrite](../unified/bounds.py) before the frozen Adaptive engine. It expands a returned key and checks the original clauses. Use `rewrite=False` to run the control. The default Unified executable and the Note 25 configuration are unchanged.

The rewrite recovered every missed Note 29 representation. On the broader Note 28 panel it added 24.4% to mean elapsed time without gaining a completion. The tables report [Note 29 pairs](main-summary.csv), [location sensitivity](location-summary.csv) and [Note 28 controls](controls-summary.csv). A and R denote Adaptive and Rewrite. Timings are means of per-input median wall times on common completions.

## Run the packaged comparison

From this directory on Linux with Python 3.12 and g++ supporting C++17, run the following command. The driver reads the existing example before compiling the engine.

```sh
python -B - <<'PY'
from adapter import Adapter, locklab
n, clauses = locklab.read('../unified-256/examples/mixed.cnf')
engine = Adapter()
for enabled in (False, True):
    result = engine.solve(n, clauses, rewrite=enabled)
    print(enabled, result['status'], result['merges'], result['splits'])
PY
```

The adapter expects normalized clauses with at most three distinct variable IDs per clause, 1–256 variables and up to 100,000 clauses. The standalone API has no timeout. For timed trials, extract the complete ZIP and follow its README. The solver snapshot, build helpers and legacy snippets here are the versions used in the study.
