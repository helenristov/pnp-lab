# What parity leaves out

**Boolean Lock Lab · Note 19 · Research draft for independent review · 15 December 2026**

Start with [the illustrated report](../../research-notes/LockLab-Note-19.pdf). Read the complete arguments in [THEORY.md](THEORY.md) or open [Proofs.html](Proofs.html) locally with MathML support. This is exploratory work for independent review. It does not settle P versus NP or claim priority.

The central example is three 256-dial locks with exactly the same binary incidence matrix and parity right-hand side. Changing which literals are negated changes the number of opening combinations from 16 to 12 to zero. A method that only sees the parity equations cannot even tell whether a key exists. A method that reads the signed clauses can learn more.

[Project overview](../../README.md) · [Note 18](../exception-choices/) · [Reproduction guide](../../RUNNING.md#notes-18-and-19)

## One-minute demonstration

Use Python 3.12 with assertions enabled, in this study directory. The demo needs only the standard library.

~~~sh
python demo.py
~~~

The output compares recovered keys against the stored checked results. To also write three standard DIMACS formulas, supply a new directory name.

~~~sh
python demo.py three-locks
~~~

On the third version the algebraic decoder returns OPEN. Its failed guess cannot certify impossibility on arbitrary input. The separate full tree check found zero solutions. To regenerate and verify the proof trees, run the full replay below.

## Full reproduction

Use CPython 3.12 and a C++17 compiler with unsigned 128-bit integer support, such as GCC or Clang on Linux. The recorded run used Python 3.12.16 and GCC 14.2. No external SAT solver, network, Python package, credentials or API key is required for experiment replay. Set CXX to a compiler executable if needed. Do not disable Python assertions. Use an environment that permits running locally compiled programs in the temporary directory.

~~~sh
python replay.py 4
~~~

The number is the worker count. The script builds in temporary directories, regenerates both random panels, replays split trees, checks terminal truth tables, runs decision controls and the constructed tests, and compares 27 outputs with the archive. Gzip streams are compared after decompression. One of the 27 is a summary computed from the two stored machine and timing inputs. The replay does not attempt to reproduce a clock reading. Depending on hardware, allow several minutes. To check archive integrity separately, run the following on Linux.

~~~sh
sha256sum -c SHA256SUMS.txt
~~~

To record new timing data in a separate folder, run the following command. It pins one CPU on systems supporting process affinity. It does not time parsing, proof serialization, replay or residual checks. The two seed panels and all controls are deterministic. Timing is machine-specific.

~~~sh
python timing.py my-times 2
~~~

The included report and HTML are ready to read. Rebuilding them is optional. The report script uses ReportLab, Matplotlib and the Inter Regular, Inter Bold and DM Mono Regular font files named in paper.py. Set LOCKLAB_FONTS to the directory containing those files. The HTML script uses Pandoc with MathML output.

~~~sh
python paper.py my-report.pdf
python proof_reader.py
~~~

## What was compared

The labels count, balance, unsigned2, signed2, signed3 and mean3 are pivot scoring variants inside the same branching algorithm. The signed3 rule follows complementary literals and combines the scores for both values by multiplication. The signed3 and mean3 control isolates neighbor polarity. All pivot variants use the signs for unit propagation. The experiment is separate from the Unified reference solver and external solvers.

| Dataset and task | Count | Signed three-pass | What success means |
| --- | ---: | ---: | --- |
| 328 earlier formulas, complete cover | 300 | 321 | All branches accounted for |
| 144 new formulas, complete cover | 84 | 128 | All branches accounted for |
| 144 new formulas, decision | 110 | 141 | One key or a refutation |
| 144 new formulas, matched control | 94 using mean3 | 128 | All branches accounted for |

The signed three-pass rule was developed with the earlier set available. The new set has 24 cases per size from 96 to 256 dials in increments of 32. The matched polarity control and decision comparisons are follow-up analyses of that set. These are synthetic tests within one generator, not a preregistered comparison or an independent solver competition.

Each formula has the nearest integer to 4.26 times n rows. Each row samples three distinct variables uniformly and signs independently with probability one half. Repeated supports across clauses are allowed. Seeds are 17,000,000 + 100n + i for the older set and 19,000,000 + 100n + i for the new one, with i starting at zero. The new set is distinct from the planted model in the mathematical argument and from the 144 constructed controls.

The cover stops a live branch after propagation at floor(log2 N) free dials or fewer, where N is eight times the canonical DIMACS byte count. At most n squared tree nodes are permitted per formula including the root, conflicts and leaves. A complete cover can be empty. A surviving cube can still contain unsatisfying settings. The checker counts the valid settings with local truth tables. The decision search stops upon finding a fully assigned key or refuting the entire formula. The follow-up uses a larger cap of 16 times n squared and never retroactively changes a score.

## Where to look

| Question | Files |
| --- | --- |
| What are the totals, tradeoffs and size effects? | results/summary.csv, results/by-size.csv, results/fresh-images.csv |
| How did 121 fixed dials leave 50 keys? | results/example.cnf, example.json, example-keys.csv and example-map.csv in results |
| Which nodes were counted and which outcomes verified? | results/existing-runs.csv, results/fresh-runs.csv and their checked counterparts |
| Can I inspect the proofs? | The compressed trees, pieces, controls, followup, paired and stress logs under results |
| What happened to unfinished cases? | results/followup.csv and results/controls.csv |
| Where are the paired timing measurements? | results/timings.csv, results/machine.json, results/paired-times.csv |
| Where are the mathematical checks? | results/cyclic.csv, rates.json, paired.csv, stress.csv and small.csv in results |
| How do I reproduce one formula? | instances.py, study.py, paired.py and demo.py use explicit seeds and canonical serialization |
| What was brought forward from Note 18? | reference/census.csv, refined.csv and lock128.csv under reference |

The ordinary tree logs use one line per trial. After seed and mode, a positive integer splits on that variable, exploring true before false. Zero records unit-propagation conflict. Minus one retains a cube. OPEN indicates an incomplete search and never serves as a proof. The separate piece logs list 0, 1 and star strings with dial 1 at the left. A star is an unassigned dial. The capacity field counts all candidate settings before checking, while keys counts satisfying settings. The cover dimension is for the affine hull of candidate assignments. On full-rank instances the corresponding mask hull has the same dimension. In the decision logs a SAT witness replaces the tree, and a refutation is a full split tree with no retained leaves.

## Checks and limits

- branches.cpp produces traces. check.cpp is a separate implementation using remaining-position counts. It checks split coverage and propagation without trusting the pivot scores. verify.py checks residual settings using terminal.py. A deliberately false refutation must be rejected. examples.py also tests all models against exhaustive enumeration on 60 small formulas with five pivot rules.
- diagnostic.py builds an early-exit variant by modifying the traversal in a temporary compilation. control.py builds the matched three-pass ablation. SAT keys are evaluated on all original clauses. Refutations are replayed. These are software consistency checks, not third-party certification.
- For 48 base formulas, 48 with binding cross-cycle implications and 48 with contradictory pins, paired.py and stress.py compare actual signed solutions with complete checked trees. Four independent support samples per size each give two signings. The finite tests deliberately omit the large-girth requirement in the asymptotic proof.
- The 1,456 cyclic locks were checked against every assignment for n equal to 4, 5, 7, 8 and 10. The planted-distribution bound is mathematical. Its rates are evaluated by code. The unbiased experiments do not test that distribution.
- The proposed polynomial decoder depends on a promised structure. Gaussian elimination on guessed odd equations is incomplete in general. The proposed exponential bound concerns a specified resolution certificate. Neither result supplies a universal SAT algorithm or a computational lower bound for unrestricted SAT.

[Read the sources and mathematical qualifications](THEORY.md). The report includes clickable source links.
