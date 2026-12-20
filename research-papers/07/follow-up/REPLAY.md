# Reproduce the Section 20 follow-up

Run the commands in this directory. The supplied review ZIP is the original version that accompanied Paper 07. Leave it zipped. The driver verifies its SHA-256 digest before use. The material is a research supplement pending independent review.

## Inspect without running solver code

```sh
sha256sum -c SHA256SUMS
python3 -IBS replay.py inspect
```

The inspection compares hashes, checks the assembly of [Checked.v](Checked.v), and checks the archived log against the previous proof. This step does not run a proof assistant.

The exact concatenation is the original `LockLab07/LockLab07Execution/LockLab07Execution.v` inside [the review package](LockLab-07-Review-Package.zip), followed by [EngineCriterion.v](EngineCriterion.v) and [WatchRefinement.v](WatchRefinement.v). The two additions depend on definitions from the preceding paper. Compile the single combined file.

## Run the proof assistant

The replay used Node.js 24.24.0 and jsCoq 0.17.1. The package manifest and lock file in `tools/` come from the original review kit. Installing the dependencies requires npm access or a populated cache. The driver allocates a 6,400 MiB heap ceiling and a 4,096 KiB Node stack. Allow memory for the host and run one jsCoq process at a time. The checker can take several minutes and emits the log on completion.

```sh
npm ci --prefix tools --ignore-scripts --no-audit --no-fund
python3 -IBS replay.py coq --checker tools/node_modules/.bin/jscoq
```

A compatible native Coq compiler can also check the file directly. Its textual output may differ from the recorded jsCoq log.

### How to read the dependency reports

The first 257 reports are those of the published development. The following reports correspond, in order, to the statements below. A report closed under the global context leaves the assumptions in the statement intact.

| Reports | Statements | Result |
| --- | --- | --- |
| 258–260 | `service_iff`, `invocation_iff`, `run_iff` | Both directions, from modeled service to engine and back to a modeled public run |
| 261–262 | `cache_iff`, `trace_iff` | Existence is invariant under the cache flag and, on Unified routes, the trace option |
| 263–265 | `engine_sound`, `exact_obligations`, `excludes` | The remaining production obligations and their consequence |
| 266–269 | `projects`, `ordered`, `unique_slots`, `realizable` | A complete registration construction is admitted by the original relation, has exact ordered buckets and exists for bounded masks |
| 270–271 | `model_allows_empty`, `strict` | The old registration relation allows empty tables in cases where the new construction requires nonempty buckets |

## Repeat the implementation evidence

Use a trusted, unprivileged Linux x86-64 environment with a writable temporary directory that allows native programs and shared libraries. The recorded setup used CPython 3.12.16 with development headers, GCC and g++ 14.2.0, and shared libz3.so.4 version 4.13.3.0. Exact version or bytecode differences can affect comparisons. The harnesses compile and run code from the pinned solver snapshot. None of these commands changes the repository or publishes results.

```sh
python3 -IBS replay.py word
python3 -IBS replay.py live
python3 -IBS replay.py public
```

The word step regenerates the three SMT-LIB inputs and compares all results. The live step compiles the three C++ harnesses and checks their JSON. The public step runs both the original negative cohort and tuple controls in fresh processes and compares their CSV files and summaries. Cache state is recorded at entry. `trace` in the CSV is the solver’s own trace option. Python monitoring is active for each call, including where that option is false.

For everything in sequence after npm installation, use `python3 -IBS replay.py all --checker tools/node_modules/.bin/jscoq`. [Read the findings and limitations](README.md).
