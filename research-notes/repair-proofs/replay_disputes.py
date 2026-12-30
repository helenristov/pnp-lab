"""Reconstruct the 53 disputes and 98 timing-only records without replacing evidence."""
import argparse
import csv
import random
from collections import Counter
from pathlib import Path

from check_dpr import check
from corrupt_test import KINDS, corrupt
from crosscheck import cases, dpr_trim
from logging_build import ProofSolver


def main():
    if not __debug__:
        raise SystemExit("Enable assertions.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dpr-trim", required=True)
    args = parser.parse_args()
    wanted = {}
    with Path(__file__).with_name("corrupt.csv").open() as stream:
        for row in csv.DictReader(stream):
            if (row["dpr_trim"].startswith("ERROR:") or
                    (row["compat"] == "True" and row["dpr_trim"] == "NOT VERIFIED")):
                wanted[row["case"], row["kind"]] = row
    names = {name for name, _ in wanted}
    assert len(wanted) == 151
    counts = Counter()
    solver = ProofSolver()
    for seed, (name, family, n, rows) in enumerate(cases()):
        if name not in names:
            continue
        rows = list(map(tuple, rows))
        proof = solver.solve(n, rows)["proof"]
        rng = random.Random(seed)
        # Preserve random draws even for mutations outside this subset.
        for kind in KINDS:
            copy = corrupt(proof, kind, rng, n)
            item = wanted.pop((name, kind), None)
            if item is None:
                continue
            assert copy is not None
            status = dpr_trim(n, rows, copy, path=args.dpr_trim)
            assert status == ("DERIVATION" if item["dpr_trim"].startswith("ERROR:")
                              else "NOT VERIFIED"), (name, kind, status)
            assert check(rows, copy)[0] == (item["ours"] == "True")
            assert check(rows, copy, drat_trim=True)[0] == (item["compat"] == "True")
            stripped = "\n".join(line for line in copy.splitlines() if not line.startswith("d"))
            ok, reason, _ = check(rows, stripped, drat_trim=True)
            assert ok == (item["no_deletions"] == "True")
            counts[status, ok] += 1
            if status == "NOT VERIFIED" and not ok:
                print(name, kind, reason)
    assert not wanted
    assert counts == {("DERIVATION", False): 98, ("NOT VERIFIED", True): 52,
                      ("NOT VERIFIED", False): 1}
    print(counts)


if __name__ == "__main__":
    main()
