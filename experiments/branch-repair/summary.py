"""Summarize the paper's tables from audit.csv and verify its numerical examples."""
from collections import Counter
from pathlib import Path
import csv
import hashlib
from solver import read, solve
from audit import all_cubes, check, masks, count
from experiment import CONFIG, RESULTS

HERE = Path(__file__).resolve().parent


def summarize():
    with (RESULTS / "audit.csv").open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 320 * len(CONFIG)
    for group in ("selected", "fresh"):
        print(f"\n{group.upper()}")
        print("mode        SAT    UNSAT   UNKNOWN   decided    unit calls")
        decisions = {}
        for mode in CONFIG:
            sample = [r for r in rows if r["group"] == group and r["mode"] == mode]
            stat = Counter(r["status"] for r in sample)
            decisions[mode] = {r["sha256"] for r in sample if r["status"] != "UNKNOWN"}
            total = sum(int(r["up_calls"]) for r in sample)
            print(f'{mode:10s} {stat["SAT"]:4d} {stat["UNSAT"]:7d} {stat["UNKNOWN"]:9d}'
                  f' {len(decisions[mode]):9d} {total:13,d}')
        full = [r for r in rows if r["group"] == group and r["mode"] == "repair2"]
        print("Exact unsatisfiable count", sum(int(r["solutions"]) == 0 for r in full))
        print("New SAT decisions with a two-sided move",
              sum(r["status"] == "SAT" and int(r["two_sided"]) > 0
                  and r["sha256"] not in decisions["control2"] for r in full))
        for mode in ("control2", "direct2", "cap1", "cap5"):
            print("Paired comparison against", mode, "gained",
                  len(decisions["repair2"] - decisions[mode]), "lost",
                  len(decisions[mode] - decisions["repair2"]))
        print("Decisions beyond cap 5, with size, ID, largest block and most bits changed")
        for r in full:
            if r["sha256"] in decisions["repair2"] - decisions["cap5"]:
                print(*(r[k] for k in ("n", "id", "max_width", "max_change")))


def example():
    n, rows = read(HERE / "examples/case24-100.cnf")
    cubes = list(all_cubes(rows))
    result = solve(n, rows)
    rules = list(map(masks, rows))
    stats = check(n, rules, cubes, result)
    assert stats["max_width"] == 20 and stats["max_change"] == 17
    assert count(n, cubes) == 24
    assert sum(1 << (n - (p | q | 16).bit_count()) for p, q in cubes if not (q & 16)) == 17
    assert result["key"] == "101001010000000110000100"
    old = "110010001101101001101011"
    new = "101000010000000110000100"
    for bits in (old, new):
        p = int(bits[::-1], 2)
        assert all((p & a) or (~p & b) for a, b in rules)
    assert sum(a != b for a, b in zip(old, new)) == 17
    pos, neg = masks(result["trace"][1]["values"])
    assert ((int(old[::-1], 2) & ~neg) | pos) == int(new[::-1], 2)
    short = [tuple(t for t in c if t != 20) for c in rows if -20 not in c]
    untouched = [c for c in short if not any(t in result["trace"][1]["values"] for t in c)]
    assert len(short) == 87 and untouched == [(6, -7, 11)]
    print("\nVerified the 24-dial example, key counts and 17-bit transformation.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O.")
    summarize()
    example()
    for fname in ("runs.jsonl", "audit.csv", "cohort.csv"):
        path = (HERE if fname == "cohort.csv" else RESULTS) / fname
        print(hashlib.sha256(path.read_bytes()).hexdigest(), fname)
