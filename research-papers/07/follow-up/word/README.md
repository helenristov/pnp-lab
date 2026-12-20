# Word operations in the watch loop

Each [SMT-LIB query](results/) describes the arithmetic of one iteration of `Engine::add`. Unified uses a 64-bit or 128-bit scalar. Matched Native uses four little-endian 64-bit limbs. The input support mask is any nonzero word of the given width. The sign mask is arbitrary.

## What was checked

For width $W$, support $m$, and sign word $b$, let $i$ be the index computed by the engine. The result of clearing one bit is $m'$. The SMT query asks for an input violating any of these properties.

- The selected 64-bit limb exists and is nonzero. The count of trailing zeros and the shifts are in range.
- $i<W$, bit $i$ is set, and every bit below $i$ is clear.
- $m'=m \mathbin{\mathrm{xor}} 2^i$ and $m'<m$ in the unsigned order.
- The computed sign is bit $i$ of $b$. The watch address is in $[0,2W)$, its quotient by two is $i$, and its low bit is the sign.

The code uses 32-bit indices. The selected index is at most 255 and the largest address is 511, so neither integer expression overflows. The model expands the trailing-zero operation into a scan from the low end. The zero-input sentinel is unreachable on the selected limb.

| Width | Nonempty domain | Counterexample to any property | Counterexample if the address sign is reversed |
| --- | --- | --- | --- |
| [64](results/watch-64.smt2) | SAT | UNSAT | SAT |
| [128](results/watch-128.smt2) | SAT | UNSAT | SAT |
| [256](results/watch-256.smt2) | SAT | UNSAT | SAT |

The last check fixes a singleton support at the highest position. It is a negative control. UNSAT in the middle column applies to the arithmetic counterexample query. It says nothing about the satisfiability of any user formula.

## Replay

Use Python 3.12 and the system shared library `libz3.so.4`. The recorded run used Z3 4.13.3.0. Set `ARCHIVE` to the unchanged Paper 06 solver ZIP. From this directory run the following commands with a fresh output directory.

```sh
python3 -IBS watches.py "$ARCHIVE" replay
diff -r results replay
```

The [driver](watches.py) checks the archive digest, reconstructs the matched Native source and checks its digest against Paper 07. It checks the relevant source patterns and records both method bodies in [word.json](results/word.json). The three scripts can also be run directly with an SMT-LIB solver supporting incremental QF_BV. Each should report `sat`, `unsat`, `sat` in order.

## Scope

The translation of the pinned C++ expressions into bit vectors and the SMT solver are trusted. These checks use the usual semantics of unsigned words, signed nonnegative indices and the trailing-zero intrinsic on nonzero arguments. There is no verified compiler or Coq-checked SMT certificate here. The domain quantifies over arbitrary nonzero words for the arithmetic alone. The C++ method also stores three literal codes in Native and still requires the original clause-width precondition. Array allocation, the contents of C++ vectors, the Python call and the rest of the engine require separate evidence.
