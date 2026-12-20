"""Compare the original engine and C++ SCC on short, fallback-heavy panels.

Run python3 -BS solvers/scc/tests/paired_backends.py > paired.csv
Alternate which call runs first within and across 20 passes. Each pair uses
the same warmed original engine, including the same compiled shared library.
"""
import csv
import sys
from pathlib import Path
from statistics import median
from time import perf_counter_ns

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from solvers.scc.tests.compare_backends import verify_baseline
from solvers.scc.tests.compare_runtime import panels
from solvers.scc.tests.wider import stable
from solvers.scc.native_scc import NativeSCC
from solvers.scc.unified_scc import UnifiedSCC


def paired_pass(fns, examples, trial):
    elapsed = [0, 0]
    nodes = [0, 0]
    routes = dict(binary=0, direct=0, implication=0, fallback=0)
    for j, (n, rows, sat) in enumerate(examples):
        results = [None, None]
        first = (trial + j) % 2
        for idx in (first, 1 - first):
            solve = fns[idx]
            start = perf_counter_ns()
            result = solve(n, rows)
            elapsed[idx] += perf_counter_ns() - start
            results[idx] = result
            del result
        for idx, answer in enumerate(results):
            assert answer["status"] == ("SAT" if sat else "UNSAT")
            nodes[idx] += answer.get("work", answer)["nodes"]
            if sat:
                key = answer["key"]
                assert len(key) == n and set(key) <= set("01")
                assert all(any((key[abs(x)-1] == "1") == (x > 0) for x in row)
                           for row in rows)
            else:
                assert answer["key"] is None
        updated = results[1]
        if "two_sat" not in updated:
            assert stable(results[0]) == stable(updated)
            routes["fallback"] += 1
        else:
            routes[updated.get("coverage", {}).get("method", "binary")] += 1
    return elapsed, nodes, routes


def main():
    if len(sys.argv) != 1 or not __debug__:
        raise SystemExit("Use python3 -BS solvers/scc/tests/paired_backends.py")
    expected = verify_baseline()
    pools = panels()
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["panel", "engine", "trial", "count", "fallback",
                  "original_ns", "fast_ns", "delta_ns_per_call"])
    for label, cls in (("Unified", UnifiedSCC), ("Native", NativeSCC)):
        scc = cls(backend="cpp")
        assert scc.solve(4, [(1, 2, 3)])["status"] == "SAT"
        assert scc.backend == "cpp" and scc._original is not None
        fns = (scc._original.solve, scc.solve)
        for group in ("fallback", "repairs", "mixed"):
            examples = pools[group]
            sat_count = sum(case[2] for case in examples)
            deltas = []
            for trial in range(20):
                elapsed, nodes, routes = paired_pass(fns, examples, trial)
                counts = (len(examples), sat_count, *nodes, *routes.values())
                assert counts == expected[group, label], (group, label, counts)
                diff = (elapsed[1] - elapsed[0]) / len(examples)
                out.writerow([group, label, trial + 1, len(examples),
                              routes["fallback"], *elapsed, round(diff, 3)])
                deltas.append(diff)
                sys.stdout.flush()
            print(group, label, "median paired change (microseconds/call)",
                  round(median(deltas)/1000, 3), file=sys.stderr)


if __name__ == "__main__":
    main()
