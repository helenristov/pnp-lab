# Early negative search returns and candidate bounds

The two combined-mode search bodies first check for a captured answer and try the current value word. On failure they can reject immediately when every used position is known or the candidate array is empty. This module derives the earlier terminal trace obligations from bit operations and scans over the ordered clause vector.

## What is proved

- In [Rank.v](Rank.v), the Boolean function `gate` evaluates the two direct exits with `found` false. It needs a physical width, a concrete list of mask pairs and two state words. Its `valid` test checks all packed clauses on the value word. The proof `rejected` obtains an actual failing row from a failed Boolean test.
- `register` constructs the registration history from the fold that ORs each appended mask into the used word. In `closed_case`, equality of the used and known words on physical positions yields an assigned value at every registered position. The proof uses the physical range bound on each mask.
- `active_ok` derives the earlier scan by induction on the list. Its three cases correspond to an already satisfied clause, a clause with no unset positions, and an update to the active word.
- `drops_one` proves the subtract-one and AND operation on a word using the incoming borrow at each bit. `Pop` records a low-position selection followed by the bitwise clear operation. `writes` constructs the enumeration trace from this execution. `pop_count` identifies its final length with an executable count. `stop_after_loop` connects a zero count after reordering to the Boolean gate.
- `ranked` derives the original rank trace. Theorems `in_bounds` and `length_bound` bound every written index and the final count by the physical width. Sorting and swaps may induce any permutation of the entries.
- `stops` proves the terminal predicate required by the preceding correspondence proof. The premise `Stop` uses the Boolean gate, a range bound and decoding of the known and value words. Neither an earlier rank derivation nor a failing clause is supplied.

## Source connection

[rank.py](rank.py) runs the retained [source decoder](previous.py) for Unified and the generated matched Native engine. It lowers five decoded mask expressions into Coq and compares them against the checked definitions. The replay includes 18 syntax or expression changes across the two builds, along with the 12 earlier fixed-width SMT checks, including their negative controls.

The expression decoder, C++ implementations of word and vector operations, compiler and execution environment remain trusted. Correct iteration over the actual vector, a consistent used word, canonical state words, proper score and array writes, and permutation behavior of sorting and swaps need to be justified at the program boundary. The proof models subtraction at the bit level. The retained independent fixed-width checks cover the low-bit implementations, including limb selection in Native. Neither a finite control run nor an SMT result is used as a Coq axiom.
