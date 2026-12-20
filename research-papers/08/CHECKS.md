# Paper 08 · Verification guide

**When model repair reduces search** · Working paper pending independent review

[Paper](LockLab-08-Model-Repair-and-Search.pdf) · [LaTeX](LockLab-08-Model-Repair-and-Search.tex) · [Study I](study-1/) · [Study II](study-2/) · [Review package](https://raw.githubusercontent.com/helenristov/pnp-lab/main/research-papers/08/LockLab-08-Review-Package.zip)

From a repository checkout, start in `research-papers/08/`. From the review ZIP, start in `LockLab08/`. Each study has a separate source snapshot of the same [pinned solver revision](https://github.com/helenristov/pnp-lab/tree/476670a17efd81ee4e2e1e8d944432db8da66141). Leave both solver archives zipped. Each study can also be replayed independently.

## Check the paper tables without running the solvers

```sh
sha256sum -c SHA256SUMS
python3 -IBS check_tables.py
```

The script checks the study manifests, recorded totals, node counts, repair counts and selected proof costs. The root manifest in a repository checkout also covers the review ZIP. The extracted package has its own manifest covering its contents.

| Paper 08 | Data | What to look for |
| --- | --- | --- |
| Section 9.1 | [124 Study I calls](study-1/results.csv) | Select the 42 rows with family `connected`. For the table, select UNSAT and one block. |
| Section 9.2 | [488 Study II calls](study-2/results.csv) | Select UNSAT and the listed block counts. Each reported node count agrees across both solvers. |

The studies originally used the same letter for two different formulas. The paper calls the connected families P and S respectively. A row is one solver call. Several rows can use the same input.

## Rebuild and replay the experiments

Use CPython 3.12 on Linux with Python development headers, g++ and c++ supporting C++17. Both scripts use the standard library, compile the supplied source in temporary folders and compare results with the original CSV files. No solver installation or network access is needed.

```sh
python3 -IBS study-1/replay.py
python3 -IBS study-2/replay.py
```

Expect 124 and 488 matched decisions respectively. The [Study I guide](study-1/README.md) and [Study II guide](study-2/README.md) describe the controls and test ranges. The source edits that disable or restrict repair are confined to temporary copies. The labels Python and C++ in the data identify the certificate checker. Both solvers run their fallback in C++.

## Check the formal steps

Use jsCoq 0.17.1 and Node.js. If jsCoq is already installed, set the command paths below accordingly. Installing it requires registry access or a populated cache.

```sh
npm install --prefix tools --ignore-scripts --no-audit --no-fund jscoq@0.17.1
node --stack-size=4096 tools/node_modules/.bin/jscoq run -l study-2/NoPure.v
node --stack-size=4096 tools/node_modules/.bin/jscoq run -l study-2/Rank.v
```

Compare the nine and two dependency reports in [NoPure.log](study-2/NoPure.log) and [Rank.log](study-2/Rank.log). All eleven are closed under the global context. The abstract recurrence assumes the two-child step and the core count. The source-level justification appears in Section 7. Section 8 gives the hand proof of the total time bounds. These checks do not settle the implementation correspondence question in Paper 07.

## Build the manuscript

Use pdfLaTeX with Latin Modern and the other packages listed in the preamble.

```sh
mkdir -p build
pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error -output-directory=build LockLab-08-Model-Repair-and-Search.tex
pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error -output-directory=build LockLab-08-Model-Repair-and-Search.tex
```
