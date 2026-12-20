"""Summarize complete compare_backends.py and paired_backends.py CSV files."""
import csv
import sys
from itertools import permutations
from pathlib import Path
from statistics import median

PANELS = ("binary118", "strict69_unsat", "strict69_sat", "direct_small",
          "direct_paths", "direct_groups_other", "implication", "fallback",
          "mixed", "repairs")
ENGINES = ("Unified", "Native")
ORDERS = {"-".join(p) for p in permutations(("original", "scc", "fast"))}


def read(path):
    with Path(path).open(newline="") as source:
        return list(csv.DictReader(source))


def summarize(trials, paired):
    data, pairs = read(trials), read(paired)
    assert len(data) == len(pairs) == 120
    for panel in PANELS:
        for name in ENGINES:
            group = [r for r in data if (r["panel"], r["engine"]) == (panel, name)]
            assert len(group) == 6 and {r["order"] for r in group} == ORDERS
            assert {int(r["trial"]) for r in group} == set(range(1, 7))
            assert all(r["scc_nodes"] == r["fast_nodes"] for r in group)
            fields = ("count", "sat", "original_nodes", "scc_nodes",
                      "binary", "direct", "implication", "fallback")
            assert len({tuple(r[k] for k in fields) for r in group}) == 1
            n = int(group[0]["count"])
            assert sum(int(group[0][k]) for k in fields[4:]) == n
            times = [median(int(r[col]) for r in group)/1e6
                     for col in ("original_ns", "scc_ns", "fast_ns")]
            original, scc, fast = times
            wins = sum(int(r["fast_ns"]) < int(r["original_ns"]) for r in group)
            small = [r for r in pairs if (r["panel"], r["engine"]) == (panel, name)]
            delta, relative = "", ""
            if panel in ("fallback", "repairs", "mixed"):
                assert len(small) == 20
                assert {int(r["trial"]) for r in small} == set(range(1, 21))
                assert all(int(r["count"]) == n and r["fallback"] == group[0]["fallback"]
                           for r in small)
                delta = median((int(r["fast_ns"]) - int(r["original_ns"]))/n/1000
                               for r in small)
                relative = median(int(r["fast_ns"])/int(r["original_ns"]) for r in small)
            yield (panel, name, n, original, scc, fast, original/fast, scc/fast,
                   wins, delta, relative)


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 3:
        raise SystemExit("Use python3 -BS summarize_backends.py trials.csv paired.csv")
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["group", "engine", "cases", "original_ms", "scc_ms", "fast_ms",
                     "original_div_fast", "scc_div_fast", "fast_beats_original_of_6",
                     "paired_delta_us", "paired_fast_div_original"])
    for row in summarize(*sys.argv[1:]):
        writer.writerow([round(x, 5) if type(x) is float else x for x in row])
