"""Random 3-SAT at ratio 4.26 with Kissat, from 50 to 350 variables.

    python3 solvers/frontier/kissat_scale.py [--quick] [--workers 6] [--timeout 600]

Requires the `kissat` binary on PATH (Ubuntu: apt install kissat). For
n <= 250 the formulas are exactly those of scale.py, so Kissat can be
compared with the flagships on the same inputs. Every SAT model is checked
against the formula with check.py. Kissat's UNSAT answers are not checked
here; Kissat can write DRAT proofs for an independent checker.

Measures Kissat's conflicts (its main unit of search work) and wall time.
A run over the time limit is recorded as a timeout, and medians treat it as
larger than any finished run.

Writes results/kissat-scaling.csv and results/kissat-scaling-summary.md,
rewriting both after each size so a long run leaves usable partial results.
"""
import argparse
import csv
import math
import re
import statistics
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from time import perf_counter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import families as fam            # noqa: E402
from check import check           # noqa: E402
from scale import fit             # noqa: E402

RATIO = 4.26


def formula(n, s):
    # Same seeds as scale.py's "Random 3-SAT, ratio 4.26" family.
    return fam.random_3sat(n, RATIO, 7_000_000 + 1000 * n + s)


def run_kissat(n, s, timeout, tmp):
    nn, rows = formula(n, s)
    path = Path(tmp) / f"r{n}-{s}.cnf"
    with open(path, "w") as fh:
        fh.write(f"p cnf {nn} {len(rows)}\n")
        fh.writelines(" ".join(map(str, r)) + " 0\n" for r in rows)
    t = perf_counter()
    try:
        p = subprocess.run(["kissat", str(path)], capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return dict(n=n, seed=s, status="TIMEOUT", seconds=timeout, conflicts="", decisions="")
    secs = perf_counter() - t
    out = p.stdout
    status = {10: "SAT", 20: "UNSAT"}.get(p.returncode, f"exit {p.returncode}")

    def stat(name):
        m = re.search(rf"^c {name}:\s+(\d+)", out, re.M)
        return int(m.group(1)) if m else ""

    if status == "SAT":
        lits = [int(x) for line in out.splitlines() if line.startswith("v ")
                for x in line[2:].split()]
        true = {x for x in lits if x > 0}
        key = "".join("1" if v in true else "0" for v in range(1, nn + 1))
        try:
            check(nn, rows, dict(status="SAT", key=key))
        except AssertionError:
            status = "WRONG"
    path.unlink()
    return dict(n=n, seed=s, status=status, seconds=round(secs, 4),
                conflicts=stat("conflicts"), decisions=stat("decisions"))


def median_with_timeouts(values, timeouts):
    """Median when timeouts count as larger than every finished value."""
    k = len(values) + timeouts
    if timeouts * 2 >= k:
        return None
    vals = sorted(values) + [math.inf] * timeouts
    return statistics.median(vals)


def summarize(rows, timeout):
    by_n = {}
    for r in rows:
        by_n.setdefault(r["n"], []).append(r)
    lines = ["| Variables | Formulas | SAT / UNSAT | Timeouts | Median conflicts | "
             "Median seconds | Max seconds |", "|---:|---:|---:|---:|---:|---:|---:|"]
    pts_c, pts_s = [], []
    for n in sorted(by_n):
        rs = by_n[n]
        done = [r for r in rs if r["status"] in ("SAT", "UNSAT")]
        t = sum(r["status"] == "TIMEOUT" for r in rs)
        mc = median_with_timeouts([r["conflicts"] for r in done if r["conflicts"] != ""], t)
        ms = median_with_timeouts([r["seconds"] for r in done], t)
        if mc is not None:
            pts_c.append((n, max(mc, 1)))
        if ms is not None:
            pts_s.append((n, ms))
        sat = sum(r["status"] == "SAT" for r in rs)
        uns = sum(r["status"] == "UNSAT" for r in rs)
        lines.append(f"| {n} | {len(rs)} | {sat} / {uns} | {t} | "
                     f"{'over half timed out' if mc is None else f'{mc:,.0f}'} | "
                     f"{'-' if ms is None else f'{ms:.3f}'} | "
                     f"{max(r['seconds'] for r in rs):.3f} |")
    other = [r for r in rows if r["status"] not in ("SAT", "UNSAT", "TIMEOUT")]
    lines += ["", f"Wrong models or other exits: {len(other)}. Time limit {timeout:g} s per run.", "",
              "| Series | Doubles every | Polynomial exponent | R² exponential | R² polynomial |",
              "|---|---:|---:|---:|---:|"]
    for label, pts in (("conflicts", pts_c), ("seconds", pts_s)):
        f = fit(pts)
        if f:
            d, e, r2e, r2p = f
            lines.append(f"| {label} | {d:.1f} variables | {e:.2f} | {r2e:.3f} | {r2p:.3f} |")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--timeout", type=float, default=600.0)
    args = ap.parse_args()
    if args.quick:
        plan = [(n, 4) for n in (50, 100, 200, 300)]
    else:
        # A trial run took a median of 34 s at n = 300 with conflicts growing
        # about 50-fold per 100 variables, so n = 500 would need over a day
        # per formula. Stop where a 10-minute limit still finishes most runs.
        plan = [(n, 20) for n in (50, 100, 150, 200, 250, 275, 300, 325, 350)]
    stem = "kissat-scaling-quick" if args.quick else "kissat-scaling"
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    rows = []
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(args.workers) as pool:
        for n, count in plan:
            start = perf_counter()
            rows += list(pool.map(lambda s: run_kissat(n, s, args.timeout, tmp), range(count)))
            with open(out / f"{stem}.csv", "w", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=list(rows[0]))
                w.writeheader()
                w.writerows(rows)
            (out / f"{stem}-summary.md").write_text(summarize(rows, args.timeout) + "\n", encoding="utf-8")
            print(f"n={n}: {count} runs in {perf_counter() - start:.0f} s", flush=True)
    print(summarize(rows, args.timeout))


if __name__ == "__main__":
    main()
