"""Do definitions change how the tree grows? Random UNSAT 3-SAT at ratio 4.26.

    python solvers/frontier/extension_measure.py [--workers 6]

For each size, the first 12 seeds whose formula the plain tree refutes are
kept. For each formula, search_definitions runs twice from the same seed:
"flat" definitions (conjunctions of two input literals, which k-DNF resolution
lower bounds limit) and "nested" ones (which may use earlier definitions and
so build arbitrary circuits). The tree uses unit propagation only at each
node. Every final answer passes check_extended.
Writes results/extension-search.csv and results/extension-search-summary.md.
"""
import argparse
import csv
import statistics
import sys
from collections import defaultdict
from pathlib import Path
from time import perf_counter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import families as fam                                   # noqa: E402
from backdoor_measure import schedule                    # noqa: E402
from backdoor_scaling import fit                         # noqa: E402
from extension import check_extended, extended_tree, search_definitions  # noqa: E402

SIZES = (40, 60, 80, 100, 120, 140)
PER_SIZE = 12
MODES = ("flat", "nested")
STEPS, PROPOSALS = 20, 64
HARD_SECONDS = 900
FIELDS = ("n", "seed", "mode", "status", "base_leaves", "best_leaves", "definitions",
          "defined_branches", "evaluations", "seconds", "trace", "defs")


def formula(n, s):
    return fam.random_3sat(n, 4.26, 7_100_000 + 1000 * n + s)


def unsat_seeds(n):
    seeds, s = [], 0
    while len(seeds) < PER_SIZE:
        _, rows = formula(n, s)
        if extended_tree(n, rows)["status"] == "UNSAT":
            seeds.append(s)
        s += 1
    return seeds


def run(task):
    n, s, mode = task
    _, rows = formula(n, s)
    t = perf_counter()
    found = search_definitions(n, rows, mode, seed=s, steps=STEPS, proposals=PROPOSALS)
    final = extended_tree(n, rows, found["defs"])
    check_extended(n, rows, found["defs"], final)
    assert final["status"] == "UNSAT" and final["stats"]["leaves"] == found["best"]
    return dict(n=n, seed=s, mode=mode, status="UNSAT", base_leaves=found["base"],
                best_leaves=found["best"], definitions=len(found["defs"]),
                defined_branches=final["stats"]["defined_branches"],
                evaluations=found["evaluations"], seconds=round(perf_counter() - t, 3),
                trace=" ".join(map(str, found["trace"])),
                defs=" ".join(f"{u}&{v}" for u, v in found["defs"]))


def limit(task):
    n, s, mode = task
    return dict(n=n, seed=s, mode=mode, status="LIMIT", seconds=HARD_SECONDS)


def summarize(rows, seconds):
    by = defaultdict(list)
    for r in rows:
        if r["status"] == "UNSAT":
            by[r["n"], r["mode"]].append(r)
    out = ["# Definitions and tree growth, random UNSAT 3-SAT at ratio 4.26", "",
           f"{len(rows)} searches in {seconds:.0f} s. Unit propagation at each node; "
           f"greedy search with up to {STEPS} definitions and {PROPOSALS} proposals per step.", "",
           "| Variables | Formulas | Median leaves, no definitions | Median leaves, flat | Median leaves, nested "
           "| Median ratio, flat ÷ none | Median ratio, nested ÷ none | Nested fewer / equal / more than flat "
           "| Median definitions used, flat / nested |",
           "|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    medians = defaultdict(list)
    for n in SIZES:
        flat = {r["seed"]: r for r in by[n, "flat"]}
        nested = {r["seed"]: r for r in by[n, "nested"]}
        seeds = sorted(set(flat) & set(nested))
        if not seeds:
            continue
        base = statistics.median(flat[s]["base_leaves"] for s in seeds)
        mf = statistics.median(flat[s]["best_leaves"] for s in seeds)
        mn = statistics.median(nested[s]["best_leaves"] for s in seeds)
        rf = statistics.median(flat[s]["best_leaves"] / flat[s]["base_leaves"] for s in seeds)
        rn = statistics.median(nested[s]["best_leaves"] / nested[s]["base_leaves"] for s in seeds)
        cmp = [nested[s]["best_leaves"] - flat[s]["best_leaves"] for s in seeds]
        df = statistics.median(flat[s]["definitions"] for s in seeds)
        dn = statistics.median(nested[s]["definitions"] for s in seeds)
        out.append(f"| {n} | {len(seeds)} | {base:g} | {mf:g} | {mn:g} | {rf:.2f} | {rn:.2f} | "
                   f"{sum(c < 0 for c in cmp)} / {sum(c == 0 for c in cmp)} / {sum(c > 0 for c in cmp)} "
                   f"| {df:g} / {dn:g} |")
        for name, value in (("no definitions", base), ("flat definitions", mf), ("nested definitions", mn)):
            medians[name].append((n, value))
    out += ["", "| Median leaves | Doubles every | R² exponential |", "|---|---:|---:|"]
    for name, points in medians.items():
        if len(points) >= 3:
            d, r2, _, _ = fit(points)
            out.append(f"| {name} ({points[0][0]}-{points[-1][0]} variables) | {d:.1f} variables | {r2:.3f} |")
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=6)
    args = ap.parse_args()
    start = perf_counter()
    work = [(n, s, mode) for n in SIZES for s in unsat_seeds(n) for mode in MODES]
    print(f"{len(work)} searches", flush=True)
    rows = schedule(work, args.workers, target=run, hard=HARD_SECONDS, on_limit=limit)
    results = HERE / "results"
    with open(results / "extension-search.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in FIELDS})
    text = summarize(rows, perf_counter() - start)
    (results / "extension-search-summary.md").write_text(text, encoding="utf-8")
    sys.stdout.buffer.write(text.encode("utf-8"))


if __name__ == "__main__":
    main()
