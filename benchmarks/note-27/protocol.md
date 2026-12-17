# Note 27 · Internal benchmark protocol

Fixed before generating results. Use the repository's Note 30 Adapter with rewrite disabled and enabled, unchanged. One call per configuration per input in alternating order, after compilation. Allow one CPU second per call including Python preprocessing and SAT checking, exclude compilation and process launch. Count timeouts as 2 s in mean CPU cost (PAR-2). Reject wrong answers. A candidate must lose no completions and cost at most 110% of control in each family. Require a completion gain somewhere before recommending a change.

Generate 40 randomly relabeled inconsistent parity cycles (60 to 216 variables in steps of four, a single inversion, one extra random triple per four variables) and 40 randomly relabeled wheel graphs (rim sizes 30 to 69, three colors, one Boolean per vertex and color). Shuffle clauses. Seed 270031. Report families separately. This tests a sparse contradiction and graph coloring, not the prevalence of these structures in the wild. Independent external repetition remains necessary.

## Timing correction before the reported run

The initial forked CPU clock returned zero for short calls. Discard that run for scoring. Retain all settings, labels, inputs and the 10% threshold. Use perf_counter_ns for elapsed cost with the same ITIMER_PROF CPU watchdog and 2 s timeout charge. The updated metric is wall time and is not comparable with Note 25 CPU PAR-2. The pilot exposed the inputs, so this is an internal replication exercise with no claim of blind evaluation.
