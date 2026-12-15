"""Recompute the ten-way ranking after removing the impossible parity cases.

Read the timed calls without running a solver. Write a CSV to stdout. The first
two groups partition the full sample. A timeout or unknown costs two seconds.
"""
import csv
import gzip
from pathlib import Path
import sys
from collections import defaultdict
from statistics import median

RESULTS = Path(__file__).resolve().parent / "results"


def main():
    totals = defaultdict(int)
    times = defaultdict(list)
    inputs = {}
    with gzip.open(RESULTS / "runs.csv.gz", "rt", newline="") as f:
        for row in csv.DictReader(f):
            name, solver = row["case"], row["solver"]
            odd = (row["family"], row["expected"]) == ("Parity", "UNSAT")
            assert inputs.setdefault(name, odd) == odd
            if row["status"] in ("TIMEOUT", "UNKNOWN"):
                ns = 2_000_000_000
            else:
                assert row["status"] == row["expected"]
                ns = int(row["ns"])
            totals[odd, solver] += ns
            times[name, solver].append(ns)

    with (RESULTS / "summary.csv").open(newline="") as f:
        reference = {r["solver"]: float(r["par2_mean_ms"]) for r in csv.DictReader(f)
                     if r["group"] == "All"}
    assert len(inputs) == 2160 and sum(inputs.values()) == 40 and len(reference) == 10
    assert len(times) == len(inputs) * len(reference)
    assert all(len(times[name, s]) == 5 for name in inputs for s in reference)
    assert sum(median(times[name, "glucose42"]) < median(times[name, "unified"])
               for name in inputs) == 2090

    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["set", "locks", "calls_per_solver", "rank", "solver", "par2_mean_ms"])
    for label, groups in [("Parity UNSAT", [True]), ("All except parity UNSAT", [False]),
                          ("All", [True, False])]:
        count = sum(odd in groups for odd in inputs.values())
        scores = {s: sum(totals[g, s] for g in groups) / (5 * count * 1_000_000)
                  for s in reference}
        for rank, solver in enumerate(sorted(scores, key=scores.get), 1):
            if label == "All":
                assert abs(reference[solver] - scores[solver]) <= 0.00000051
            writer.writerow([label, count, 5 * count, rank, solver, f"{scores[solver]:.6f}"])


if __name__ == "__main__":
    main()
