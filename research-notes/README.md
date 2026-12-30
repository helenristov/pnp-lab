# LockLab · Research notes

[Research papers](../research-papers/) · [Historical supplements](../research-supplements/) · [Collected edition (324 pages)](LockLab-Full-Studies.pdf) · [Research overview](../README.md) · [Original editions](../archive/) · [Cross-study review](LockLab-Cross-Check.pdf)

[Originality shortlist](LockLab-Originality-Shortlist.pdf) · [Original reports, source and results](#reproduction) · [Review addendum](REVIEW.md) · [Papers by focus area](../README.md#research-papers)

## New research and reviews

The library contains **44 numbered studies and three reviews**. [Working paper 01](../research-papers/01/) develops the residual-rank results from Notes 42 and 44–46. [Working paper 02](../research-papers/02/) extends the Projective 3-SAT construction in Note 03. [Working paper 03](../research-papers/03/) traces the construction of Unified and Native through Notes 13, 25 and 34–35. [Working paper 04](../research-papers/04/) develops Note 17 and its proof audit in Note 26, separating model recovery from the cost of certifying a first substitution. [Working paper 05](../research-papers/05/) builds on Notes 40–41 with a sharp gap in model counts and explains the connection between satisfiability and P versus NP. [Working paper 06](../research-papers/06/) checks the model repairs in Unified and Native and proves polynomial bounds for pure 2-SAT and certified 3-SAT inputs in [Unified-SCC and Native-SCC](../solvers/scc/). [Working paper 07](../research-papers/07/) establishes modeled fallback UNSAT soundness; [Working paper 08](../research-papers/08/) studies restricted repair families; [Working paper 09](../research-papers/09/) adds Studies 30–42 on conditional verification and the [remaining production obligations](../research-papers/09/studies/S42/LockLab-09-Study-42.pdf). [Working paper 10](../research-papers/10/) builds on Paper 05’s connected 3-CNF counting gap and classifies the lower endpoint. [Working paper 11](../research-papers/11/) adds standard, independently checked proofs for the engine's UNSAT answers, and [Working paper 12](../research-papers/12/) proves a lower bound for narrow propagation-redundant refutations; both draw on the [repair-proofs notes](repair-proofs/). The [R30 independent replay](../research-supplements/r30/) and [historical supplements](../research-supplements/) preserve additional evidence. All latest findings remain pending independent review.

| Latest note | What it covers | Source and checks |
|---|---|---|
| [44 · Reusable answers](LockLab-Note-44.pdf) | How storage, rank and the number of witness rows differ | [ZIP](LockLab-Note-44.zip) |
| [45 · Rank thresholds](LockLab-Note-45.pdf) | Why the minimum rank jumps from 503 to 505 in the ten-block example | [ZIP](LockLab-Note-45.zip) |
| [46 · The 108-pin case](LockLab-Note-46.pdf) | Which restricted rank-501 constructions fail and what remains open | [ZIP](LockLab-Note-46.zip) |
| [47 · One easy family with three restricted costs](LockLab-Note-47.pdf) | Conditional on Paper 04: linear affine costs, exponential resolution length and exponential specified-tree search despite an immediate model. Pending independent review. | [LaTeX](LockLab-Note-47.tex) · [Source ZIP](LockLab-Note-47-Source.zip) |

Notes 44–46 retain their original draft labels, including “private” where it appears. The **324-page collected edition** covers 40 numbered studies through Note 43 and three reviews. Its final additions are listed below.

| Paper | What it covers | Report pages |
|---|---|---:|
| [Affine lower bounds](LockLab-Affine-Lower-Bounds.pdf) | How the permitted questions affect the rank needed to answer them | 308–314 |
| [Note 42 · Exact residual rank](LockLab-Note-42.pdf) | A matching lower bound and construction for a family of disjoint blocks | 315–317 |
| [Note 43 · Information bounds](LockLab-Note-43.pdf) | Exact storage for reusable answers with a single shared reader | 318–321 |
| [Originality shortlist](LockLab-Originality-Shortlist.pdf) | Ten mathematical claims and two experiments compared with prior work | 322–324 |

The affine review and Notes 42–43 are working drafts. The review described as private in Note 42 is the [affine review](LockLab-Affine-Lower-Bounds.pdf) linked above. Independent review of the proofs and originality claims remains open.

## All studies

Notes 01–41 open with a summary. Notes 23–25, 27 and 28 were typeset from Markdown. Notes 32–35 combine eight reports, available individually below. Note 31 is reserved for independent proof review.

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
| 36 | [What gives LockLab Native its advantage?](LockLab-Note-36.pdf) | 4 |
| 39 | [What can structure tell us about SAT search?](LockLab-Note-39.pdf) | 23 |
| 40 | [Limits of residual projection in SAT](LockLab-Note-40.pdf) | 7 |
| 41 | [Satisfiability and logarithmic residual dimension](LockLab-Note-41.pdf) | 7 |
| Review | [Notes 40 and 41 · Proof and prior findings review](LockLab-Notes-40-41-Review.pdf) | 8 |
| Review | [Affine lower bounds for reusable answers](LockLab-Affine-Lower-Bounds.pdf) | 7 |
| 42 | [Exact residual rank under partial assignments](LockLab-Note-42.pdf) | 3 |
| 43 | [Information bounds for reusable answers](LockLab-Note-43.pdf) | 4 |
| Review | [Potentially original contributions](LockLab-Originality-Shortlist.pdf) | 3 |
| 44 | [Reusable answers and representation costs](LockLab-Note-44.pdf) | 9 |
| 45 | [Residual rank thresholds for ten blocks](LockLab-Note-45.pdf) | 8 |
| 46 | [The 108-pin case](LockLab-Note-46.pdf) | 8 |
| 47 | [One easy family with three restricted costs](LockLab-Note-47.pdf) | 1 |

**Use the bookmarks in the collected edition to locate Notes 01–43.** Pages 1–307 retain the previous edition, including its printed contents through Note 35. Bookmarks lead to Note 36 (259–262), Note 39 (263–285), Note 40 (286–292), Note 41 (293–299), the [proof and prior findings review](LockLab-Notes-40-41-Review.pdf) (300–307) and the final additions on pages 308–324. Notes 37 and 38 have no published paper here.

Legacy filenames remain available for earlier citations and checksum verification. The numbered PDFs above are the current edition.

## Reproduction

[Path map for preserved editions](Path-map.md)

[Flagship solvers](../solvers/) · [Claim review addendum](REVIEW.md) · [Checksums](SHA256SUMS) · [Roadmap](../ROADMAP.md)

Notes 32–35 combine eight reports. Each ZIP preserves its original source, input data or generators, methods and recorded results. The HTML reports are standalone downloads. Some reports describe the repository before publication. The validation in Note 32 also tests the Note 33 budget change.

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

### New studies and verification files

Extract each ZIP to its own directory. Run the commands in a working copy after following the enclosed README for dependencies. Note 39 collects four studies in one PDF. Each source package retains its own original paper. The historical “private” and “draft” labels describe the files at preparation time.

| Paper | Package | Check inside the extracted folder |
|---|---|---|
| [36](LockLab-Note-36.pdf) | [Native ranking and branch choices](LockLab-Note-36.zip) | `python -B verify.py > rescored.csv && diff -u results.csv rescored.csv` |
| [39 · I](LockLab-Note-39.pdf) | [Search effort and projection](LockLab-Note-39.zip) | `python -B check.py` |
| [39 · II](LockLab-Note-39.pdf) | [Concealed structure](LockLab-Note-39A.zip) | `python -B summarize.py` |
| [39 · III](LockLab-Note-39.pdf) | [Static prediction](LockLab-Note-39B.zip) | `python -B score.py` |
| [39 · IV](LockLab-Note-39.pdf) | [Early observation](LockLab-Note-39C.zip) | `python -B score.py` |
| [40](LockLab-Note-40.pdf) | [Counting and geometry](LockLab-Note-40.zip) | `python -B check.py` |
| [41](LockLab-Note-41.pdf) | [Decision and reuse](LockLab-Note-41.zip) | `python -B check.py` |
| [Review](LockLab-Notes-40-41-Review.pdf) | [Separate verification scripts](LockLab-Notes-40-41-Review.zip) | `python -B independent.py` |
| [44](LockLab-Note-44.pdf) | [Representation costs and row constructions](LockLab-Note-44.zip) | `python3 -B check_note44.py` |
| [45](LockLab-Note-45.pdf) | [Rank bounds and word assignments](LockLab-Note-45.zip) | `python3 -B check45.py` |
| [46](LockLab-Note-46.pdf) | [The 108-pin case](LockLab-Note-46.zip) | Follow the included README for two Python checks and one C++20 check. |
| [47](LockLab-Note-47.pdf) | [Note 47 source and original manuscript](LockLab-Note-47-Source.zip) | Conditional mathematical argument; compile the TeX twice. No new computational claim. |

### Verify saved evidence

From the repository root run `python -B research-notes/check.py` with Python 3.12. It checks the PDF and ZIP hashes, internal file manifests and flagship sources, then counts completions from both AIM passes and the initial, replay and confirmation logs. This checks consistency with the recorded labels. A separate RUP checker in the AIM package verifies the target contradiction.

### Recompute the Note 35 tables

On Linux with Python 3.12, g++, Python headers and unzip, use a disposable directory. Run from the repository root.

```sh
work=$(mktemp -d)
unzip -q research-notes/LockLab-Fresh-Benchmark.zip -d "$work"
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
