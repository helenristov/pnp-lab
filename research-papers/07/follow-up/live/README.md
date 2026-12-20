# C++ watch table checks for Paper 07

This finite test compares the ordered clause lists in `Engine::watch` against an independent reference constructed directly from signed literals. It covers Unified 64, Unified 128 and the matched Native 256 build shared by both Native routes. Each literal with one-based label `j` registers its row at address `2*(j-1)` if positive and `2*(j-1)+1` if negative.

The harness includes the original C++ file in one translation unit and calls its unchanged `Engine::add`. For Native it evaluates the source-generation statements in the archived `variants.py` through the end of the matched text generation. Before compilation, the harness checks the archive, both final C++ source files and the Native bit header against their pinned SHA-256 digests. It compiles each test as a standalone executable in a temporary directory.

The Python driver supplies the bit masks separately from the expected watch addresses. Before the first append and after each append, the C++ harness compares every bucket, including empty ones, by its length and each clause's two masks in list order. It also checks the ordered row store. Independent panels cover every signed unit and binary on distinct variables, all eight sign patterns for every consecutive triple and selected triples near limb boundaries, plus empty and repeated rows. One panel interleaves identical rows with different rows sharing a watch slot. Rows are grouped in batches of at most 96, with a fresh engine for every batch.

The first batch is the paper's four rows `(-1), (-2), (-3), (1, 2, 3)`. Each build must record exactly six registrations in slots 0 through 5, then return false from the original `solve()` with zero main search nodes. The harness invokes `solve()` only on this batch.

## Replay

Use a trusted copy of the Paper 06 archive included in the Paper 07 review package. Leave the archive zipped. Run these commands in this directory on Linux with Python 3.12 and a C++17-capable g++.

```sh
python3 -IBS watch_live.py /path/to/LockLab-Repair-Verification-Source.zip replay.json
cmp watch_live.json replay.json
```

The compiler version is part of the JSON. A different version may change that field. The results describe calls to the included method in this harness. They do not establish that every compiled public execution, every watch access during propagation or every interoperation with Python has the same behavior. They are separate from the paper's 9,438 solver decision checks.
