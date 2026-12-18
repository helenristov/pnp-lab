# LockLab · Revised SAT studies

[Collected edition (258 pages)](LockLab-Full-Studies.pdf) · [Research overview](../README.md) · [Original editions](../archive/) · [Cross-study review](LockLab-Cross-Check.pdf)

[Original reports, source and results](#reproduction) · [Review addendum](REVIEW.md) · [Papers by focus area](../README.md#research-papers)

Each numbered PDF opens with a summary. Notes 23–25, 27 and 28 were typeset from Markdown. Notes 32–35 combine eight reports, available individually below. Note 31 is reserved for independent proof review.

| Note | Revised study | Pages |
|---|---|---:|
| 01 | [Variable complementation and the all-ones assignment](LockLab-Note-01.pdf) | 5 |
| 02 | [Boolean polynomial encodings of 3-CNF](LockLab-Note-02.pdf) | 6 |
| 03 | [Forced literals under bounded probing](LockLab-Note-03.pdf) | 7 |
| 04 | [Autarkies and partial assignments with extensions](LockLab-Note-04.pdf) | 7 |
| 05 | [Binary implications and signed equivalence](LockLab-Note-05.pdf) | 7 |
| 06 | [Satisfiability-preserving restrictions via model repair](LockLab-Note-06.pdf) | 7 |
| 07 | [Proof search on 41 unresolved instances](LockLab-Note-07.pdf) | 6 |
| 08 | [Conditional XOR repairs and fixed query sets](LockLab-Note-08.pdf) | 7 |
| 09 | [Exact query complexity for a restricted repair family](LockLab-Note-09.pdf) | 10 |
| 10 | [Description length versus discovery of model repairs](LockLab-Note-10.pdf) | 12 |
| 11 | [Certifying single-variable overwrites](LockLab-Note-11.pdf) | 6 |
| 12 | [Decision-tree depth for overwrite certificates](LockLab-Note-12.pdf) | 9 |
| 13 | [Unified inference and complete branching](LockLab-Note-13.pdf) | 7 |
| 14 | [Rank bounds for reductions to 2-SAT](LockLab-Note-14.pdf) | 9 |
| 15 | [Reusing subproblems through boundary tables](LockLab-Note-15.pdf) | 9 |
| 16 | [Coordinated substitutions and elimination width](LockLab-Note-16.pdf) | 10 |
| 17 | [Model recovery and the proof cost of substitution](LockLab-Note-17.pdf) | 11 |
| 18 | [Affine exception spaces and residual model counts](LockLab-Note-18.pdf) | 11 |
| 19 | [Information lost by parity summaries](LockLab-Note-19.pdf) | 12 |
| 20 | [Recognizing variable groups under balanced occurrences](LockLab-Note-20.pdf) | 10 |
| 21 | [Counting models in a quotient constraint system](LockLab-Note-21.pdf) | 10 |
| 22 | [Screening constraints before elimination](LockLab-Note-22.pdf) | 10 |
| 23 | [Pairwise probing on sparse and structured formulas](LockLab-Note-23.pdf) | 4 |
| 24 | [Search reduction versus total CPU time](LockLab-Note-24.pdf) | 3 |
| 25 | [Unified-256-Adaptive on a mixed benchmark](LockLab-Note-25.pdf) | 5 |
| 26 | [Internal audit of the resolution separation](LockLab-Note-26.pdf) | 7 |
| 27 | [Equivalence substitution on cycles and wheel graphs](LockLab-Note-27.pdf) | 3 |
| 28 | [Ablation study of structural inference in Adaptive](LockLab-Note-28.pdf) | 5 |
| 29 | [Encoding sensitivity under equality constraints](LockLab-Note-29.pdf) | 4 |
| 30 | [Equivalence substitution and recovery of parity structure](LockLab-Note-30.pdf) | 6 |
| 32 | [When should a SAT solver rewrite a formula?](LockLab-Note-32.pdf) | 7 |
| 33 | [Representation, resolution and search order](LockLab-Note-33.pdf) | 8 |
| 34 | [From Adaptive to Native and Native+](LockLab-Note-34.pdf) | 11 |
| 35 | [Do the flagship solvers generalize?](LockLab-Note-35.pdf) | 5 |

Legacy filenames remain available for earlier citations and checksum verification. The numbered PDFs above are the current edition.

## Reproduction

[Flagship solvers](../solvers/) · [Claim review addendum](REVIEW.md) · [Checksums](SHA256SUMS) · [Roadmap](../ROADMAP.md)

The papers combine eight reports. Each ZIP preserves its original source, input data or generators, methods and recorded results. The HTML reports are standalone downloads. Some reports describe the repository before publication. The validation in Note 32 also tests the Note 33 budget change.

| Paper | Original report | Package | Check inside its extracted directory |
|---|---|---|---|
| [32](LockLab-Note-32.pdf) | [Rewrite selection](LockLab-Note-32.html) | [ZIP](LockLab-Note-32.zip) | `python -B check.py` |
| [32](LockLab-Note-32.pdf) | [New panels and cost of recognition](LockLab-Validation.html) | [ZIP](LockLab-Validation.zip) | `python -B analyze.py` |
| [33](LockLab-Note-33.pdf) | [Representation sensitivity](LockLab-Note-33.html) | [ZIP](LockLab-Note-33.zip) | `python -B summarize.py` |
| [33](LockLab-Note-33.pdf) | [Repair trace and order effects](LockLab-Note-33-Trace.html) | [ZIP](LockLab-Note-33-Trace.zip) | `python -B checks.py` |
| [34](LockLab-Note-34.pdf) | [External SATLIB comparison](LockLab-External-Benchmark.html) | [ZIP](LockLab-External-Benchmark.zip) | `python -B analyze.py` |
| [34](LockLab-Note-34.pdf) | [PRET, parity learning and Native](LockLab-Parity-Review.html) | [ZIP](LockLab-Parity-Review.zip) | `python -B aggregate.py` |
| [34](LockLab-Note-34.pdf) | [AIM diagnosis and Native+](LockLab-AIM-Timeout.html) | [ZIP](LockLab-AIM-Timeout.zip) | `python -B certificate.py` |
| [35](LockLab-Note-35.pdf) | [Fresh benchmark and confirmation](LockLab-Fresh-Benchmark.html) | [ZIP](LockLab-Fresh-Benchmark.zip) | `python -B analyze.py` |

### Verify saved evidence

From the repository root run `python -B papers/check.py` with Python 3.12. It checks the PDF and ZIP hashes, internal file manifests and flagship sources, then counts completions from both AIM passes and the initial, replay and confirmation logs. This checks consistency with the recorded labels. A separate RUP checker in the AIM package verifies the target contradiction.

### Recompute the latest tables

On Linux with Python 3.12, g++, Python headers and unzip, use a disposable directory. Run from the repository root.

```sh
work=$(mktemp -d)
unzip -q papers/LockLab-Fresh-Benchmark.zip -d "$work"
cd "$work"
sha256sum -c SHA256SUMS
python -m venv .venv
. .venv/bin/activate
python -m pip install -r versions.txt
python -B check_inputs.py
python -B analyze.py
python -B follow_summary.py
```

### Repeat the measurements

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

The [runner](bench.py), [replay](replay.py), [initial scorer](analyze.py) and [follow-up scorer](follow_summary.py) are also available for inspection here. Use the ZIP for their adjacent inputs and dependencies.

### Read the logs

**Fast** means Native and **Wide** means Native+. A case counts only if all three calls finish correctly. Each has one CPU second. Elapsed times include input conversion, solving and SAT model checking. A timeout contributes 2,000 ms to penalized means. Shared means cover only cases all four completed. No timeout counts as UNSAT.

- [Native comparison](native.csv) and [AIM comparison](aim.csv) are separate studies on the same 657 formulas. The latter reports two passes.
- [Initial scores](initial.csv) cover 208 formulas. [Follow-up scores](confirmation.csv) separate 12 replays from 24 additional formulas. The SAT and UNSAT rows subdivide those 24.
- [Note 35](LockLab-Note-35.pdf) gives the dataset sources, selection procedure, solver versions and limitations. These measurements were made within LockLab. Independent replication is outstanding.
