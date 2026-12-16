"""Cross-check Notes 18 and 19 from the repository using only standard Python.

The saved demonstration checks every setting of the supplied seven-bit cover.
Use --full to rediscover the covers and regenerate and check the proof trees.
"""
import argparse
import csv
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
A = HERE / "exception-choices"
B = HERE / "overlapping"


def table(folder, file):
    with (folder / "results" / file).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def check_manifest(folder):
    for line in (folder / "SHA256SUMS.txt").read_text().splitlines():
        checksum, rel = line.split("  ", 1)
        assert hashlib.sha256((folder / rel).read_bytes()).hexdigest() == checksum, rel


def seven():
    details = json.loads((A / "results/map.json").read_text())
    other = json.loads((B / "results/example.json").read_text())
    raw = (A / "results/lock128.cnf").read_bytes()
    assert raw == (B / "results/example.cnf").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == details["digest"]
    header, *body = raw.decode("ascii").splitlines()
    clauses = [list(map(int, row.split()[:-1])) for row in body]
    assert header == "p cnf 128 545" and len(clauses) == 545
    cube = details["propagated"]
    free = [i + 1 for i, bit in enumerate(cube) if bit == "*"]
    assert cube == other["cube"] and free == other["free"] == details["free"]
    assert len(cube) == 128 and len(free) == 7
    records = []
    for folder, name in [(A, "lock128.csv"), (B, "example-keys.csv")]:
        data = table(folder, name)
        records.append({r["key"]: r for r in data})
        assert len(data) == len(records[-1]) == 128
    weights = []
    for bits in itertools.product("01", repeat=len(free)):
        replacements = iter(bits)
        key = "".join(next(replacements) if b == "*" else b for b in cube)
        counts = [sum((key[abs(x)-1] == "1") == (x > 0) for x in c) for c in clauses]
        mask = "".join("1" if v % 2 == 0 else "0" for v in counts)
        for data in records:
            row = data[key]
            assert row["exceptions"] == mask and int(row["SAT"]) == (min(counts) > 0)
        if min(counts) > 0:
            weights.append(mask.count("1"))
    assert (len(weights), min(weights), max(weights)) == (50, 210, 222)
    print("128 dials, 121 fixed. Free dials", *free)
    print("Checked 128 settings against all 545 clauses. Found 50 keys with 210–222 exceptions per key.")


def outcomes():
    for filename in ("census.csv", "refined.csv", "lock128.csv"):
        assert (A / "results" / filename).read_bytes() == (B / "reference" / filename).read_bytes()
    assert (A / "results/note17-budget.csv").read_bytes() == (HERE / "safe-moves/data/budget.csv").read_bytes()
    original = {r["seed"]: r for r in table(A, "census.csv")}
    assert len(original) == 328
    assert Counter(r["status"] for r in original.values()) == {"SAT": 186, "UNSAT": 142}
    totals = []
    for panel, size in (("existing", 328), ("fresh", 144)):
        records = table(B, panel + "-checked.csv")
        if panel == "existing":
            for r in records:
                prior = original[r["seed"]]
                assert prior["sha256"] == r["sha256"]
                if r["answer"] != "OPEN":
                    assert prior["keys"] == r["keys"] and prior["status"] == r["answer"]
        controls = table(B, "controls.csv") if panel == "fresh" else []
        records.extend(r for r in controls if r["task"] == "cover")
        for task, data in [("cover", records), ("decision", [r for r in controls if r["task"] == "decision"])]:
            for mode in sorted({r["mode"] for r in data}):
                rows = [r for r in data if r["mode"] == mode]
                assert len(rows) == len({r["seed"] for r in rows}) == size
                assert all(int(r["nodes"]) <= int(r["n"])**2 for r in rows)
                line, = [r for r in table(B, "summary.csv") if (r["source"], r["task"], r["mode"]) == (panel, task, mode)]
                counts = Counter(r["answer"] for r in rows)
                assert all(counts[k] == int(line[k]) for k in ("SAT", "UNSAT", "OPEN"))
                assert int(line["nodes"]) == sum(int(r["nodes"]) for r in rows)
                if mode in ("count", "signed3"):
                    totals.append((panel, task, mode, size - counts["OPEN"]))
    assert [v[-1] for v in totals] == [300, 321, 84, 128, 110, 141]
    for row in totals:
        print(*row)
    stress = table(B, "stress.csv")
    assert len(stress) == 96 and all(row["same_Ab"] == "1" for row in stress)
    assert Counter((r["state"], r["original_keys"], r["keys"]) for r in stress if r["n"] == "256") == {
        ("active", "16", "12"): 8, ("impossible", "16", "0"): 8}
    subprocess.run([sys.executable, "-B", "demo.py"], cwd=B, check=True)


def main():
    if not __debug__:
        raise SystemExit("Run with Python assertions enabled.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true")
    parser.add_argument("--jobs", default=4, type=int)
    parser.add_argument("--example", action="store_true", help="Check only the seven-dial residual.")
    args = parser.parse_args()
    if args.jobs < 1 or (args.example and args.full):
        parser.error("Use positive jobs and either --example or --full.")
    seven()
    if args.example:
        return
    check_manifest(A)
    check_manifest(B)
    outcomes()
    if args.full:
        jobs = str(args.jobs)
        for folder, extra in ((A, ["--full", "--jobs", jobs, "--repo", str(HERE.parent)]), (B, [jobs])):
            subprocess.run([sys.executable, "-B", "replay.py", *extra], cwd=folder, check=True)
    print("Checked Notes 18 and 19. Recorded clock readings are retained.")


if __name__ == "__main__":
    main()
