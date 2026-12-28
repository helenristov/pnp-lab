"""How does Native-SCC's search grow as a parity formula is perturbed?

    python3 research-notes/xor-zero-nodes/robustness.py [--quick] [--seeds 10]

Linux or WSL with g++ and kissat. Starts from random parity formulas (3-variable
equations only, see README.md) and perturbs them by k clauses, k = 0..10, 15, 20, 25 and 30:

  extra    add k random 3-clauses on the same variables;
  missing  remove one clause from each of k different equations;
  mixed    both, k of each.

For each run it records Native-SCC's search nodes and checks the answer: SAT
keys against every clause, UNSAT answers against Kissat. The question is
whether nodes stay below 2^k, which would be the bound if each perturbation
cost at most one extra split.

Writes robustness.csv and robustness-summary.md next to this script.
"""
import argparse
import csv
import random
import statistics
import subprocess
import sys
import tempfile
from pathlib import Path
from time import perf_counter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "solvers" / "scc"))
from verify import clauses_of, satisfies  # noqa: E402
from native_scc import NativeSCC  # noqa: E402

KINDS = ("extra", "missing", "mixed")


def parity_equations(rng, n, m):
    return [(tuple(sorted(rng.sample(range(1, n + 1), 3))), rng.randint(0, 1)) for _ in range(m)]


def perturb(rng, n, eqs, kind, k):
    groups = [clauses_of(s, b) for s, b in eqs]
    if kind in ("missing", "mixed"):
        for i in rng.sample(range(len(groups)), min(k, len(groups))):
            groups[i] = list(groups[i])
            del groups[i][rng.randrange(len(groups[i]))]
    rows = [c for g in groups for c in g]
    if kind in ("extra", "mixed"):
        for _ in range(k):
            rows.append(tuple(v * rng.choice((1, -1)) for v in rng.sample(range(1, n + 1), 3)))
    rng.shuffle(rows)
    return rows


def kissat(n, rows):
    with tempfile.NamedTemporaryFile("w", suffix=".cnf", delete=False) as fh:
        fh.write(f"p cnf {n} {len(rows)}\n")
        fh.writelines(" ".join(map(str, r)) + " 0\n" for r in rows)
    try:
        code = subprocess.run(["kissat", "-q", fh.name], capture_output=True).returncode
    finally:
        Path(fh.name).unlink()
    return {10: "SAT", 20: "UNSAT"}.get(code, "?")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--seeds", type=int, default=10)
    args = ap.parse_args()
    sizes = (50, 100) if args.quick else (50, 100, 200, 256)
    densities = (0.8, 1.0) if args.quick else (0.6, 0.8, 0.95, 1.05)
    ks = list(range(0, 6)) if args.quick else list(range(0, 11)) + [15, 20, 25, 30]
    seeds = 3 if args.quick else args.seeds
    solver = NativeSCC()
    out, bad = [], 0
    for n in sizes:
        t_size = perf_counter()
        for density in densities:
            for seed in range(seeds):
                base = random.Random(f"{n}-{density}-{seed}")
                eqs = parity_equations(base, n, int(density * n))
                for kind in KINDS:
                    for k in ks:
                        rng = random.Random(f"{n}-{density}-{seed}-{kind}-{k}")
                        rows = perturb(rng, n, eqs, kind, k)
                        t = perf_counter()
                        a = solver.solve(n, rows)
                        secs = perf_counter() - t
                        if a["status"] == "SAT":
                            ok = satisfies(rows, a["key"])
                        else:
                            ok = kissat(n, rows) == "UNSAT"
                        bad += not ok
                        out.append(dict(n=n, density=density, seed=seed, kind=kind, k=k,
                                        status=a["status"], nodes=a["nodes"], ok=ok,
                                        certified=int("two_sat" in a or "coverage" in a),
                                        seconds=round(secs, 5)))
        print(f"n={n}: {sum(1 for r in out if r['n'] == n)} runs in {perf_counter() - t_size:.0f} s", flush=True)
    stem = "robustness-quick" if args.quick else "robustness"
    with open(HERE / f"{stem}.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    lines = [f"Runs: {len(out)}. Wrong answers: {bad}.", "",
             "| Perturbation | k | Runs | SAT / UNSAT | Median nodes | Max nodes | 2^k | Runs over 2^k |",
             "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for kind in KINDS:
        for k in ks:
            rs = [r for r in out if r["kind"] == kind and r["k"] == k]
            nodes = [r["nodes"] for r in rs]
            sat = sum(r["status"] == "SAT" for r in rs)
            over = sum(x > 2 ** k for x in nodes)
            lines.append(f"| {kind} | {k} | {len(rs)} | {sat} / {len(rs) - sat} | "
                         f"{statistics.median(nodes):g} | {max(nodes):,} | {2 ** k:,} | {over} |")
    lines += ["", "Largest node counts by size (all perturbations, k = max):", "",
              "| Variables | " + " | ".join(KINDS) + " |", "|---:|" + "---:|" * len(KINDS)]
    for n in sizes:
        cells = [max(r["nodes"] for r in out if r["n"] == n and r["kind"] == kd and r["k"] == max(ks))
                 for kd in KINDS]
        lines.append(f"| {n} | " + " | ".join(f"{c:,}" for c in cells) + " |")
    text = "\n".join(lines)
    (HERE / f"{stem}-summary.md").write_text(text + "\n", encoding="utf-8")
    print(text)
    assert bad == 0


if __name__ == "__main__":
    main()
