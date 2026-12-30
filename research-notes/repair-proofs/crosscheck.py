"""Cross-check the logging build's proofs with dpr-trim.

    python3 research-notes/repair-proofs/crosscheck.py [--dpr-trim PATH] [--workers 6]

Linux or WSL with g++ and a built dpr-trim (https://github.com/marijnheule/dpr-trim;
default path ~/tools/dpr-trim/dpr-trim). For every UNSAT case of
benchmarks/data that the logging build solves within the timeout, and for
the UNSAT formulas of the brute-force test, the proof is checked by both
check_dpr.py and dpr-trim in forward mode (-f, which checks every lemma, not
only those in the core). Writes crosscheck.csv and crosscheck-summary.md.
"""
import argparse
import collections
import csv
import gzip
import hashlib
import json
import multiprocessing as mp
import os
import random
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[1] / "benchmarks" / "data"
sys.path.insert(0, str(HERE))
DPR_TRIM = os.path.expanduser("~/tools/dpr-trim/dpr-trim")


def dimacs(n, rows):
    return f"p cnf {n} {len(rows)}\n" + "".join(" ".join(map(str, r)) + " 0\n" for r in rows)


def dpr_trim(n, rows, proof, path=None, timeout=600, forward=True):
    """Return 'VERIFIED', 'NOT VERIFIED', 'DERIVATION', or 'ERROR: ...'."""
    with tempfile.TemporaryDirectory() as d:
        cnf, prf = Path(d) / "f.cnf", Path(d) / "f.dpr"
        cnf.write_text(dimacs(n, rows))
        prf.write_text(proof)
        cmd = [path or DPR_TRIM, str(cnf), str(prf), "-w"] + (["-f"] if forward else [])
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            return "ERROR: timeout"
        out = r.stdout + r.stderr
        return external_status(out, r.returncode)


def external_status(out, code):
    """Preserve the checker's status, even when timing lines follow it."""
    statuses = [line[2:].strip() for line in out.splitlines() if line.startswith("s ")]
    if statuses and code in (0, 1):
        status = statuses[-1]
        if status in ("VERIFIED", "TRIVIAL UNSAT") and code == 0:
            return "VERIFIED"
        if status in ("NOT VERIFIED", "DERIVATION"):
            return status
    return f"ERROR: exit {code}, {statuses or 'no status'}"


_solver = None
DEPTH1 = False
VARIANT = False


def work(case):
    global _solver
    from check_dpr import check
    from logging_build import ProofSolver
    if _solver is None:
        _solver = ProofSolver(depth1=DEPTH1, everywhere=VARIANT, deep=VARIANT, fuel=32768 if VARIANT else 32)
    name, family, n, rows = case
    rows = [tuple(r) for r in rows]
    a = _solver.solve(n, rows)
    if a["status"] != "UNSAT":
        return dict(case=name, family=family, n=n, ours="engine did not answer UNSAT", dpr_trim="")
    ok, msg, _ = check(rows, a["proof"])
    t = time.perf_counter()
    v = dpr_trim(n, rows, a["proof"])
    return dict(case=name, family=family, n=n, ours="VERIFIED" if ok else "REJECTED: " + msg,
                dpr_trim=v, lines=len(a["proof"].splitlines()), dpr_trim_s=round(time.perf_counter() - t, 3),
                nodes=a["work"]["nodes"], depth1_ok=a["depth1_ok"], depth1_lemmas=a["depth1_lemmas"])


def cases(skip_parity_over=36, random_count=5000):
    labels = {r["case"]: r for r in csv.DictReader(open(DATA / "labels.csv"))}
    out = []
    with gzip.open(DATA / "inputs.jsonl.gz", "rt") as fh:
        for line in fh:
            name, family, n, rows = json.loads(line)
            if labels[name]["expected"] != "UNSAT":
                continue
            if family == "Parity" and n > skip_parity_over:
                continue                      # these time out with algebra off (proofs-summary.md)
            out.append((name, family, n, rows))
    from test_proofs import brute, formula, pigeonhole
    rng = random.Random(20261228)             # the same formulas as test_proofs.py
    for i in range(random_count):
        n, rows = formula(rng)
        if brute(n, rows) == "UNSAT":
            out.append((f"random-{i}", "random (test_proofs)", n, rows))
    for h in range(2, 8):
        n, rows = pigeonhole(h)
        out.append((f"php-{h}", "pigeonhole", n, rows))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dpr-trim", default=DPR_TRIM)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--depth1", action="store_true", help="use the build that logs depth-1 checks")
    ap.add_argument("--variant", action="store_true", help="use the everywhere + deep build (budget 32768)")
    args = ap.parse_args()
    globals()["DPR_TRIM"] = args.dpr_trim
    globals()["DEPTH1"] = args.depth1
    globals()["VARIANT"] = args.variant
    tag = "-variant" if args.variant else "-depth1" if args.depth1 else ""
    todo = cases()
    from logging_build import ProofSolver
    from logging_build import patched_source
    writer = patched_source(depth1=args.depth1, everywhere=args.variant, deep=args.variant,
                            fuel=32768 if args.variant else 32)
    writer_sha = hashlib.sha256(writer.encode()).hexdigest()
    ProofSolver(depth1=args.depth1, everywhere=args.variant, deep=args.variant)
    with mp.get_context("fork").Pool(args.workers) as pool:
        rows = pool.map(work, todo, chunksize=8)
    with open(HERE / f"crosscheck{tag}.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, ["case", "family", "n", "nodes", "lines", "depth1_ok", "depth1_lemmas",
                                "ours", "dpr_trim", "dpr_trim_s"], extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    by = collections.defaultdict(collections.Counter)
    for r in rows:
        by[r["family"]][(r["ours"] == "VERIFIED", r["dpr_trim"] == "VERIFIED")] += 1
    d1 = collections.defaultdict(lambda: [0, 0, 0])
    for r in rows:
        if "depth1_ok" in r:
            d1[r["family"]][0] += r["depth1_ok"] > 0
            d1[r["family"]][1] += r["depth1_ok"]
            d1[r["family"]][2] += r["depth1_lemmas"]
    text = ["# Cross-check with dpr-trim" + (" (everywhere + deep build, budget 32768)" if args.variant else
                                             " (build with depth-1 checks logged)" if args.depth1 else ""), "",
            "Each proof from the logging build checked by check_dpr.py and by dpr-trim",
            f"in forward mode (`-f -w`). Generated by `crosscheck.py{' --variant' if args.variant else ' --depth1' if args.depth1 else ''}`.", "",
            f"Generated C++ source SHA-256: `{writer_sha}`. Lines include deletions.", "",
            "| Family | Proofs | Both verified | Only ours | Only dpr-trim | Neither "
            "| Proofs using depth-1 checks | Depth-1 checks | Their RUP lemmas |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for fam, c in sorted(by.items()):
        text.append(f"| {fam} | {sum(c.values())} | {c[(True, True)]} | {c[(True, False)]} "
                    f"| {c[(False, True)]} | {c[(False, False)]} | {d1[fam][0]} | {d1[fam][1]} | {d1[fam][2]} |")
    odd = [r for r in rows if (r["ours"] == "VERIFIED") != (r["dpr_trim"] == "VERIFIED") or r["ours"] != "VERIFIED"]
    text += ["", f"Disagreements or failures: {len(odd)}."]
    text += [f"* {r['case']}: ours {r['ours']}; dpr-trim {r['dpr_trim']}" for r in odd[:20]]
    (HERE / f"crosscheck{tag}-summary.md").write_text("\n".join(text) + "\n")
    print("\n".join(text))


if __name__ == "__main__":
    main()
