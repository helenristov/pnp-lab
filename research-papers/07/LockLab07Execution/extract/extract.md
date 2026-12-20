# From extraction registers to the append log

[Extract.v](Extract.v) proves `ExtractBridge.extraction` for every finite sequence of the two modeled group loops. Its conclusion is the `MemoryLink.Log` required in the earlier engine proof. The earlier relation asked for evidence that certain sign patterns had been seen. The new computation reconstructs those patterns from the chosen source rows.

## How a group is checked

1. The input to each group consists of two or three distinct bit positions in range and a list of source row indices. A successful indexed read must select a row with that support. The proof derives membership in the clause vector from the indexed reads. Repeated and reordered reads are allowed.
2. The scan starts at zero and sets the bit at the signed local index. The proof shows that a set bit came from a row with those exact signs. Bits above position seven stay zero. The tests for 0x69, 0x96, 6 and 9 therefore imply all the earlier slot requirements.
3. The triple loop tests positions 0 through 7 and changes one local coordinate using 1, 2 or 4. An appended child needs two occupied positions that differ at that coordinate. The proof constructs the two parents and shows, bit by bit, why XOR on the chosen support has the effect of clearing that coordinate.
4. The triple pass reads a fixed snapshot of the input. Its output extends the old clause vector by a suffix. Every subsequent group retains access to the earlier rows. The binary pass reads from the enlarged vector and can use rows from the triple pass.

The Coq module contains 17 lemmas and theorems and requests eight dependency reports. It introduces no assumptions about whether the newly constructed pairs or equations preserve satisfiability.

## Replay against the pinned programs

[extract.py](extract.py) checks five file digests and reconstructs the generated matched Native source before the compiler invocation. The complete extraction methods have the same normalized digest after removing comments and spacing and treating the read-only value and reference loops alike. A restricted recognizer generates the local index weights, parity masks, loop positions, lane shifts and expanded sign bits in the Coq fragment. The replay compares this text to the proof and tests nine altered expressions.

A separate driver compiles the existing C++ methods and compares the complete final clause vector and ordered equation list with an independent calculation based on sets of forbidden words. For **each** of the 64-, 128- and 256-bit builds, 400 examples passed. These comprised 16 two-position tables and 256 three-position tables at selected physical positions, with duplicate input rows, plus 128 mixed-support cases involving six positions. Each build produced 2,410 appended rows and 931 equations in aggregate. The two Unified builds use the same driver source with different preprocessor flags.

## Exact scope

The kernel proof starts with selected groups. It allows omissions and does not require a complete sort, because every modeled append must still have supporting rows. Whether the actual C++ filters, sort, support decomposition and group boundaries give such a sequence with the same outputs remains a separate obligation. In particular, the earlier log requires equality of support functions. Pointwise equality of their tested bits does not by itself provide that equality in this development. The indexed read therefore retains an exact representation premise. The bitwise XOR lemma establishes agreement at each position, while the emitted row uses the earlier canonical clear operation.

The bridge also relies on a faithful interpretation of the source expressions, valid memory and lifetimes, the agreed meaning of bit primitives and the correct connection between the appended outputs and all uses of the corresponding C++ vectors. The driver and recognizer supply separate reproducible evidence. Coq does not use their output as an axiom.
