"""Verify the fixed dials, working keys and replacement counts from the original formula."""
import csv
from itertools import product
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from cnf import read, satisfies
from diagnose import verify
from safety import audit

HERE = Path(__file__).resolve().parent


def main():
    if not __debug__:
        raise SystemExit("Use assertions")
    ex = HERE / "examples"
    n, formula = read(ex / "lock128.cnf")
    trace = json.loads((ex / "lock128.json").read_text())
    fixed = verify(n, formula, trace)
    free = [i for i in range(1, n+1) if i not in fixed and -i not in fixed]
    assert free == [31, 39, 49, 63, 66, 76, 98]
    print(f"Proof checked. {len(fixed)} of {n} dials are fixed. {len(free)} can vary.")
    with (HERE / "data/settings.csv").open(newline="") as f:
        rows = list(csv.DictReader(f))
    model_count = 0
    for values, row in zip(product((0, 1), repeat=len(free)), rows, strict=True):
        key = [0] + [int(i in fixed) for i in range(1, n+1)]
        for i, val in zip(free, values):
            key[i] = val
        opens = satisfies(formula, key)
        assert row["settings"] == "".join(map(str, values)) and int(row["opens"]) == opens
        assert row["full_key"] == ("".join(map(str, key[1:])) if opens else "")
        model_count += opens
    assert model_count == 50
    print(f"Checked {len(rows)} settings against {len(formula)} clauses. {model_count} keys work.")
    with TemporaryDirectory() as tmp:
        data = Path(tmp)
        (data / "settings.csv").write_bytes((HERE / "data/settings.csv").read_bytes())
        moves = audit(data, verbose=False)
        assert (data / "moves.csv").read_bytes() == (HERE / "data/moves.csv").read_bytes()
    passing = [m for m in moves if m["preserved"] == model_count]
    useful = sum(m["changed"] > 0 for m in passing)
    assert (len(moves), len(passing), useful) == (32768, 15637, 996)
    print(f"{len(passing):,} of {len(moves):,} replacements preserve every key. {useful} change some key.")
    for m in moves:
        if m["target"] == 31 and m["source"] in ("0", "1"):
            print(f"Set x31 to {m['source']}. {m['preserved']} of {model_count} starting keys still work.")
    print("This retrospective check uses all keys. The bounded test from the clauses certified zero moves.")


if __name__ == "__main__":
    main()
