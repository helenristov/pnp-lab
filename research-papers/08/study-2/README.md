# LockLab • Model repair without pure literals

Research note, 20 December 2026. Pending independent review.

**Study II of [Paper 08](../)** · [Read the study](LockLab-Repair-Without-Pure-Literals.pdf) · [LaTeX](LockLab-Repair-Without-Pure-Literals.tex) · [Recorded results](results.csv) · [Replay script](replay.py)

Read the five-page PDF for the family, both search-tree proofs, the time model and the limits. The LaTeX source builds with pdfLaTeX in two passes. No change to the published solver code is required.

## Reproduce the solver runs

Run from the unzipped directory on Linux with CPython 3.12, Python development headers, g++ and c++ available as C++17 compilers. The recorded run used CPython 3.12.16 and GCC 14.2. The solver replay needs no network access.

```sh
sha256sum -c SHA256SUMS
python3 -IBS replay.py
```

The replay checks the included Paper 06 archive's SHA-256 digest before extraction. The archived source is from [LockLab revision 476670a](https://github.com/helenristov/pnp-lab/tree/476670a17efd81ee4e2e1e8d944432db8da66141). It compiles engines in temporary directories and compares the reported rows with results.csv. The first run that created the CSV is recorded in run.log.

| Policy | Calls | What changes |
| --- | ---: | --- |
| standard | 184 | Original solvers with each binary checker |
| inspected | 92 | Additional checks for both signs at every main ranking and checks of both repairs |
| first-only | 92 | Stop offering repair after the first acceptance |
| pure-only | 60 | Decline targets when both signs have votes |
| off | 60 | Skip the root repair call |

The last four configurations use the C++ binary checker. Both certificate paths use C++ fallback search. A row is one solver call, so the 488 rows include repeated inputs. Each formula has a five-variable core followed by z at position 6 and consecutive eight-variable blocks. SAT keys are in variable order. A blank key means UNSAT. Counters measure operations rather than seconds.

The code checks the sign condition, absence of duplicates, strict widths, connectivity, the complete core truth table, two witnesses for the positive companion with opposite z values, all returned assignments, expected counts, and cross-configuration agreement. The ordinary, inspected and first-only runs cover each fitting k up to 15 for Unified-SCC and 31 for Native-SCC. The two exponential controls stop at k = 15 for both solvers.

## Recheck the formal portions

The formal files are independent. With jsCoq 0.17.1 installed locally via npm and Node available, run the following from this folder.

```sh
node --stack-size=4096 node_modules/.bin/jscoq run -l NoPure.v
node --stack-size=4096 node_modules/.bin/jscoq run -l Rank.v
```

The recorded outputs NoPure.log and Rank.log show nine and two closed results respectively. The JavaScript runtime also prints file-cache diagnostics for the arithmetic tactics. NoPure.v checks the finite core, the switch repair, block semantics, and the solution of the abstract recurrence. Rank.v proves arithmetic inequalities for the Native root ranking. The paper gives the separate hand proof that the solver's rules yield this recurrence and a polynomial bound with repair enabled. The formal files do not model the compiler or certify all program executions.
