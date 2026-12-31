# Paper 11 reproducibility addendum

**Why the proof writer emits 238 additional lines** · 30 December 2026

[Paper 11](LockLab-11-Checkable-Certificates.pdf) · [Verification script](../../research-notes/repair-proofs/reconcile_lines.py) · [Archived counts](../../research-notes/repair-proofs/crosscheck.csv) · [Issue #7](https://github.com/helenristov/pnp-lab/issues/7)

The default writer emitted 391,178 lines across 3,583 UNSAT proofs. The archived CSV records 390,940. **Suppressing one cleanup operation reproduced every archived count.** All 238 extra lines in the controlled comparison delete clauses after the empty clause has already established UNSAT.

| Family | Proofs with different counts | Extra deletion lines |
|---|---:|---:|
| SATLIB | 199 | 231 |
| Mixed | 2 | 6 |
| Pigeonhole (`php-3`) | 1 | 1 |
| **Total** | **202** | **238** |

## What changes in the proof

The [writer](../../research-notes/repair-proofs/logging_build.py#L207-L218) registers the final clause of each successful repair for deletion when the search node closes.

```cpp
if(!REP.empty() && !NODE.empty()) NODE.back().push_back(REP.back());
```

The default build performs repairs at the root. When the root closes, the writer emits the empty clause (`0`) and then deletes the registered clauses. The reconstruction omits only the registration above in a temporary copy of the generated C++ source. It leaves the repair itself and its proof steps intact.

For example, `php-3` has one successful guarded repair. Both runs end the refutation with the same empty clause. The current writer then emits `d -1 0` before the three cleanup lines shared by both runs. That accounts for the difference between 13 and 12 lines.

## What the replay establishes

- The two builds returned UNSAT with identical work counters and identical proof lines through the empty clause on all 3,583 cases. The remaining 3,381 proofs outside the table matched line for line in full.
- For each case the line difference equaled the number of successful single, block and guarded repairs. The remaining cleanup instructions retained their order.
- Both [check_dpr.py](../../research-notes/repair-proofs/check_dpr.py) and [dpr-trim in forward mode](https://github.com/marijnheule/dpr-trim/tree/2dff40530dbc6ac78e52bfe917f872cb16780418) accepted both versions of all 202 changed proofs.
- The total file line count includes deletions. Paper 11 compares **added lines** for a subset of 1,025 SATLIB and Mixed proofs. The cleanup difference leaves that measure unchanged, including the 1,008 shorter proofs reported against Glucose.

**Historical limit.** The CSV records counts. It cannot establish the exact contents of the original proof files or identify the binary used. The writer at [the first commit containing the CSV](https://github.com/helenristov/pnp-lab/commit/a8d07a54d83bf8eca7226f5400ef238017662c8a) and the [reviewed revision](https://github.com/helenristov/pnp-lab/commit/5f5bb4d20afdadf2edbf1566678b8295fe285789) generate identical default C++ source. The experiment demonstrates a sufficient mechanism for the entire discrepancy. The historical build remains unidentified. This result covers the default build only.

## Reproduce the comparison

Run from the repository root on Linux with Python 3.12, Git, Make, GCC and G++ (tested with Python 3.12.16 and G++ 14.2). Use a fresh temporary directory for the external checker.

```sh
set -e
tools_dir=$(mktemp -d)
git clone https://github.com/marijnheule/dpr-trim.git "$tools_dir/dpr-trim"
git -C "$tools_dir/dpr-trim" checkout --detach 2dff40530dbc6ac78e52bfe917f872cb16780418
make -C "$tools_dir/dpr-trim" dpr-trim
python3 -B research-notes/repair-proofs/reconcile_lines.py \
  --dpr-trim "$tools_dir/dpr-trim/dpr-trim"
```

The script checks the archived CSV and default generated source hashes before comparing the builds. It uses temporary build directories and leaves the repository writer and archived CSV unchanged. A mismatch exits with an error. A successful run ends with

```text
PASS | 3583 archived counts matched | current and reconstructed 391178 390940
Both checkers accepted both versions of all 202 changed cases.
```

| Artifact | SHA-256 |
|---|---|
| Archived CSV | `dbc1094d6a72ac7309d847be7f416da976fc0f9edc510dccfc9e6fc1e673c6f9` |
| Default generated C++ | `2dfd017af4e8a589cd85de7e32b7f62cbec1283f69ce6a87d84a8a9874922a73` |
| Reconstructed C++ | `eebc7633ae5fa84fc5d8dcb0208be239b3d81f126dbdc15fded060241ca9f952` |
