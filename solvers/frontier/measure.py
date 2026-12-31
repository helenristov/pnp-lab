"""Measure how much of each formula family the frontier pipeline decides.

    python solvers/frontier/measure.py [--quick] [--workers 6] [--legacy | --nine | --one]

Writes results/runs-multi.csv and results/runs-multi-summary.md. --legacy,
--nine and --one select the historical seven-, nine- and ten-method ledgers. Every
SAT and UNSAT answer is passed through check.py before it is counted.
Baseline: the flagship certification step alone (solve_certified, Paper 06).
"""
import argparse
import csv
import gzip
import hashlib
import json
import statistics
import sys
from collections import defaultdict
from functools import partial
from multiprocessing import Pool
from pathlib import Path
from time import perf_counter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "solvers" / "scc"))

from pipeline import solve, DEFAULT_ORDER, LEGACY_ORDER, NINE_ORDER, ONE_CLAUSE_ORDER          # noqa: E402
from check import check                             # noqa: E402
import families as fam                              # noqa: E402
from _binary_coverage import solve_certified       # noqa: E402

NO_ELIM = tuple(m for m in DEFAULT_ORDER if m != "bounded elimination")


def read_dimacs(path):
    n, rows, row = None, [], []
    for line in path.read_text(encoding="ascii", errors="replace").splitlines():
        f = line.split()
        if not f or f[0] in ("c", "%"):
            continue
        if f[0] == "p":
            n = int(f[2])
            continue
        for t in f:
            x = int(t)
            if x:
                row.append(x)
            else:
                rows.append(tuple(row))
                row = []
    if row:
        rows.append(tuple(row))
    return n, rows


def tasks(quick):
    seeds = range(10 if quick else 40)
    out = []
    data = ROOT / "benchmarks" / "data" / "inputs.jsonl.gz"
    rows = [json.loads(l) for l in gzip.open(data, "rt")]
    if quick:
        rows = rows[::20]
    for name, family, n, clauses in rows:
        out.append(("LockLab benchmark", family, name, n, [tuple(c) for c in clauses]))
    for path in sorted(ROOT.glob("**/*.cnf")):
        if "archive" in path.parts:
            continue
        try:
            n, clauses = read_dimacs(path)
        except (ValueError, IndexError):
            continue
        if n and n <= 2000:
            out.append(("Repository CNF files", "all", path.relative_to(ROOT).as_posix(), n, clauses))
    for ratio in (0.5, 1.0, 2.0, 3.0, 3.5, 4.26, 5.0):
        for s in seeds:
            n, c = fam.random_3sat(100, ratio, 1000 * s + int(ratio * 100))
            out.append(("Random 3-SAT, n=100", f"ratio {ratio}", f"r{ratio}-{s}", n, c))
    for s in seeds:
        n, c = fam.hidden_horn(200, 4.0, s)
        out.append(("Generated families", "hidden Horn, n=200, ratio 4", f"horn-{s}", n, c))
        for d in (0.6, 0.95):
            n, c = fam.xor_3sat(150, d, s)
            out.append(("Generated families", f"3-XOR, n=150, density {d}", f"xor{d}-{s}", n, c))
        for ratio, band in ((3.0, 8), (4.26, 8), (4.26, 14)):
            n, c = fam.banded_3sat(200, ratio, band, s)
            out.append(("Generated families", f"banded, n=200, ratio {ratio}, band {band}",
                        f"band{ratio}-{band}-{s}", n, c))
        n, c = fam.mixed(60, s)
        out.append(("Generated families", "mixture Horn + XOR + banded, n=180", f"mix-{s}", n, c))
    for h in range(4, 9):
        n, c = fam.pigeonhole(h)
        out.append(("Known hard", f"pigeonhole {h + 1}->{h}", f"php{h}", n, c))
    return out


def input_digest(n, clauses):
    """Hash the variable count and ordered clauses, including literal order."""
    return hashlib.sha256(json.dumps([n, clauses], separators=(",", ":")).encode()).hexdigest()


def run(task, *, order=DEFAULT_ORDER):
    group, family, name, n, clauses = task
    t = perf_counter()
    try:
        base = solve_certified(n, clauses)
        baseline = "declined" if base is None else base["status"]
    except ValueError:
        baseline = "not applicable"
    base_s = perf_counter() - t
    row = dict(group=group, family=family, name=name, n=n, m=len(clauses),
               input_sha256=input_digest(n, clauses), baseline=baseline, baseline_ms=round(1000 * base_s, 3))
    reduced = tuple(m for m in order if m != "bounded elimination")
    for label, kwargs in (("frontier", dict(order=order)), ("no_elim", dict(order=reduced))):
        answer = solve(n, clauses, **kwargs)
        if answer["status"] != "UNKNOWN":
            check(n, clauses, answer)
        row[label] = answer["status"]
        row[label + "_ms"] = round(1000 * answer["seconds"], 3)
        if label == "frontier":
            methods = answer.get("methods") or []
            row["method"] = answer.get("method") or "+".join(sorted(set(methods))) or ""
            row["proof_lemmas"] = len(answer.get("proof", []))
            row["residual_vars"] = answer.get("residual_variables", 0)
            row.update({k: v for k, v in answer["stats"].items()})
    return row


def summarize(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[(r["group"], r["family"])].append(r)
    lines = ["| Group | Family | Formulas | Baseline decided | Frontier decided "
             "| Frontier SAT / UNSAT | Without elimination | Main methods | Median frontier ms |",
             "|---|---|---:|---:|---:|---:|---:|---|---:|"]
    for (g, f), rs in groups.items():
        decided = lambda key: sum(r[key] in ("SAT", "UNSAT") for r in rs)
        methods = defaultdict(int)
        for r in rs:
            if r["frontier"] != "UNKNOWN":
                methods[r["method"] or "simplification"] += 1
        top = ", ".join(f"{k} {v}" for k, v in sorted(methods.items(), key=lambda kv: -kv[1])[:3])
        med = statistics.median(r["frontier_ms"] for r in rs)
        sat = sum(r["frontier"] == "SAT" for r in rs)
        unsat = sum(r["frontier"] == "UNSAT" for r in rs)
        lines.append(f"| {g} | {f} | {len(rs)} | {decided('baseline')} | {decided('frontier')} "
                     f"| {sat} / {unsat} | {decided('no_elim')} | {top or '-'} | {med:.1f} |")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--workers", type=int, default=6)
    version = ap.add_mutually_exclusive_group()
    version.add_argument("--legacy", action="store_true", help="regenerate the seven-method ledger")
    version.add_argument("--nine", action="store_true", help="regenerate the nine-method ledger")
    version.add_argument("--one", action="store_true", help="use the historical one-clause rule")
    args = ap.parse_args()
    if args.legacy:
        order, suffix = LEGACY_ORDER, ""
    elif args.nine:
        order, suffix = NINE_ORDER, "-nine"
    elif args.one:
        order, suffix = ONE_CLAUSE_ORDER, "-ten"
    else:
        order, suffix = DEFAULT_ORDER, "-multi"
    work = tasks(args.quick)
    with Pool(args.workers) as pool:
        run_one = partial(run, order=order)
        rows = pool.map(run_one, work, chunksize=4)
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    name = ("quick" if args.quick else "runs") + suffix
    fields = sorted({k for r in rows for k in r}, key=lambda k: list(rows[0]).index(k) if k in rows[0] else 99)
    with open(out / f"{name}.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    table = summarize(rows)
    (out / f"{name}-summary.md").write_text(table + "\n", encoding="utf-8")
    print(table)


if __name__ == "__main__":
    main()
