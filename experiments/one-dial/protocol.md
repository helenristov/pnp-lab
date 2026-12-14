# Evaluation plan

Development used the three batches from Note 10. The global pivot at depth eight left four of its 130 misses unresolved. Seeing their ninth splits informed the choice to evaluate depth nine. The original sample is exploratory.

Before generating the new batches we fixed these comparisons. Keep the Note 10 order and compare local and global pivot selection at depth limits eight and nine. In each run scan all signed targets. Count a hit only when the turn is safe and both dial values occur in satisfying assignments, as determined afterward. Also count whether the first certified turn was two-sided and preceded any complete branch. As a secondary ordering test, use increasing number of opposing clauses with numeric order as a tie-break. The independent target tests permit this replay without changing search results.

Evaluate two additional batches of 100 unfiltered 3-CNFs, one with 64 dials and one with 80. Use four clauses per dial, sampling signed triples without replacement as in Note 10. Seeds are 411260713 and 510620863 respectively. Keep the discovery outputs separate from the exact audit. The audit can use decision queries and individual witnesses. No routine needs a list of satisfying assignments.
