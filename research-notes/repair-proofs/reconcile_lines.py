"""Replay Paper 11 default proof counts without editing the writer or CSV."""
import argparse
import csv
import hashlib
import os
import shutil
from collections import Counter
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import patch

import check_dpr
import crosscheck
import logging_build

ARCHIVE = Path(__file__).with_name("crosscheck.csv")
CSV_HASH = "dbc1094d6a72ac7309d847be7f416da976fc0f9edc510dccfc9e6fc1e673c6f9"
SOURCE_HASH = "2dfd017af4e8a589cd85de7e32b7f62cbec1283f69ce6a87d84a8a9874922a73"
REGISTER = "if(!REP.empty() && !NODE.empty()) NODE.back().push_back(REP.back());"


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def replay(current, reconstructed, checker):
    require(digest(ARCHIVE.read_bytes()) == CSV_HASH, "Archive hash mismatch")
    with ARCHIVE.open(newline="") as handle:
        records = list(csv.DictReader(handle))
    pending = {r["case"]: r for r in records}
    require(len(pending) == len(records) == 3583, "Missing or duplicate archived cases")
    affected, extra = Counter(), Counter()
    totals = [0, 0]
    for name, family, n, rows in crosscheck.cases():
        ref = pending.pop(name)
        require((ref["family"], int(ref["n"])) == (family, n), name)
        rows = list(map(tuple, rows))
        a, b = current.solve(n, rows), reconstructed.solve(n, rows)
        require(a["status"] == b["status"] == "UNSAT", name + " verdict")
        require(a["work"] == b["work"], name + " work counters")
        p, q = a["proof"].splitlines(), b["proof"].splitlines()
        totals[0] += len(p)
        totals[1] += len(q)
        require(len(q) == int(ref["lines"]), name + " archived count")
        delta = len(p) - len(q)
        repairs = sum(a["work"][key] for key in
                      ("single_repairs", "block_repairs", "guarded_repairs"))
        require(delta == repairs, name + " repair count")
        end = p.index("0") + 1
        require(p[:end] == q[:end], name + " refutation prefix")
        if not delta:
            require(p == q, name + " unexpected change")
            continue
        # Only deletion lines may follow the empty clause. B must retain
        # the order of all surviving lines, including repeated deletions.
        require(all(s.startswith("d ") for s in p[end:] + q[end:]), name + " tail")
        tail = iter(p[end:])
        require(all(line in tail for line in q[end:]), name + " deletion order")
        for label, result in (("current", a), ("reconstructed", b)):
            proof = result["proof"]
            ok, msg, _ = check_dpr.check(rows, proof)
            require(ok, f"{name} {label} internal check {msg}")
            status = crosscheck.dpr_trim(n, rows, proof, checker, forward=True)
            require(status == "VERIFIED", f"{name} {label} external check {status}")
        affected[family] += 1
        extra[family] += delta
        if name == "php-3":
            require(p[end:] == ["d -1 0"] + q[end:], "Unexpected php-3 cleanup")
            print("php-3", len(p), len(q), "extra deletion d -1 0")
    require(not pending and totals == [391178, 390940], "Incomplete replay or totals")
    require(affected == {"SATLIB": 199, "Mixed": 2, "pigeonhole": 1}, str(affected))
    require(extra == {"SATLIB": 231, "Mixed": 6, "pigeonhole": 1}, str(extra))
    print("Family | changed cases | extra deletions")
    for family in sorted(affected):
        print(family, affected[family], extra[family], sep=" | ")
    print("PASS | 3583 archived counts matched | current and reconstructed", *totals)
    print("Both checkers accepted both versions of all 202 changed cases.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dpr-trim", required=True, type=Path)
    checker = parser.parse_args().dpr_trim.resolve()
    require(checker.is_file() and os.access(checker, os.X_OK), "Missing dpr-trim executable")
    source = logging_build.patched_source()
    require(digest(source.encode()) == SOURCE_HASH and source.count(REGISTER) == 1,
            "Default writer changed. Use the addendum revision.")
    alternate = source.replace(REGISTER, "")
    with ExitStack() as stack:
        current = logging_build.ProofSolver()
        stack.callback(shutil.rmtree, current.tmp)
        with patch.object(logging_build, "patched_source", return_value=alternate):
            reconstructed = logging_build.ProofSolver()
        stack.callback(shutil.rmtree, reconstructed.tmp)
        for solver, expected in ((current, source), (reconstructed, alternate)):
            actual = (Path(solver.tmp) / "locklab.cpp").read_bytes()
            require(actual == expected.encode(), "Unexpected generated source")
            print("Generated C++ SHA-256", digest(actual))
        replay(current, reconstructed, str(checker))


if __name__ == "__main__":
    main()
