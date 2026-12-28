"""Measure the discrepancy of the repair witnesses in the logging build's proofs.



    python3 research-notes/repair-proofs/discrepancy.py [--workers 6] [--timeout 120]



Linux or WSL with g++ and git. For a PR line that adds clause C with witness

w, alpha = not C and the discrepancy is |dom(w) \\ dom(alpha)|, the number of

variables w sets beyond those of C (Buss & Thapen 2021, Sec. 3.2). For a

block overwrite the engine writes w = "l plus what the repaired state newly

forces", so the written discrepancy is the number of forced extras. A

smaller witness may also work, so for every repair line this script also

finds a small valid one:



  * RUP        C follows by unit propagation: no redundancy needed;

  * 0          w without the extras works (SPR; RAT when only l is flipped);

  * 1, 2, 3    the smallest subset of the extras of that size that works,

               found by trying every subset (exact);

  * >3         no subset of size <= 3 works; the size left by greedily

               removing extras one at a time is an upper bound.



Lines are measured in place: the formula is replayed to that line,

deletions included. Repairs in SAT runs count too: they are proof lines

written before the key was found.



Families: the SATLIB and mixed UNSAT benchmark cases, the brute-force test

formulas (1-, 2- and 3-clauses), pigeonhole, and the frontier generators of

solvers/frontier/families.py, read from the frontier/tractable-families

branch with git. Both builds: default, and with depth-1 checks

(ProofSolver(depth1=True)). Writes discrepancy.csv (one row per repair

line) and discrepancy-summary.md.

"""

import argparse

import collections

import csv

import gzip

import itertools

import json

import multiprocessing as mp

import random

import subprocess

import sys

import time

import types

from pathlib import Path



HERE = Path(__file__).resolve().parent

TAG = ""

ROOT = HERE.parents[1]

DATA = ROOT / "benchmarks" / "data"

sys.path.insert(0, str(HERE))





def frontier_families():

    src = subprocess.run(["git", "-C", str(ROOT), "show",

                          "frontier/tractable-families:solvers/frontier/families.py"],

                         capture_output=True, text=True, check=True).stdout

    mod = types.ModuleType("frontier_families")

    exec(compile(src, "families.py (frontier/tractable-families)", "exec"), mod.__dict__)

    return mod





def all_cases():

    out = []

    labels = {r["case"]: r for r in csv.DictReader(open(DATA / "labels.csv"))}

    with gzip.open(DATA / "inputs.jsonl.gz", "rt") as fh:

        for line in fh:

            name, family, n, rows = json.loads(line)

            if labels[name]["expected"] == "UNSAT" and family in ("SATLIB", "Mixed"):

                out.append((f"benchmark {family} UNSAT", name, n, rows))

    from test_proofs import formula, pigeonhole

    rng = random.Random(20261228)

    for i in range(5000):

        n, rows = formula(rng)

        out.append(("brute-force test formulas (n <= 12)", f"random-{i}", n, rows))

    for h in range(2, 8):

        out.append(("pigeonhole (3-CNF split)", f"php-{h}", *pigeonhole(h)))

    fam = frontier_families()

    for s in range(20):

        for ratio in (3.0, 3.8, 4.26, 5.0):

            n, c = fam.random_3sat(100, ratio, 1000 * s + int(ratio * 100))

            out.append((f"random 3-SAT n=100, ratio {ratio}", f"r{ratio}-{s}", n, c))

        out.append(("hidden Horn n=200", f"horn-{s}", *fam.hidden_horn(200, 4.0, s)))

        out.append(("banded n=200, ratio 4.2, band 8", f"band-{s}", *fam.banded_3sat(200, 4.2, 8, s)))

        out.append(("sparse 3-SAT n=200, ratio 0.8", f"sparse-{s}", *fam.sparse_3sat(200, 0.8, s)))

        out.append(("mixture Horn + XOR + banded, n=180", f"mix-{s}", *fam.mixed(60, s)))

    return out





def minimal(F, clause, witness):

    """Return (kind, size, exact) for the smallest valid witness found."""

    if F.rup(clause):

        return "RUP", 0, True

    cv = {abs(x) for x in clause}

    core = [w for w in witness if abs(w) in cv]

    extras = [w for w in witness if abs(w) not in cv]

    if F.pr(clause, core):

        return "0", 0, True

    for k in (1, 2, 3):

        if k > len(extras):

            break

        combos = itertools.combinations(extras, k)

        for sub in itertools.islice(combos, 3000):

            if F.pr(clause, core + list(sub)):

                return str(k), k, True

        if len(extras) > 12 and k >= 2:

            break                      # too many subsets to try them all

    keep = list(extras)

    for w in list(extras):

        trial = [x for x in keep if x != w]

        if F.pr(clause, core + trial):

            keep = trial

    return ">3" if len(keep) > 3 else str(len(keep)), len(keep), False





def analyse(rows, proof):

    from check_dpr import Formula

    F = Formula()

    for r in rows:

        F.add(tuple(r))

    out = []

    for line in proof.splitlines():

        t = line.split()

        if not t:

            continue

        if t[0] == "d":

            F.delete(tuple(int(x) for x in t[1:-1]))

            continue

        lits = [int(x) for x in t[:-1]]

        clause, witness = lits, None

        if lits and lits[0] in lits[1:]:

            k = lits.index(lits[0], 1)

            clause, witness = lits[:k], lits[k:]

        if witness is not None:

            cv = {abs(x) for x in clause}

            written = sum(abs(w) not in cv for w in witness)

            valid = F.rup(clause) or F.pr(clause, witness)

            kind, size, exact = minimal(F, clause, witness)

            out.append(dict(clause_len=len(clause), written=written, valid=valid,

                            min_kind=kind, min_size=size, exact=exact))

        F.add(tuple(clause))

    return out





_solvers = {}





BUILDS = {"default": dict(), "depth-1": dict(depth1=True),

          "everywhere + deep": dict(everywhere=True, deep=True, fuel=32768)}





def work(job):

    from logging_build import ProofSolver

    family, name, n, rows, build = job

    if build not in _solvers:

        _solvers[build] = ProofSolver(**BUILDS[build])

    rows = [tuple(r) for r in rows]

    a = _solvers[build].solve(n, rows)

    lines = analyse(rows, a["proof"])

    for r in lines:

        r.update(family=family, case=name, n=n, status=a["status"], build=build)

    return dict(family=family, case=name, n=n, status=a["status"], build=build,

                nodes=a["work"]["nodes"], lines=lines)





def worker(conn):

    while True:

        job = conn.recv()

        if job is None:

            return

        conn.send(work(job))





def run(jobs, workers, timeout):

    ctx = mp.get_context("fork")

    todo, results, timeouts = list(reversed(jobs)), [], []



    def spawn():

        a, b = ctx.Pipe()

        p = ctx.Process(target=worker, args=(b,), daemon=True)

        p.start()

        return dict(proc=p, conn=a, job=None, start=0.0)



    slots = [spawn() for _ in range(workers)]

    while todo or any(s["job"] for s in slots):

        for i, s in enumerate(slots):

            if s["job"] is None and todo:

                s["job"], s["start"] = todo.pop(), time.monotonic()

                s["conn"].send(s["job"])

            elif s["job"] is not None:

                if s["conn"].poll(0.02):

                    results.append(s["conn"].recv())

                    s["job"] = None

                elif time.monotonic() - s["start"] > timeout:

                    timeouts.append(s["job"])

                    s["proc"].kill()

                    s["proc"].join()

                    slots[i] = spawn()

    for s in slots:

        s["conn"].send(None)

    return results, timeouts





def summary(results, timeouts):

    text = ["# Discrepancy of the repair witnesses", "",

            "Every PR line in the logging build's proofs (UNSAT refutations, and the lines",

            "written before the key in SAT runs). Written: extras in the witness the engine",

            "writes. Minimal: smallest valid witness found (see discrepancy.py). Generated by",

            "discrepancy.py.", ""]

    for build in [b for b in BUILDS if any(r["build"] == b for r in results)]:

        rs = [r for r in results if r["build"] == build]

        lines = [l for r in rs for l in r["lines"]]

        to = [t for t in timeouts if t[4] == build]

        text += [f"## {build} build", "",

                 f"{len(rs)} formulas solved ({len(to)} timeouts), {len(lines)} repair lines, "

                 f"{sum(not l['valid'] for l in lines)} invalid.", "",

                 "| Family | Formulas | Median nodes | With repairs | Repair lines | Written discrepancy: median / max "

                 "| Minimal: RUP | 0 | 1 | 2 | 3 | >3 | Max minimal |",

                 "|---|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|"]

        fams = sorted({r["family"] for r in rs} | {t[0] for t in to})

        for f in fams:

            fr = [r for r in rs if r["family"] == f]

            fl = [l for r in fr for l in r["lines"]]

            c = collections.Counter(l["min_kind"] for l in fl)

            w = sorted(l["written"] for l in fl)

            nd = sorted(r["nodes"] for r in fr)

            text.append("| {} | {}{} | {} | {} | {} | {} | {} | {} | {} | {} | {} | {} | {} |".format(

                f, len(fr), f" (+{sum(t[0] == f for t in to)} timeouts)" if any(t[0] == f for t in to) else "",

                nd[len(nd) // 2] if nd else "–",

                sum(1 for r in fr if r["lines"]), len(fl),

                f"{w[len(w) // 2]} / {w[-1]}" if w else "â€“",

                c["RUP"], c["0"], c["1"], c["2"], c["3"], c[">3"],

                max((l["min_size"] for l in fl), default="â€“")))

        text.append("")

    (HERE / f"discrepancy{TAG}-summary.md").write_text("\n".join(text) + "\n")

    print("\n".join(text))





def main():

    ap = argparse.ArgumentParser()

    ap.add_argument("--workers", type=int, default=6)

    ap.add_argument("--timeout", type=float, default=120)

    ap.add_argument("--builds", default=",".join(BUILDS), help="comma-separated: " + ", ".join(BUILDS))

    ap.add_argument("--tag", default="", help="suffix for the output file names")

    args = ap.parse_args()

    builds = args.builds.split(",")

    cases = all_cases()

    from logging_build import ProofSolver

    for b in builds:

        ProofSolver(**BUILDS[b])

    jobs = [(f, name, n, rows, b) for (f, name, n, rows) in cases for b in builds]

    results, timeouts = run(jobs, args.workers, args.timeout)

    global TAG

    TAG = args.tag

    with open(HERE / f"discrepancy{TAG}.csv", "w", newline="") as fh:

        w = csv.DictWriter(fh, ["build", "family", "case", "n", "status", "clause_len", "written",

                                "valid", "min_kind", "min_size", "exact"])

        w.writeheader()

        for r in results:

            w.writerows(r["lines"])

    summary(results, timeouts)





if __name__ == "__main__":

    main()

