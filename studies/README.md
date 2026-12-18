# LockLab · Reproducing Notes 32–35

[Flagship solvers](../solvers/) · [Claim review addendum](REVIEW.md) · [Checksums](SHA256SUMS) · [Roadmap](../ROADMAP.md)

The papers combine eight reports. Each ZIP preserves its original source, input data or generators, methods and recorded results. The HTML reports are standalone downloads. Some reports describe the repository before publication. The validation in Note 32 also tests the Note 33 budget change.

| Paper | Original report | Package | Check inside its extracted directory |
|---|---|---|---|
| [32](../papers/LockLab-Note-32.pdf) | [Rewrite selection](32/LockLab-Note-32.html) | [ZIP](32/LockLab-Note-32.zip) | `python -B check.py` |
| [32](../papers/LockLab-Note-32.pdf) | [New panels and cost of recognition](32/LockLab-Validation.html) | [ZIP](32/LockLab-Validation.zip) | `python -B analyze.py` |
| [33](../papers/LockLab-Note-33.pdf) | [Representation sensitivity](33/LockLab-Note-33.html) | [ZIP](33/LockLab-Note-33.zip) | `python -B summarize.py` |
| [33](../papers/LockLab-Note-33.pdf) | [Repair trace and order effects](33/LockLab-Note-33-Trace.html) | [ZIP](33/LockLab-Note-33-Trace.zip) | `python -B checks.py` |
| [34](../papers/LockLab-Note-34.pdf) | [External SATLIB comparison](34/LockLab-External-Benchmark.html) | [ZIP](34/LockLab-External-Benchmark.zip) | `python -B analyze.py` |
| [34](../papers/LockLab-Note-34.pdf) | [PRET, parity learning and Native](34/LockLab-Parity-Review.html) | [ZIP](34/LockLab-Parity-Review.zip) | `python -B aggregate.py` |
| [34](../papers/LockLab-Note-34.pdf) | [AIM diagnosis and Native+](34/LockLab-AIM-Timeout.html) | [ZIP](34/LockLab-AIM-Timeout.zip) | `python -B certificate.py` |
| [35](../papers/LockLab-Note-35.pdf) | [Fresh benchmark and confirmation](35/LockLab-Fresh-Benchmark.html) | [ZIP](35/LockLab-Fresh-Benchmark.zip) | `python -B analyze.py` |

## Verify saved evidence

From the repository root run `python -B studies/check.py` with Python 3.12. It checks the PDF and ZIP hashes, internal file manifests and flagship sources, then counts completions from both AIM passes and the initial, replay and confirmation logs. This checks consistency with the recorded labels. A separate RUP checker in the AIM package verifies the target contradiction.

## Recompute the latest tables

On Linux with Python 3.12, g++, Python headers and unzip, use a disposable directory. Run from the repository root.

```sh
work=$(mktemp -d)
unzip -q studies/35/LockLab-Fresh-Benchmark.zip -d "$work"
cd "$work"
sha256sum -c SHA256SUMS
python -m venv .venv
. .venv/bin/activate
python -m pip install -r versions.txt
python -B check_inputs.py
python -B analyze.py
python -B follow_summary.py
```

## Repeat the measurements

Continue inside the disposable directory. These commands move the archived trial CSVs out of the scoring paths before new measurements. The harness uses up to seven pinned CPUs. Hardware, process scheduling and time limits can change outcomes.

```sh
mkdir original original/followup
mv worker*.csv original/
mv followup/worker*.csv original/followup/
python -B bench.py
python -B replay.py
python -B analyze.py
python -B follow_summary.py
```

The [runner](35/bench.py), [replay](35/replay.py), [initial scorer](35/analyze.py) and [follow-up scorer](35/follow_summary.py) are also available for inspection here. Use the ZIP for their adjacent inputs and dependencies.

## Read the logs

**Fast** means Native and **Wide** means Native+. A case counts only if all three calls finish correctly. Each has one CPU second. Elapsed times include input conversion, solving and SAT model checking. A timeout contributes 2,000 ms to penalized means. Shared means cover only cases all four completed. No timeout counts as UNSAT.

- [Native comparison](34/native.csv) and [AIM comparison](34/aim.csv) are separate studies on the same 657 formulas. The latter reports two passes.
- [Initial scores](35/initial.csv) cover 208 formulas. [Follow-up scores](35/confirmation.csv) separate 12 replays from 24 additional formulas. The SAT and UNSAT rows subdivide those 24.
- [Note 35](../papers/LockLab-Note-35.pdf) gives the dataset sources, selection procedure, solver versions and limitations. These measurements were made within LockLab. Independent replication is outstanding.
