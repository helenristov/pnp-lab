"""Compare original engines and Python and C++ SCC backends on Paper 06 inputs.

Run python3 -BS solvers/scc/tests/compare_backends.py > trials.csv
Build the C++ extension first. The CSV uses scc for Python and fast for C++.

Each row records summed wall-clock nanoseconds inside warm solve() calls.
Construction, I/O, compilation, harness setup and external checks are
outside those intervals. The two SCC variants must agree on route counts.
"""
import csv
import hashlib
import sys
from pathlib import Path
from statistics import median


ROOT = Path(__file__).resolve().parents[3]
VERSIONS = ("original", "scc", "fast")
# Each half puts each implementation in each position once. Across both
# halves every permutation occurs once, balancing predecessor effects.
ORDERS = ("012", "120", "201", "210", "021", "102")
COUNTS = ("count", "sat", "original_nodes", "scc_nodes",
          "binary", "direct", "implication", "fallback")


def verify_baseline():
    """Pin original engine sources and the historical reference counts."""
    paper = ROOT / "research-papers/06"
    reference = ROOT / "solvers/scc/tests/coverage/runtime.csv"

    def check(path, expected):
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise SystemExit(f"Different baseline file: {path}")

    sources = paper / "checks/sources.sha256"
    check(sources, "1ad02c15d2c239ba289137a74497c8a6e2d56e7bbfff124443c691624bc948db")
    for line in sources.read_text().splitlines():
        digest, relative = line.split("  ", 1)
        check(ROOT / relative, digest)
    check(reference, "edf63a1da8f922c3b1839d40c61035c07ec8b95a209157ac3e57f0c0c1d76572")
    check(paper / "checks/cases.json",
          "5c8962befa1a6b0367327c5db298932417aa1d632acee4f3171f9aefa03a764a")
    check(paper / "results/runs.csv",
          "23eae55fd25a11c46f16b752d3ecb1c52347d057b51934e9e08fab9359326036")
    expected = {}
    with reference.open(newline="") as f:
        for row in csv.DictReader(f):
            key = row["panel"], row["engine"]
            values = tuple(int(row[k]) for k in COUNTS)
            assert expected.setdefault(key, values) == values
    assert len(expected) == 20
    return expected


def main():
    if len(sys.argv) != 1 or not __debug__:
        raise SystemExit("Use python3 -BS solvers/scc/tests/compare_backends.py")
    expected = verify_baseline()
    sys.path.insert(0, str(ROOT))
    from solvers.scc.tests.compare_runtime import batch, panels
    from solvers.scc.native_scc import NativeSCC, _original_native
    from solvers.scc.unified_scc import UnifiedSCC, _original_unified

    pools = panels()
    assert len(pools) == 10 and sum(map(len, pools.values())) == 12212
    engines = {
        "Unified": (_original_unified(), UnifiedSCC(backend="python"), UnifiedSCC(backend="cpp")),
        "Native": (_original_native(False), NativeSCC(backend="python"), NativeSCC(backend="cpp")),
    }
    # Exercise both engine widths, lazy imports and each path before timing.
    warm = [(4, [(1, 2, 3)], True), (69, [(1, 2, 3)], True),
            (4, [(1,), (-1,)], False), pools["direct_small"][0],
            pools["implication"][0]]
    for group in engines.values():
        for i, solver in enumerate(group):
            result = batch(solver, warm, updated=i != 0)
            if i:
                assert solver.backend == ("python" if i == 1 else "cpp")
                assert result[2:] == (1, 1, 1, 2)

    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["panel", "engine", "trial", "order", "count", "sat",
                     "original_ns", "scc_ns", "fast_ns", "original_nodes",
                     "scc_nodes", "fast_nodes", "binary", "direct",
                     "implication", "fallback"])
    for panel, rows in pools.items():
        sat = sum(item[2] for item in rows)
        for engine, group in engines.items():
            totals = []
            for trial, order in enumerate(ORDERS, 1):
                results = {}
                for i in map(int, order):
                    results[i] = batch(group[i], rows, updated=i != 0)
                # Compare route and search totals with the published records
                # as well as with the other SCC implementation in this trial.
                assert results[1][1:] == results[2][1:], (panel, engine, trial)
                counts = (len(rows), sat, results[0][1], *results[1][1:])
                assert counts == expected[panel, engine], (panel, engine, counts)
                times = tuple(results[i][0] for i in range(3))
                totals.append(times)
                sequence = "-".join(VERSIONS[int(i)] for i in order)
                writer.writerow([panel, engine, trial, sequence, len(rows), sat,
                                 *times, results[0][1], results[1][1], *results[2][1:]])
                sys.stdout.flush()
            summary = [f"{median(col)/1e6:.4f}" for col in zip(*totals)]
            print(panel, engine, "median ms (original, scc, fast)", *summary,
                  file=sys.stderr, flush=True)


if __name__ == "__main__":
    main()
