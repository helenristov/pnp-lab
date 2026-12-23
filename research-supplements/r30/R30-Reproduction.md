# LockLab R30 independent replay — December 22, 2026

Sources:
- https://doi.org/10.5281/zenodo.25169808 (replay ZIP MD5 e33f5b049bc14ac31f30456b19221bfd)
- https://github.com/helenristov/pnp-lab/issues/1
- https://github.com/helenristov/pnp-lab/commit/7c5cbdcec292effe2f6a905e33349ed1f6cf6798

Reproduce with Python 3.12 and g++ 14.2 or compatible tools. In the directory containing verify_r30.py:

```sh
git clone https://github.com/helenristov/pnp-lab.git repo
git -C repo checkout 7c5cbdcec292effe2f6a905e33349ed1f6cf6798
curl -fL 'https://zenodo.org/records/25169808/files/pnp_lab_crossbench_replay.zip?download=1' -o replay.zip
md5sum replay.zip
unzip replay.zip -d replay
python3 -BS repo/solvers/scc/build_backend.py
python3 -B verify_r30.py
```

The script compares independently parsed inputs and independently computed metrics against all nine archived JSON rows. It replays the historic degree-3 and probe computations; enumerates every assignment for each R30 instance; compares all returned binary formulas on every assignment; verifies resolution sources and both UNSAT implication paths; and checks decision-only outcomes. The original scripts used for replay are under experiments/safe-dial and unchanged since the December 13 commit. The legacy CLI parses --strict but passes it only to the explicit panel branch. Its automatic probe call is ordinary probing. An explicit strict empty-panel check yields UNKNOWN on the three SAT R30 cases and contradiction on q63_G.

Timings reflect 301 warmed solve calls per solver/backend/input, sequential loops, excluding parsing, imports, build and subprocess startup. They measure this machine and these four unusually structured small formulas only. The legacy timed call is probe.probe(n, rows), the same function called by the original CLI without --panel. The block28 table elimination was replayed; its full bounded-probe scan was not rerun. No repository files were changed or posted.
