# LockLab working paper 07 · Reproduction checks

*Pending independent review* · [Paper 07](../) · [Verification guide](../CHECKS.md)

These independent functional checks accompany the source-level correctness argument for Unified-SCC and Native-SCC. They run the published full Python interfaces using the pinned source. No solver changes are included. The mathematical proof appears in the paper. This finite replay cannot establish a universal theorem or verify every compiled binary.

## Reproduce the reported run

The reference environment used Linux x86-64, CPython 3.12.16 with development headers and GCC 14.2.0. Use a writable temporary directory where shared libraries can be loaded. The scripts use only the Python standard library, the system compiler and the existing project sources. The optional diagnostic pass needs GCC's undefined behavior sanitizer.

Use the included [solver snapshot](../LockLab-Repair-Verification-Source.zip) or download [LockLab-Repair-Verification-Source.zip](https://github.com/helenristov/pnp-lab/raw/476670a17efd81ee4e2e1e8d944432db8da66141/research-papers/06/LockLab-Repair-Verification-Source.zip) from [revision 476670a](https://github.com/helenristov/pnp-lab/tree/476670a17efd81ee4e2e1e8d944432db8da66141). Keep the archive zipped. Both replay scripts check its SHA-256 before extracting to a temporary directory and compiling the local backends.

```text
d3c34562b0e00f7309e036b250a384f2bc5bbdc177446845a2276565016e25b0
```

Run these commands from the `checks/` directory. The solver archive sits one level above it. Use a new subdirectory to preserve the original evidence.

```sh
sha256sum -c SHA256SUMS
mkdir rerun
cd rerun
python3 -IBS ../check.py ../../LockLab-Repair-Verification-Source.zip
python3 -IBS ../branch_check.py ../../LockLab-Repair-Verification-Source.zip
python3 -IBS ../report.py > combined.json
cmp combined.json ../combined.json
cmp observations.csv ../observations.csv
cmp branches.csv ../branches.csv
```

For an optional repeat with instrumentation, run the following commands from the same rerun directory. The script compares the new result to this machine's ordinary run. It wraps both the selected C++ compiler and the explicit g++ call used by the Native packer.

```sh
cp ../check.py .
sh ../check-ubsan.sh ../../LockLab-Repair-Verification-Source.zip
```

The source archive and toolchain must be trusted. The scripts compile and execute that archive's code. No network connection is needed after downloading the archive. The LaTeX manuscript is standalone and can be built with two passes of pdfLaTeX with standard TeX Live packages including Latin Modern.

## Reading the results

| File | Contents |
| --- | --- |
| `combined.json` | Combined results in Section 18 and counts of runs with main splits |
| `observations.csv` | 9,342 calls with exhaustive truth tables on the occurring labels and independent original-row checks |
| `summary.json` | Primary panel counts, compiler and Python details |
| `branches.csv` | 96 additional calls using independently checked contradictions and explicit positive controls |
| `ubsan.log` | Log of the diagnostic repeat of the primary panel, excluded from the 9,438 total |
| `check.py` | Main run, certificate-only decline tests, input validation and model verification |
| `branch_check.py` | Supplemental replay of the existing Note 13 generator |
| `report.py` | Recompute and check the combined table |
| `check-ubsan.sh` | Repeat the main checks with GCC instrumentation |

The counts are solver calls. Configurations share fixtures and some fixtures overlap. A requested C++ checker delegates pure binary inputs to Python. The route in the main CSV comes from the public result fields. Every supplemental call was separately required to have taken the fallback route. Keys are strings in variable order, with leading zeros significant. Use a text import for the key column. Empty strings represent both a zero-variable SAT key and an absent UNSAT key in CSV, distinguished by the status.

The primary panel includes all 164 Paper 06 cases, all 256 subsets on one signed triple support, all 1,024 subsets of paired positive and negative triples on five variables, 84 Note 13 controls at one and two groups, nine small controls and 12 or 24 size-boundary fixtures depending on the solver. The model count column omits the factor for unused variables. Each SAT key was checked at full declared length against every original row. The two extra invalid-domain requests per configuration and certificate-only calls do not enter the table.

The supplemental panel uses three, four, eight and twelve groups in both Note 13 layouts. The unchanged formula contains a contradictory 20-row subformula, proved unsatisfiable by checking all 32 assignments on five labels. Deleting the first positive triple admits the word 00011 followed by zeros, checked against the entire edited formula before the solver is called. This avoids dependence on a second SAT library. We make no timing or general complexity inference from these panels.
