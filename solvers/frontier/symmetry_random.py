"""Does the test-only symmetry repair cost anything on formulas with no symmetry?

    python3 solvers/frontier/symmetry_random.py

Linux or WSL with g++. Runs the released Native build and the symmetry build
on the scaling test's first 10 random 3-SAT formulas (ratio 4.26) at 50,
100, 150 and 200 variables, and on its first 5 hidden Horn, 3-XOR and banded
formulas at 100 variables. Answers must agree. Writes
results/symmetry-random.csv and prints a summary.
"""
import csv
import statistics
import sys
from pathlib import Path
from time import perf_counter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import pigeonhole_repairs as P  # noqa: E402
import scale  # noqa: E402

CASES = ([("Random 3-SAT, ratio 4.26", n, s) for n in (50, 100, 150, 200) for s in range(10)] +
         [(f, 100, s) for f in list(scale.FAMILIES)[1:] for s in range(5)])


def main():
    builds = {"released": P.build_native(P.VARIANTS["released"]),
              "symmetry": P.build_native(P.VARIANTS["symmetry"])}
    rows = []
    for family, n, seed in CASES:
        f = scale.FAMILIES[family](n, seed)
        f = f[1] if isinstance(f, tuple) else f
        got = {}
        for name, solve in builds.items():
            t = perf_counter()
            a = solve(n, f)
            w = a["work"]
            got[name] = a["status"]
            rows.append(dict(family=family, n=n, seed=seed, build=name, status=a["status"],
                             seconds=round(perf_counter() - t, 4), nodes=w["nodes"],
                             symmetries=w.get("symmetries", ""),
                             symmetry_repairs=w.get("symmetry_repairs", ""),
                             symmetry_seconds=w.get("symmetry_seconds", "")))
        assert got["released"] == got["symmetry"], (family, n, seed, got)
    with open(HERE / "results" / "symmetry-random.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print("| Family | Variables | Formulas | Symmetries found (max) | Symmetry repairs | "
          "Median nodes, released / symmetry | Median seconds, released / symmetry (finder) |")
    print("|---|---:|---:|---:|---:|---:|---:|")
    groups = {}
    for r in rows:
        groups.setdefault((r["family"], r["n"]), []).append(r)
    for (family, n), rs in groups.items():
        rel = [r for r in rs if r["build"] == "released"]
        sym = [r for r in rs if r["build"] == "symmetry"]
        med = lambda xs, k: statistics.median(float(x[k]) for x in xs)
        print(f"| {family} | {n} | {len(rel)} | {max(int(r['symmetries']) for r in sym)} | "
              f"{sum(int(r['symmetry_repairs']) for r in sym)} | {med(rel, 'nodes'):g} / {med(sym, 'nodes'):g} | "
              f"{med(rel, 'seconds'):.3f} / {med(sym, 'seconds'):.3f} ({med(sym, 'symmetry_seconds'):.3f}) |")
    print("All answers agreed.")


if __name__ == "__main__":
    main()
