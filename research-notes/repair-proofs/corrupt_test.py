"""Corruption test: tamper with real proofs and compare both checkers' verdicts.

    python3 research-notes/repair-proofs/corrupt_test.py [--limit 400] [--workers 6]

Linux or WSL with g++ and dpr-trim (see crosscheck.py). Takes the logging
build's UNSAT proofs (benchmark SATLIB and mixed cases, and the UNSAT
formulas of test_proofs.py), applies one corruption of each kind below to
all eligible source proofs (a seeded sample with --limit), and checks every corrupted proof with check_dpr.py
and with dpr-trim in forward mode.

Results, as summarised in corrupt-summary.md: on real proofs both checkers
agree (crosscheck.py). On corrupted proofs, check_dpr.py never accepts a
proof that dpr-trim rejects. dpr-trim accepts more, because it ignores some
deletions (of one-literal clauses and of clauses that are reasons for
top-level assignments), stops at the first top-level conflict, and tries
RAT on every literal of a clause, not only the first; check_dpr.py's
drat_trim mode follows these rules, and the summary counts what is left.

Kinds:
  witness-flip   negate one witness literal (not the first) of a PR line
  witness-drop   remove the witness of a PR line, leaving a plain clause
  pr-negate      negate the clause literal of a PR line (and its witness copy)
  lemma-drop     remove one added line other than the empty clause
  literal-swap   replace one literal of an added line by another variable's
  no-empty       remove the final empty clause

A corrupted proof can still be a valid proof (a dropped lemma may be
unused; a changed witness may still work), so acceptance is not an error.
Writes corrupt.csv and corrupt-summary.md.
"""
import argparse
import collections
import csv
import gzip
import json
import multiprocessing as mp
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[1] / "benchmarks" / "data"
sys.path.insert(0, str(HERE))

KINDS = ["witness-flip", "witness-drop", "pr-negate", "lemma-drop", "literal-swap", "no-empty"]


def is_pr(t):
    return t and t[0] != "d" and len(t) > 2 and t[0] in t[1:-1]


def corrupt(proof, kind, rng, n):
    """Return a corrupted proof, or None if this proof has no place for this kind."""
    lines = proof.splitlines()
    adds = [j for j, l in enumerate(lines) if l.split() and l.split()[0] != "d"]
    prs = [j for j in adds if is_pr(lines[j].split())]
    if kind in ("witness-flip", "witness-drop", "pr-negate"):
        if kind == "witness-flip":
            prs = [j for j in prs if (lambda t: len(t) - 1 - t.index(t[0], 1) >= 2)(lines[j].split())]
        if not prs:
            return None
        j = rng.choice(prs)
        t = lines[j].split()
        k = t.index(t[0], 1)
        if kind == "witness-flip":
            q = rng.randrange(k + 1, len(t) - 1)
            t[q] = str(-int(t[q]))
        elif kind == "witness-drop":
            t = t[:k] + ["0"]
        else:
            t[0] = t[k] = str(-int(t[0]))
        lines[j] = " ".join(t)
    elif kind == "lemma-drop":
        cand = [j for j in adds if lines[j].split() != ["0"]]
        if not cand:
            return None
        del lines[rng.choice(cand)]
    elif kind == "literal-swap":
        cand = [j for j in adds if len(lines[j].split()) > 1]
        if not cand:
            return None
        j = rng.choice(cand)
        t = lines[j].split()
        end = t.index(t[0], 1) if is_pr(t) else len(t) - 1
        q = rng.randrange(0, end)
        old = abs(int(t[q]))
        others = [v for v in range(1, n + 1) if v != old and str(v) not in t and str(-v) not in t]
        if not others:
            return None
        new = rng.choice(others) * rng.choice((1, -1))
        if q == 0 and is_pr(t):
            t[end] = str(new)
        t[q] = str(new)
        lines[j] = " ".join(t)
    else:
        e = [j for j in adds if lines[j].split() == ["0"]]
        if not e:
            return None
        del lines[e[-1]]
    return "\n".join(lines) + "\n"


_solver = None


def work(job):
    global _solver
    from check_dpr import check
    from crosscheck import dpr_trim
    from logging_build import ProofSolver
    if _solver is None:
        _solver = ProofSolver()
    name, family, n, rows, seed = job
    rows = [tuple(r) for r in rows]
    a = _solver.solve(n, rows)
    rng = random.Random(seed)
    out = []
    for kind in KINDS:
        bad = corrupt(a["proof"], kind, rng, n)
        if bad is None:
            continue
        ours, msg, _ = check(rows, bad)
        compat, _, _ = check(rows, bad, drat_trim=True)
        theirs = dpr_trim(n, rows, bad)
        nodel = "\n".join(l for l in bad.splitlines() if not l.startswith("d"))
        nodel_ok, _, _ = check(rows, nodel, drat_trim=True)
        out.append(dict(case=name, family=family, kind=kind, ours=ours, compat=compat, dpr_trim=theirs,
                        no_deletions=nodel_ok))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dpr-trim", help="path to the external checker")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--limit", type=int, default=0, help="use only this many proofs (0 = all)")
    args = ap.parse_args()
    import crosscheck
    if args.dpr_trim:
        crosscheck.DPR_TRIM = args.dpr_trim
    from crosscheck import cases
    jobs = [(c[0], c[1], c[2], c[3], i) for i, c in enumerate(cases())
            if not (c[1] == "Parity")]               # parity proofs are long and have no repairs
    if args.limit:
        random.Random(1).shuffle(jobs)
        jobs = jobs[:args.limit]
    from logging_build import ProofSolver
    ProofSolver()
    with mp.get_context("fork").Pool(args.workers) as pool:
        rows = [r for part in pool.map(work, jobs, chunksize=8) for r in part]
    with open(HERE / "corrupt.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, ["case", "family", "kind", "ours", "compat", "no_deletions", "dpr_trim"])
        w.writeheader()
        w.writerows(rows)
    summary(rows, len(jobs))


def summary(rows, count):
    by = collections.defaultdict(collections.Counter)
    for r in rows:
        theirs = r["dpr_trim"]
        tv = "acc" if theirs == "VERIFIED" else "rej" if theirs == "NOT VERIFIED" else "der" if theirs == "DERIVATION" else "err"
        by[r["kind"]][(("acc" if r["ours"] else "rej"), tv)] += 1
    text = ["# Corruption test", "",
            f"Corrupted copies of {count} UNSAT proofs from the logging build (SATLIB, mixed,",
            "pigeonhole and the random test formulas), each checked by check_dpr.py and by",
            "dpr-trim in forward mode. Generated by corrupt_test.py.", "",
            "| Corruption | Proofs | Both reject | Both accept | Only ours accepts | Only dpr-trim accepts | Derivation only | External error |",
            "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for k in KINDS:
        c = by[k]
        der = c[("acc", "der")] + c[("rej", "der")]
        err = c[("acc", "err")] + c[("rej", "err")]
        text.append(f"| {k} | {sum(c.values())} | {c[('rej', 'rej')]} | {c[('acc', 'acc')]} "
                    f"| {c[('acc', 'rej')]} | {c[('rej', 'acc')]} | {der} | {err} |")
    decisions = [r for r in rows if r["dpr_trim"] in ("VERIFIED", "NOT VERIFIED")]
    odd = [r for r in decisions if (r["ours"] is True) != (r["dpr_trim"] == "VERIFIED")]
    text += ["", f"Disagreements between check_dpr.py (strict) and dpr-trim: {len(odd)}, by kind: "
             + ", ".join(f"{k} {v}" for k, v in sorted(collections.Counter(r['kind'] for r in odd).items())) + "."]
    loose = [r for r in odd if r["ours"] is True]
    text += [f"Of these, cases where check_dpr.py accepts and dpr-trim does not: {len(loose)}."]
    odd2 = [r for r in decisions if (r["compat"] is True) != (r["dpr_trim"] == "VERIFIED")]
    text += ["", "With check_dpr.py in dpr-trim convention mode (`drat_trim=True`: deletions of",
             "one-literal and reason clauses ignored, success at the first top-level conflict,",
             f"RAT tried on every literal), disagreements: {len(odd2)}."]
    text += [f"* {r['case']} {r['kind']}: compat {'accept' if r['compat'] else 'reject'}, dpr-trim {r['dpr_trim']}"
             for r in odd2[:20]]
    disputed = [r for r in rows if r["compat"] and r["dpr_trim"] == "NOT VERIFIED"]
    remaining = [r for r in disputed if not r["no_deletions"]]
    text += ["", f"Compatibility accepts, dpr-trim explicitly rejects: {len(disputed)}.",
             f"After stripping deletions, compatibility accepts {len(disputed)-len(remaining)} of {len(disputed)}.",
             "Remaining failures: " + (", ".join(r["case"] + " " + r["kind"] for r in remaining) or "none"),
             "", "witness-drop removes the entire witness. DERIVATION does not certify a refutation."]
    (HERE / "corrupt-summary.md").write_text("\n".join(text) + "\n")
    print("\n".join(text))


if __name__ == "__main__":
    main()
