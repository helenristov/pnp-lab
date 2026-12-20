"""Time the existing Paper 06 inputs through the original engines and Python SCC backends.

Run from the repo root with python3 -BS solvers/scc/tests/compare_runtime.py.
The CSV on stdout contains individual trial totals. Progress goes to stderr.
Timings are observations on this machine, never pass/fail thresholds.
"""
import csv
import json
import sys
from contextlib import redirect_stdout
from pathlib import Path
from statistics import median
from time import perf_counter_ns

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
from solvers.scc._scc_common import read_dimacs
from solvers.scc.native_scc import NativeSCC, _original_native
from solvers.scc.unified_scc import UnifiedSCC, _original_unified
from solvers.scc.tests.verify_coverage import direct_inputs, census
from solvers.scc.tests.wider import sample, truth_table


def panels():
    paper = ROOT / "research-papers/06"
    with (paper / "results/runs.csv").open(newline="") as source:
        status = {r["id"]: r["status"] for r in csv.DictReader(source)
                  if r["engine"] == "Unified"}
    cases = json.loads((paper / "checks/cases.json").read_text())
    repairs = [(r["n"], list(map(tuple, r["clauses"])), status[r["id"]] == "SAT")
               for r in cases]
    wider = [(n, rows, bool(truth_table(n, rows)[0])) for n, rows in sample()]
    direct = list(direct_inputs())
    implied, rejected = [], []

    def save(n, rows, sat, method):
        (implied if method else rejected).append((n, rows, sat))

    # Collect the exact same controls as the correctness test, off the clock.
    with redirect_stdout(sys.stderr):
        list(census(4, 6, [UnifiedSCC(backend="python")], True, on_selected=save))
    assert [len(x) for x in (repairs, wider, direct, implied, rejected)] == [
        164, 512, 4303, 6624, 608]
    examples = HERE.parent / "examples"
    binary = (*read_dimacs(examples / "connected-w7-k16.cnf"), False)
    assert direct[-2] == (*read_dimacs(examples / "chain16-strict.cnf"), False)
    assert direct[-1][2] and direct[-1][0] == 69
    return {
        "binary118": [binary],
        "strict69_unsat": [direct[-2]],
        "strict69_sat": [direct[-1]],
        "direct_small": direct[:4095],
        "direct_paths": direct[4095:4167],
        "direct_groups_other": direct[4167:-2],
        "implication": implied,
        "fallback": rejected,
        "mixed": wider,
        "repairs": repairs,
    }


def batch(solver, inputs, updated):
    elapsed = nodes = 0
    routes = dict(binary=0, direct=0, implication=0, fallback=0)
    solve = solver.solve
    for n, rows, sat in inputs:
        start = perf_counter_ns()
        answer = solve(n, rows)
        elapsed += perf_counter_ns() - start
        assert answer["status"] == ("SAT" if sat else "UNSAT")
        if sat:
            key = answer["key"]
            assert len(key) == n and set(key) <= set("01")
            assert all(any((key[abs(x)-1] == "1") == (x > 0) for x in c) for c in rows)
        else:
            assert answer["key"] is None
        nodes += answer.get("work", answer)["nodes"]
        if updated:
            route = answer.get("coverage", {}).get("method")
            routes[route or ("binary" if "two_sat" in answer else "fallback")] += 1
        del answer
    return elapsed, nodes, *routes.values()


def main():
    if not __debug__:
        raise SystemExit("Checks require assertions")
    pools = panels()
    engines = {"Unified": (_original_unified(), UnifiedSCC(backend="python")),
               "Native": (_original_native(False), NativeSCC(backend="python"))}
    # Warm both original widths, the delayed fallback loaders and the SCC route.
    for pair in engines.values():
        for solver in pair:
            for n in (4, 69):
                assert solver.solve(n, [(1, 2, 3)])["status"] == "SAT"
                assert solver.solve(n, [(1,), (-1,)])["status"] == "UNSAT"

    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["panel", "engine", "trial", "first", "count", "sat",
                     "original_ns", "scc_ns", "original_nodes", "scc_nodes",
                     "binary", "direct", "implication", "fallback"])
    for name, rows in pools.items():
        for engine, pair in engines.items():
            before, after = [], []
            expected = None
            for trial in range(8):
                # Same input and row order. Each version runs first four times.
                first = trial % 2
                data = {}
                for i in (first, 1 - first):
                    data[i] = batch(pair[i], rows, i == 1)
                counts = (data[0][1], *data[1][1:])
                if expected is None:
                    expected = counts
                assert counts == expected and sum(counts[2:]) == len(rows)
                before.append(data[0][0])
                after.append(data[1][0])
                writer.writerow([name, engine, trial + 1, "scc" if first else "original",
                                 len(rows), sum(r[2] for r in rows),
                                 before[-1], after[-1], *counts])
                sys.stdout.flush()
            print(name, engine, "median ms", median(before)/1e6, median(after)/1e6,
                  "ratio", median(before)/median(after), counts, file=sys.stderr, flush=True)


if __name__ == "__main__":
    main()
