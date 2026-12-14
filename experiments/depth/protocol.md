# Depth experiment plan

The five fresh misses in Note 11 were used for development. Test the resulting two-choice rule on 100 additional unfiltered locks, each with 80 dials and 320 strict clauses. Use CPython 3.12's random.Random(12142026), one shared stream. For each lock sample without replacement from all signed triples in Note 11 order. Do not resample impossible locks.

Scan all signed targets in numeric order at depth nine. Compare the original global rule to retrying the second-ranked pivot at each node if the first attempt returns unknown. A satisfying branch disproves the obligation and needs no retry. Include repeated visits and failed attempts. Report full-scan node counts, scored candidates, branches satisfying all clauses, and genuine-turn coverage among eligible locks. Count an input once when any certified turn passes the separate two-sided audit. Replay the accepted trees. The primary outcome is coverage, not wall time. No threshold or pivot changes after seeing the new batch.

Evidence for the five earlier cases comes from Note 11. For the new sample run the separate complete Note 11 witness and certificate routine after discovery. Use the independent set-based verifier on both. Compare with the original depth-nine scan. Exploratory tests do not prove an asymptotic guarantee.
