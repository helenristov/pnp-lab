"""Join the saved experiments by case ID. No solver selects a method from labels."""
import argparse
from collections import Counter
import csv
import gzip
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
LAB = HERE.parent
ROOT = LAB.parent
BENCH = ROOT / "benchmarks"
ARCHIVE = BENCH / "data"
COMPETITION = BENCH / "unified/competition/results"
DECISIONS = {"SAT", "UNSAT"}


def unique(rows):
    result = {}
    for row in rows:
        name = row["case"]
        assert name not in result, name
        result[name] = row
    return result


def read(path):
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def verify_key(n, clauses, key):
    assert len(key) == n and set(key) <= {"0", "1"}
    for clause in clauses:
        assert any((key[abs(literal)-1] == "1") == (literal > 0) for literal in clause)


def suite():
    manifest = unique(read(ARCHIVE / "manifest.csv"))
    truth = unique(read(ARCHIVE / "labels.csv"))
    cases = {}
    with gzip.open(ARCHIVE / "inputs.jsonl.gz", "rt") as stream:
        for case, family, n, clauses in map(json.loads, stream):
            assert case not in cases
            info = manifest[case]
            assert info["family"] == truth[case]["family"] == family
            assert int(info["n"]) == n and int(info["m"]) == len(clauses)
            cnf = f"p cnf {n} {len(clauses)}\n" + "".join(
                " ".join(map(str, c)) + " 0\n" for c in clauses)
            digest = hashlib.sha256(cnf.encode("ascii")).hexdigest()
            assert digest == info["cnf_sha256"]
            cases[case] = (family, truth[case]["expected"], n, clauses, digest)
    assert len(cases) == 2160 and cases.keys() == truth.keys() == manifest.keys()
    return cases


def precision(cases):
    # The benchmark's own verifier checks the evidence for the reference labels.
    seen = set()
    pairs = {i: Counter() for i in range(1, 6)}
    with gzip.open(COMPETITION / "runs.csv.gz", "rt", newline="") as stream:
        for a in csv.DictReader(stream):
            if a["solver"] != "unified":
                continue
            name, r = a["case"], int(a["round"])
            family, expected, n, clauses, _ = cases[name]
            assert (name, r) not in seen and r in pairs
            seen.add((name, r))
            assert a["family"] == family and a["expected"] == expected
            status = a["status"]
            if status == "SAT":
                verify_key(n, clauses, a["key"])
            pairs[r][expected, status] += 1
    assert len(seen) == 5 * len(cases)
    totals = []
    for r, counts in pairs.items():
        tp, fp = counts["SAT", "SAT"], counts["UNSAT", "SAT"]
        tn, fn = counts["UNSAT", "UNSAT"], counts["SAT", "UNSAT"]
        pending = len(cases) - tp - fp - tn - fn
        assert (tp, fp, tn, fn, pending) == (1095, 0, 1065, 0, 0)
        totals.append(dict(round=r, formulas=len(cases), true_sat=tp, false_sat=fp,
                           true_unsat=tn, false_unsat=fn, unresolved=pending,
                           sat_precision=tp / (tp + fp), accuracy=(tp + tn) / len(cases)))
    return totals


def combine(cases):
    first = unique(a for a in read(LAB / "choices/data/archive.csv") if a["case"] in cases)
    exact = unique(read(LAB / "choices/data/followup.csv"))
    blocks = unique(read(LAB / "repetition/data/archive.csv"))
    tables = unique(read(LAB / "interfaces/data/archive.csv"))
    diagnostic = unique(read(LAB / "interfaces/data/classification.csv"))
    strong = unique(read(LAB / "safe-moves/data/cases4.csv"))
    odd = unique(a for a in read(LAB / "safe-moves/data/odd.csv")
                 if a["group"] in ("Mixed", "SATLIB", "Parity"))
    assert len(exact) == 58
    assert exact.keys() == {k for k, a in first.items()
                            if a["family"] != "SATLIB" and a["status"] == "OUTSIDE"}
    for rows in (first, blocks, tables, diagnostic, strong, odd):
        assert rows.keys() == cases.keys()

    result = []
    for name, (family, expected, n, clauses, digest) in cases.items():
        a, b, c, d, e, f = (s[name] for s in (first, blocks, tables, diagnostic, strong, odd))
        g = exact.get(name, a)
        assert expected == d["unified"]
        assert f["group"] == family and f["sha256"] == c["sha256"] == digest
        assert b["status"] == c["note15"] == d["note15"]
        assert c["status"] == d["first"] and e["previous"] == d["verdict"]
        assert d["verdict"] in (expected, "proved above cap")
        assert f["answer"] in ("OPEN", "SAT")
        for row in (a, b, c, d, e, g):
            assert row["expected"] == expected and row["family"] == family
        for row in (a, b, c, e, f, g):
            assert int(row["n"]) == n and int(row["m"]) == len(clauses)
            status = row.get("status", row.get("answer"))
            assert status in ("OUTSIDE", "OPEN", expected)
            if status == "SAT":
                verify_key(n, clauses, row["key"])
        flags = dict(rank=a["status"], blocks=b["status"], tables=c["status"],
                     rewrite_tables=e["answer"], parity_key=f["answer"])
        # These unions describe already measured decisions. They are not timing runs.
        covered = [x for x in flags.values() if x in DECISIONS]
        expanded = covered + [x for x in [g["status"], d["verdict"]] if x in DECISIONS]
        assert all(x == expected for x in expanded)
        result.append(dict(case=name, family=family, expected=expected, unified=d["unified"],
                           **flags, rank_followup=g["status"], table_diagnostic=d["verdict"],
                           capped_union=covered[0] if covered else "OPEN",
                           expanded_union=expanded[0] if expanded else "OPEN"))
    return result


def counts(rows):
    summary = []
    for field in ("rank", "rank_followup", "blocks", "tables", "table_diagnostic",
                  "rewrite_tables", "parity_key", "capped_union", "expanded_union", "unified"):
        for family in ("All", "SATLIB", "Mixed", "Parity"):
            group = [a for a in rows if family == "All" or a["family"] == family]
            yes = sum(a[field] == "SAT" for a in group)
            no = sum(a[field] == "UNSAT" for a in group)
            summary.append(dict(method=field, family=family, inputs=len(group), sat=yes, unsat=no,
                                decided=yes+no, unresolved=len(group)-yes-no))
    assert [r["decided"] for r in summary if r["family"] == "All"] == [
        102, 130, 2, 81, 92, 2065, 40, 2074, 2088, 2160]
    return summary


def compare(name, rows, write):
    out = io.StringIO(newline="")
    writer = csv.DictWriter(out, fieldnames=rows[0].keys(), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    expected = out.getvalue().encode()
    path = HERE / name
    if write:
        path.write_bytes(expected)
    else:
        assert path.read_bytes() == expected, name


def run_all(jobs):
    commands = [
        (LAB / "choices", "replay.py", "--repo", ROOT),
        (LAB / "repetition", "replay.py", "--repo", ROOT),
        (BENCH / "reuse", "audit.py", "--repo", ROOT),
        (BENCH / "reuse", "fallback.py", "--repo", ROOT),
        (LAB / "interfaces", "replay.py"),
        (LAB / "safe-moves", "replay.py", "--jobs", str(jobs)),
    ]
    for folder, *args in commands:
        print("Replaying", folder.relative_to(ROOT), args[0], flush=True)
        subprocess.run([sys.executable, "-B", *args], cwd=folder, check=True)


def main():
    if not __debug__:
        sys.exit("Use assertions. Remove -O or PYTHONOPTIMIZE.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Update the four combined CSV files")
    parser.add_argument("--full", action="store_true", help="Also regenerate Notes 14–17 and audit the comparison")
    parser.add_argument("--jobs", type=int, default=4, help="Workers for the Note 17 replay")
    args = parser.parse_args()
    if args.jobs < 1:
        parser.error("--jobs must be positive")
    cases = suite()
    scores = precision(cases)
    rows = combine(cases)
    summary = counts(rows)
    pending = [r for r in rows if r["expanded_union"] == "OPEN"]
    assert Counter(r["expected"] for r in pending) == {"SAT": 63, "UNSAT": 9}
    compare("precision.csv", scores, args.write)
    compare("coverage.csv", summary, args.write)
    compare("cases.csv", rows, args.write)
    compare("remaining.csv", pending, args.write)
    print("Unified in each of 5 rounds: 1,095 true SAT, 1,065 true UNSAT, zero errors or unresolved calls.")
    print("Distinct formulas decided across capped passes: 2,074. Including diagnostics: 2,088.")
    print("72 left by those methods: 63 SAT and 9 UNSAT. Unified answered all 72.", flush=True)
    if args.full:
        run_all(args.jobs)


if __name__ == "__main__":
    main()
