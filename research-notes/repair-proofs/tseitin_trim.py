"""Trim the Tseitin proofs to their core and measure what survives.

    python3 research-notes/repair-proofs/tseitin_trim.py [--vertices 8,10,...,24] [--count 6]

Linux or WSL with g++ and dpr-trim (see crosscheck.py). Regenerates the
Tseitin formulas of xor_scale.py (--family tseitin, same seeds), solves each
with both logging builds, and runs dpr-trim in backward mode with -l, which
writes only the lemmas the refutation uses ("core lemmas", possibly with
literals removed). The trimmed proof is checked again by check_dpr.py and by
dpr-trim in forward mode. Its PR lines are measured as in discrepancy.py,
and every line needing more than 3 extras is tested for an SPR witness (an
assignment to the clause's own variables), for clauses of up to 12 literals.
Writes tseitin-trim.csv and tseitin-trim-summary.md.
"""
import argparse
import collections
import csv
import itertools
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

BUILDS = {"default": dict(), "everywhere + deep": dict(everywhere=True, deep=True, fuel=1 << 30)}


def trim(n, rows, proof, timeout=1800):
    from crosscheck import DPR_TRIM, dimacs
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        (d / "f.cnf").write_text(dimacs(n, rows))
        (d / "f.dpr").write_text(proof)
        r = subprocess.run([DPR_TRIM, str(d / "f.cnf"), str(d / "f.dpr"), "-w", "-l", str(d / "core.dpr")],
                           capture_output=True, text=True, timeout=timeout)
        if "s VERIFIED" not in r.stdout:
            return None
        return (d / "core.dpr").read_text()


def spr_witness(F, clause, max_len=12):
    if len(clause) > max_len:
        return None
    vs = [abs(x) for x in clause]
    for signs in itertools.product((1, -1), repeat=len(vs)):
        w = [v * s for v, s in zip(vs, signs)]
        if any(x in clause for x in w) and F.pr(list(clause), w):
            return True
    return False


def measure(rows, proof):
    """Counts of PR lines by smallest witness, and SPR results for lines needing > 3 extras."""
    from check_dpr import Formula
    from discrepancy import minimal
    from discrepancy_exact import lines_of
    F = Formula()
    for r in rows:
        F.add(tuple(r))
    kinds = collections.Counter()
    spr = collections.Counter()
    adds = 0
    for kind, clause, witness in lines_of(proof):
        if kind == "d":
            F.delete(clause)
            continue
        adds += 1
        if witness is not None:
            mk, _, _ = minimal(F, list(clause), list(witness))
            kinds[mk] += 1
            if mk == ">3":
                s = spr_witness(F, clause)
                spr["skipped" if s is None else ("found" if s else "none")] += 1
        F.add(clause)
    return adds, kinds, spr


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--vertices", default="8,10,12,14,16,18,20,22,24")
    ap.add_argument("--count", type=int, default=6)
    ap.add_argument("--builds", default="default,everywhere + deep")
    args = ap.parse_args()
    from check_dpr import check
    from crosscheck import dpr_trim
    from logging_build import ProofSolver
    from xor_scale import tseitin
    solvers = {b: ProofSolver(**BUILDS[b]) for b in args.builds.split(",")}
    out = []
    for N in [int(x) for x in args.vertices.split(",")]:
        for i in range(args.count):
            n, rows = tseitin(N, 93000 + 100 * N + i)
            for b, solver in solvers.items():
                t = time.perf_counter()
                a = solver.solve(n, rows)
                if a["status"] != "UNSAT":
                    continue
                full_adds, full_kinds, full_spr = measure(rows, a["proof"])
                core = trim(n, rows, a["proof"])
                row = dict(vertices=N, n=n, graph=i, build=b, nodes=a["work"]["nodes"], full_lines=full_adds,
                           full_pr=sum(full_kinds.values()), full_big=full_kinds[">3"], full_big_nospr=full_spr["none"])
                if core is None:
                    row["core"] = "trim failed"
                else:
                    ok, msg, _ = check(rows, core)
                    core_adds, core_kinds, core_spr = measure(rows, core)
                    row.update(core="ok", core_lines=core_adds, core_pr=sum(core_kinds.values()),
                               core_pr_needed=sum(v for k, v in core_kinds.items() if k != "RUP"),
                               core_big=core_kinds[">3"], core_big_nospr=core_spr["none"],
                               core_big_spr=core_spr["found"], core_big_skipped=core_spr["skipped"],
                               core_check_dpr="VERIFIED" if ok else "REJECTED: " + msg,
                               core_dpr_trim=dpr_trim(n, rows, core))
                row["seconds"] = round(time.perf_counter() - t, 1)
                out.append(row)
                print(row, flush=True)
    keys = list(dict.fromkeys(k for r in out for k in r))
    with open(HERE / "tseitin-trim.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, keys)
        w.writeheader()
        w.writerows(out)
    text = ["# Tseitin proofs trimmed to their core", "",
            "dpr-trim backward mode with -l keeps only the lemmas the refutation uses. Lines count added",
            "lemmas; medians per size. 'PR still needed' counts core PR lines that are not RUP at their",
            "position. Generated by tseitin_trim.py.", ""]
    for b in solvers:
        text += [f"## {b}", "",
                 "| Variables | Proofs | Nodes | Full proof lines | Core lines | Core share | Core PR lines | PR still needed | Core lines needing > 3 extras | of which no SPR witness | Core verified (both checkers) |",
                 "|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for N in sorted({r["vertices"] for r in out}):
            rs = [r for r in out if r["build"] == b and r["vertices"] == N and r.get("core") == "ok"]
            if not rs:
                continue
            med = lambda k: statistics.median(r[k] for r in rs)
            ver = sum(r["core_check_dpr"] == "VERIFIED" and r["core_dpr_trim"] == "VERIFIED" for r in rs)
            text.append(f"| {rs[0]['n']} | {len(rs)} | {med('nodes'):.0f} | {med('full_lines'):.0f} | {med('core_lines'):.0f} | "
                        f"{100 * sum(r['core_lines'] for r in rs) / sum(r['full_lines'] for r in rs):.0f}% | "
                        f"{sum(r['core_pr'] for r in rs)} | {sum(r['core_pr_needed'] for r in rs)} | "
                        f"{sum(r['core_big'] for r in rs)} | {sum(r['core_big_nospr'] for r in rs)} | {ver} of {len(rs)} |")
        text.append("")
    (HERE / "tseitin-trim-summary.md").write_text("\n".join(text) + "\n", encoding="utf-8")
    print("\n".join(text))


if __name__ == "__main__":
    main()
