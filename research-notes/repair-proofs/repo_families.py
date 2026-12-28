"""Run two of LockLab's own constructed families through the proof-logging build.

1. Paper 08, Study II: S_k^- = C^- & (-z | x4 | x5) & block implications (z | -u | v).
   Paper 08 proves 4*2^k+3 main nodes without the switch repair and 1 with full repair.
   Here we check what proof the repair leaves behind.
2. Paper 09 / Study 41: 17 positive pairs plus the 5-variable all-triples core (37 clauses).
   The Study 40B writer needs 1,769,471 records with the pairs first and 26 with the core first.

Every proof is checked by check_dpr.py (strict) and by dpr-trim.
Writes repo-families.csv and repo-families-summary.md.
"""
import csv
import itertools
from pathlib import Path

from check_dpr import check
from crosscheck import dpr_trim
from logging_build import ProofSolver

HERE = Path(__file__).resolve().parent


def core(negative=True):
    rows = []
    for t in itertools.combinations(range(1, 6), 3):
        if negative or t != (1, 2, 3):
            rows.append(list(t))
        rows.append([-v for v in t])
    return rows


def s_family(k, negative=True):
    z = 6
    rows = core(negative) + [[-z, 4, 5]]
    nxt = 7
    for _ in range(k):
        block = list(range(nxt, nxt + 8))
        nxt += 8
        rows += [[z, -u, v] for u in block for v in block if u != v]
    return nxt - 1, rows


def study41(core_first):
    pairs = [[2 * i - 1, 2 * i] for i in range(1, 18)]
    c = []
    for t in itertools.combinations(range(35, 40), 3):
        c += [list(t), [-v for v in t]]
    return 39, (c + pairs if core_first else pairs + c)


def kinds(proof):
    rup = rat = pr = 0
    for line in proof.splitlines():
        f = line.split()
        if not f or f[0] == "d":
            continue
        lits = [int(x) for x in f[:-1]]
        if lits and lits[0] in lits[1:]:
            pr += 1                      # witness repeats the pivot
        else:
            rup += 1                     # RUP or RAT; check_dpr's counts separate them
    return rup, pr


def main():
    solver = ProofSolver()
    cases = []
    for k in (1, 4, 8, 15, 31):
        cases.append((f"Paper 08 S_{k}^-", *s_family(k, True)))
    for k in (1, 15):
        cases.append((f"Paper 08 S_{k}^+", *s_family(k, False)))
    cases.append(("Study 41, pairs first", *study41(False)))
    cases.append(("Study 41, core first", *study41(True)))
    out = []
    for name, n, rows in cases:
        a = solver.solve(n, [tuple(r) for r in rows])
        proof = a["proof"]
        row = dict(case=name, n=n, m=len(rows), status=a["status"], nodes=a["work"]["nodes"],
                   repairs=a["work"].get("single_repairs", ""))
        if a["status"] == "UNSAT":
            ok, msg, counts = check(rows, proof)
            adds = sum(1 for l in proof.splitlines() if l.split() and l.split()[0] != "d")
            row.update(lines=adds, rup=counts["rup"], rat=counts["rat"], pr=counts["pr"],
                       ours="VERIFIED" if ok else "REJECTED: " + msg, dpr_trim=dpr_trim(n, rows, proof))
        else:
            ok, msg, counts = check(rows, proof, refutation=False)
            row.update(lines=sum(1 for l in proof.splitlines() if l.split() and l.split()[0] != "d"),
                       rup=counts["rup"], rat=counts["rat"], pr=counts["pr"],
                       ours="valid prefix" if ok else "REJECTED: " + msg, dpr_trim="")
        out.append(row)
        print(row)
    keys = ["case", "n", "m", "status", "nodes", "repairs", "lines", "rup", "rat", "pr", "ours", "dpr_trim"]
    with open(HERE / "repo-families.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        w.writerows(out)
    md = ["# LockLab's own families through the proof-logging build", "",
          "Default build (root repairs, fuel 32). Lines count added proof lines; deletions are not counted.", "",
          "| Case | n | m | Answer | Main nodes | Proof lines | RUP | RAT | PR | check_dpr | dpr-trim |",
          "|---|---:|---:|---|---:|---:|---:|---:|---:|---|---|"]
    for r in out:
        md.append(f"| {r['case']} | {r['n']} | {r['m']} | {r['status']} | {r['nodes']} | {r['lines']} | "
                  f"{r['rup']} | {r['rat']} | {r['pr']} | {r['ours']} | {r['dpr_trim']} |")
    (HERE / "repo-families-summary.md").write_text("\n".join(md) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
