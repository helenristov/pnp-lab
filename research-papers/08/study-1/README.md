# LockLab • When model repair removes branching

Research note, 20 December 2026. Pending independent review.

**Study I of [Paper 08](../)** · [Read the study](LockLab-Repair-on-Restricted-Families.pdf) · [LaTeX](LockLab-Repair-on-Restricted-Families.tex) · [Recorded results](results.csv) · [Replay script](replay.py)

Read `LockLab-Repair-on-Restricted-Families.pdf` for the proofs, scope and main comparison. The included LaTeX source builds with pdfLaTeX in two passes using standard TeX Live packages. The runtime arguments are mathematical arguments at the level of the algorithms. They have not been formalized in a proof assistant.

## Reproduce the finite checks

In the unpacked folder use a Linux environment with CPython 3.12, matching development headers, and a C++17 compiler available as both g++ and c++. The recorded run used CPython 3.12.16 and GCC 14.2. No external SAT solver, downloaded data or network connection is needed.

```sh
sha256sum -c SHA256SUMS
python3 -IBS replay.py
```

The replay verifies the bundled Paper 06 archive against the hard-coded SHA-256 digest before unpacking. It compiles the supplied engines in temporary folders and checks every recorded row. An unchanged run prints a message confirming the 124 decisions, counters and keys. The archive includes the original Paper 06 supporting material so that its source hash can be verified byte for byte.

The archived code is from [LockLab revision 476670a](https://github.com/helenristov/pnp-lab/tree/476670a17efd81ee4e2e1e8d944432db8da66141). Native uses the default matched policy with no optional rewrite. Python and C++ in the gate column refer to the binary checker. Both paths use C++ fallback search.

## Read the data

Each line of `results.csv` is one call, including repeat checks via distinct backends. Keys are written in variable order starting at x1. A blank key is an UNSAT decision. Main nodes count invocations of recursive search and include the root. A loop restart after a repair does not start a new main node. Counters measure work and are not time ratios.

| Policy | Change inside the temporary folder |
| --- | --- |
| standard | No changes |
| pure-only | Skip repair when the best target has votes of both signs |
| off | Skip the root repair call |

| Family | Parameter k |
| --- | --- |
| disjoint | Number of independent all-positive triples |
| signed | Number of overlapping triples with a fixed sign for each variable |
| connected | Number of 40-variable blocks in Theorem 3, with one shared hub |
| repeated | Number of separate positive triples each repeated 640 times beside the five-bit core |

The two controls use the C++ gate. For the connected family, the disabled control covers the one-block UNSAT case. The pure-only control also covers its SAT companion. Standard runs cover every fitting connected size through both gates. Extra repeated-row trials are stress tests, separate from the distinct-clause proof.

The checker enumerates all five-bit core assignments, verifies connectivity and clause uniqueness in the connected examples, checks SAT witnesses on the full input and compares all recorded counters. An inconsistent core is a subset of every negative instance. The tests do not replace the proof of the unbounded-family statement, and the formal development of Paper 07 does not establish these runtime claims.
