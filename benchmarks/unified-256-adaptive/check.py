"""Recalculate Note 25 completion counts and costs from the three recorded runs."""
import csv
from pathlib import Path
from statistics import mean, median

ROOT = Path(__file__).resolve().parent

def read(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))

def include(row, group):
    if group == "AIM200":
        return row["id"].startswith("aim-200-")
    if group.startswith("Without"):
        return row["group"] != group[7:]
    return group in ("All", row["group"])

def main():
    rows, scores = read("times.csv"), read("scores.csv")
    methods = set(rows[0]) - {"id", "group", "label"}
    assert len(methods) == 9 and len(rows) == len({r["id"] for r in rows}) == 1616
    assert len(scores) == len({(r["group"], r["solver"]) for r in scores}) == 117
    completed = {}
    for score in scores:
        group, method = score["group"], score["solver"]
        sample = [r for r in rows if include(r, group)]
        calls, medians, solved = [], [], set()
        sat = timeouts = 0
        for row in sample:
            values = row[method].split("/")
            assert len(values) == 3 and row["label"] in ("SAT", "UNSAT")
            assert all(v == "T" or 0 <= int(v) <= 1000000 for v in values)
            times = [2000 if v == "T" else int(v) / 1000 for v in values]
            calls.extend(times)
            timeouts += values.count("T")
            if "T" not in values:
                solved.add(row["id"])
                medians.append(median(times))
                sat += row["label"] == "SAT"
        counts = len(sample), len(solved), sat, len(solved) - sat, timeouts
        fields = ("total", "solved", "sat", "unsat", "timeout_calls")
        assert counts == tuple(int(score[k]) for k in fields), score
        assert abs(mean(calls) - float(score["par2_ms"])) <= 0.000051, score
        assert abs(mean(medians) - float(score["mean_case_median_ms"])) <= 0.000051, score
        if group == "All":
            completed[method] = solved
    assert set(completed) == methods
    added = completed["matched"] - completed["improved"]
    assert len(added) == 14 and all(k.startswith("aim-") for k in added)
    assert completed["improved"] <= completed["matched"]
    print("Verified 43,632 timings and 117 score rows. Adaptive gained 14 AIM cases and lost none.")

if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O to enable checks.")
    main()
