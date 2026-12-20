# Live checks at the Python and native boundary

[observe.py](observe.py) observes the original public methods on the ordered rows −1, −2, −3 and (1, 2, 3). Each unit requires a different variable to be false. The triple requires at least one of them to be true. This is the same four-row contradiction as the constructive example. Each checker makes its own decision. No checker answer is injected.

| Route | Declared variables | Width | Solver trace flags | Instrumented calls |
| --- | ---: | ---: | --- | ---: |
| Unified64 | 3 | 64 | Off and on | 8 |
| Unified128 | 65 | 128 | Off and on | 8 |
| NativeFast | 3 | 256 | Off | 4 |
| NativeAdapter | 3 | 256 | Off | 4 |

Each row covers both Python and C++ certification, followed by cold and warm calls for each selected trace flag. A cold call begins with the fallback object absent. The warm call must enter the same previously constructed object. One additional warm call per combination runs with the observer removed. These 12 comparisons check the public result and solver trace setting. They do not supply opcode or buffer evidence.

## Observations

1. The harness pins source files and the loaded code bytes of seven Python methods. It monitors only the named frames from the pinned tree. The CPython opcode trace checks every observed offset of each public fallback path against the canonical disassembly, including the skip over construction on a warm call. CPython reports function entry separately from later opcode events.
2. At checker return the observed value must be None. On the compiled route the extension result local must also be None. The original public arguments must reach the fallback object unchanged. An Adapter run additionally checks the emitted rows and the identity of the replacement vector handed to the engine.
3. The observer finds the seven-argument ctypes CALL followed by storage of the return code and a read of that code. It checks the foreign signature, the declared count, length of the row container, combined mode, word type and complete packed input just before CALL and at the next instruction. The final read must observe integer zero. The input and report buffers must retain object identity. The public return object must be the fallback result with UNSAT status and no key.
4. An independent bit writer computes the expected array. Each row stores all support limbs followed by all sign limbs, lowest limb first. The four rows have low-word pairs (1, 1), (2, 2), (4, 4) and (7, 0). Every additional limb is zero. The Unified128 selection exercises the wider loader with unused positions. These examples make no claim about nonzero upper words.

## Interpretation

The saved observations omit timings, temporary filenames and addresses. Solver diagnostics and interpreter tracing are different switches. The hook changes runtime behavior and may affect specialization. Reading Python locals adjacent to a call checks the row count implied by the pinned length operation and the contents of the referenced input. The hook does not inspect CPython's private evaluation stack, the native argument registers, the C++ vector, intermediate writes inside a native call or its complete control flow. An unchanged buffer after return cannot exclude a temporary change during the call. These checks are finite execution evidence. No live observation is an axiom of the Coq proof.
