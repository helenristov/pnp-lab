"""Scaling test: how running time and search effort grow with formula size.

    python3 solvers/frontier/scale.py [--quick] [--workers 6] [--timeout 30]

Linux or WSL with g++ (the flagship engines compile on first use).
For each family and size, runs Native-SCC, Unified-SCC (sizes up to its
128-variable limit) and the frontier pipeline on the same seeded formulas.
Every SAT key is checked against the formula; frontier UNSAT proofs are
checked with check.py. A call over the timeout counts as TIMEOUT and its
worker is replaced.

Writes results/scaling.csv (one row per call) and results/scaling-summary.md.
One run measures trends at these sizes. It cannot prove a polynomial or an
exponential bound.
"""
import argparse
import csv
import math
import queue
import statistics
import sys
import threading
from collections import defaultdict
from multiprocessing import Pipe, Process
from pathlib import Path
from time import perf_counter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))

import families as fam            # noqa: E402
from check import check           # noqa: E402

SOLVERS = ("Native-SCC", "Unified-SCC", "Frontier")
LIMIT = {"Native-SCC": 256, "Unified-SCC": 128, "Frontier": 10 ** 9}

FAMILIES = {
    "Random 3-SAT, ratio 4.26": lambda n, s: fam.random_3sat(n, 4.26, 7_000_000 + 1000 * n + s),
    "Hidden Horn, ratio 4": lambda n, s: fam.hidden_horn(n, 4.0, 7_100_000 + 1000 * n + s),
    "3-XOR, density 0.95": lambda n, s: fam.xor_3sat(n, 0.95, 7_200_000 + 1000 * n + s),
    "Banded, ratio 4.26, band 8": lambda n, s: fam.banded_3sat(n, 4.26, 8, 7_300_000 + 1000 * n + s),
}


def warm_up(solvers):
    """Force every engine build before timing. Certified inputs skip the search
    engines, so use random formulas that certification declines, at sizes
    below and above 64 variables (the engines build separate wide variants)."""
    for n in (40, 100, 200):
        nn, rows = fam.random_3sat(n, 4.26, 99_000 + n)
        for s in solvers.values():
            try:
                s.solve(nn, rows)
            except ValueError:
                pass


def worker(conn):
    sys.path.insert(0, str(ROOT / "solvers" / "scc"))
    from native_scc import NativeSCC
    from unified_scc import UnifiedSCC
    from pipeline import solve as frontier
    flag = {"Native-SCC": NativeSCC(), "Unified-SCC": UnifiedSCC()}
    warm_up(flag)
    conn.send("ready")
    while True:
        job = conn.recv()
        if job is None:
            return
        name, n, rows = job
        t = perf_counter()
        try:
            if name == "Frontier":
                a = frontier(n, rows)
                secs = perf_counter() - t
                if a["status"] != "UNKNOWN":
                    check(n, rows, a)
                conn.send(("ok", a["status"], a.get("key"), secs, None))
                continue
            a = flag[name].solve(n, [tuple(r) for r in rows])
            secs = perf_counter() - t
            nodes = a.get("nodes", a.get("work", {}).get("nodes"))
            conn.send(("ok", a["status"], a.get("key"), secs, nodes))
        except ValueError as exc:
            conn.send(("not applicable", str(exc), None, perf_counter() - t, None))
        except Exception as exc:
            conn.send(("error", f"{type(exc).__name__}: {exc}", None, perf_counter() - t, None))


class Slot:
    def __init__(self):
        self.start()

    def start(self):
        self.conn, child = Pipe()
        self.proc = Process(target=worker, args=(child,), daemon=True)
        self.proc.start()
        if not self.conn.poll(600) or self.conn.recv() != "ready":
            raise RuntimeError("worker failed to build the solvers")

    def run(self, job, timeout):
        self.conn.send(job)
        if self.conn.poll(timeout):
            return self.conn.recv()
        self.proc.kill()
        self.proc.join()
        self.start()
        return ("timeout", "", None, timeout, None)

    def stop(self):
        self.conn.send(None)
        self.proc.join(5)


def fit(points):
    """Least squares of log(y) on x and on log(x). Returns (doubling n, exponent, r2_exp, r2_poly)."""
    pts = [(x, y) for x, y in points if y and y > 0]
    if len(pts) < 3:
        return None

    def line(xs, ys):
        mx, my = statistics.fmean(xs), statistics.fmean(ys)
        sxx = sum((x - mx) ** 2 for x in xs)
        sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
        slope = sxy / sxx
        ss = sum((y - my) ** 2 for y in ys)
        res = sum((y - (my + slope * (x - mx))) ** 2 for x, y in zip(xs, ys))
        return slope, (1 - res / ss) if ss else 1.0

    ly = [math.log(y) for _, y in pts]
    se, r2e = line([x for x, _ in pts], ly)
    sp, r2p = line([math.log(x) for x, _ in pts], ly)
    doubling = math.log(2) / se if se > 0 else float("inf")
    return doubling, sp, r2e, r2p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--timeout", type=float, default=30.0)
    args = ap.parse_args()
    sizes = [50, 100, 150] if args.quick else [50, 75, 100, 125, 150, 175, 200, 225, 250]
    seeds = range(3 if args.quick else 20)

    work = []
    for family, make in FAMILIES.items():
        for n in sizes:
            for s in seeds:
                nn, rows = make(n, s)
                work.append((family, n, s, nn, rows))
    jobs = queue.Queue()
    for i, (_, n, *_rest) in enumerate(work):
        for name in SOLVERS:
            if n <= LIMIT[name]:
                jobs.put((i, name))
    total, done, lock = jobs.qsize(), [0], threading.Lock()
    results = {}

    def drive():
        slot = Slot()
        while True:
            try:
                i, name = jobs.get_nowait()
            except queue.Empty:
                break
            _, _, _, n, rows = work[i]
            results[(i, name)] = slot.run((name, n, rows), args.timeout)
            with lock:
                done[0] += 1
                if done[0] % 200 == 0:
                    print(f"{done[0]} / {total} calls", flush=True)
        slot.stop()

    threads = [threading.Thread(target=drive) for _ in range(args.workers)]
    for th in threads:
        th.start()
    for th in threads:
        th.join()

    out_rows = []
    for (i, name), (kind, status, key, secs, nodes) in sorted(results.items()):
        family, n, s, nn, rows = work[i]
        verdict = status if kind == "ok" else kind.upper()
        if kind == "ok" and status == "SAT" and name != "Frontier":
            try:
                check(nn, rows, dict(status="SAT", key=key))
            except AssertionError:
                verdict = "WRONG"
        out_rows.append(dict(family=family, n=n, seed=s, m=len(rows), solver=name,
                             status=verdict, ms=round(1000 * secs, 3),
                             nodes="" if nodes is None else nodes))

    # Flagship answers must agree with each other and with frontier verdicts.
    by_formula = defaultdict(dict)
    for r in out_rows:
        by_formula[(r["family"], r["n"], r["seed"])][r["solver"]] = r["status"]
    disagreements = sum(len({v for v in d.values() if v in ("SAT", "UNSAT")}) > 1
                        for d in by_formula.values())

    out = HERE / "results"
    out.mkdir(exist_ok=True)
    stem = "scaling-quick" if args.quick else "scaling"
    with open(out / f"{stem}.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out_rows[0]))
        w.writeheader()
        w.writerows(out_rows)
    text = summarize(out_rows, disagreements, args.timeout)
    (out / f"{stem}-summary.md").write_text(text + "\n", encoding="utf-8")
    print(text)


def summarize(rows, disagreements, timeout):
    cells = defaultdict(list)
    for r in rows:
        cells[(r["family"], r["solver"], r["n"])].append(r)
    lines = [f"Disagreements between solvers: {disagreements}. "
             f"Wrong keys: {sum(r['status'] == 'WRONG' for r in rows)}. "
             f"Errors: {sum(r['status'] == 'ERROR' for r in rows)}.", ""]
    for family in FAMILIES:
        lines += [f"### {family}", "",
                  "| Solver | n | SAT / UNSAT / other | Median ms | Max ms | Median nodes | Timeouts |",
                  "|---|---:|---:|---:|---:|---:|---:|"]
        series = defaultdict(list)
        for solver in SOLVERS:
            for n in sorted({k[2] for k in cells if k[0] == family and k[1] == solver}):
                rs = cells[(family, solver, n)]
                ms = [r["ms"] for r in rs]
                nodes = [r["nodes"] for r in rs if r["nodes"] != ""]
                timeouts = sum(r["status"] == "TIMEOUT" for r in rs)
                sat = sum(r["status"] == "SAT" for r in rs)
                uns = sum(r["status"] == "UNSAT" for r in rs)
                med_ms = statistics.median(ms)          # timeouts count at the limit
                med_nodes = statistics.median(nodes) if nodes and not timeouts else None
                series[(solver, "ms")].append((n, med_ms))
                if med_nodes is not None:
                    series[(solver, "nodes")].append((n, med_nodes))
                lines.append(f"| {solver} | {n} | {sat} / {uns} / {len(rs) - sat - uns} | "
                             f"{med_ms:.1f} | {max(ms):.1f} | "
                             f"{'' if med_nodes is None else f'{med_nodes:g}'} | {timeouts} |")
        lines += ["", "| Solver | Measure | Fit: n per doubling (exponential) | "
                      "Fit: exponent (polynomial) | R² exponential | R² polynomial |",
                  "|---|---|---:|---:|---:|---:|"]
        for (solver, measure), pts in series.items():
            f = fit(pts)
            if f:
                d, e, r2e, r2p = f
                lines.append(f"| {solver} | {measure} | {d:.1f} | {e:.2f} | {r2e:.3f} | {r2p:.3f} |")
        lines.append("")
    lines.append(f"Timeouts are counted at the {timeout:g} s limit in median times, "
                 "which then understate the true growth.")
    return "\n".join(lines)


if __name__ == "__main__":
    main()
