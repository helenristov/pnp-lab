"""Retrospective test of every two-seed proposal on the 19+20 second stalls.
The exact filter is for diagnosis only. No answers feed into probe.py.
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations, product
import json
from exact import cubes, masks
from kernel import Kernel
from instances import OUT, uid, residual, check_key
from examine import records
from probe import tails, key_for


def check_pair(spec):
    case, info, result, a = spec
    if info["kind"] != "proof" or "after" not in a:
        return None
    prefix = case["prefix"] + [t[2] for t in result["repair2"]["trace"]]
    case = dict(case, prefix=prefix)
    f = residual(case)
    old = list(cubes(f))
    k = Kernel(f)
    cache = {}
    def cover(d):
        if d not in cache:
            u, v = masks(d)
            cache[d] = next(((p, q) for p, q in old if not (u & p or v & q)), None)
        return cache[d]
    # Concrete failure certificates for one-seed overwrites.
    rejected, singles = [], []
    for i in k.vs:
        for t in (-i, i):
            _, w = k.call((t,))
            assert w
            for j, d in tails(f, w):
                witness = cover(d)
                if witness is None:
                    continue
                p, q = witness
                # Turn all free survivors false in the chosen shortened clause.
                pos, neg = masks(d)
                old_key = key_for(case, {b+1 for b in range(case["n"]) if (p | neg) >> b & 1})
                new_key = list(old_key)
                for lit in w:
                    new_key[abs(lit)-1] = "1" if lit > 0 else "0"
                new_key = "".join(new_key)
                assert not check_key(new_key, case["rows"])
                assert not check_key(new_key, [f[j-1]])
                rejected.append([t, j, old_key, new_key])
                break
            else:
                singles.append(t)
    assert singles == [x["seed"] for x in a["after"]["candidates"]]
    record = dict(case=uid(case), active=len(k.vs), singles=singles, rejected=rejected,
                  tried=0, exact_pairs=0, exact_pairs_uncovered=0, complete=0,
                  first_pair=None, first_full=None)
    for i, j in combinations(k.vs, 2):
        for x, y in product((-i, i), (-j, j)):
            record["tried"] += 1
            pivot, w = k.call((x, y))
            if pivot == -1:
                continue
            if any(cover(d) is not None for _, d in tails(f, w)):
                continue
            record["exact_pairs"] += 1
            if record["first_pair"] is None:
                record["first_pair"] = [x, y, sorted(w, key=abs)]
            if pivot == 0:
                record["complete"] += 1
                key = key_for(case, w)
                if record["first_full"] is None:
                    record["first_full"] = [x, y, key]
            else:
                record["exact_pairs_uncovered"] += 1
    return record


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    cli = argparse.ArgumentParser()
    cli.add_argument("--workers", type=int, default=1)
    args = cli.parse_args()
    with ProcessPoolExecutor(args.workers) as pool, (OUT / "pairs.jsonl").open("w", newline="\n") as fp:
        for row in pool.map(check_pair, records()):
            if row:
                print(json.dumps(row, separators=(",", ":")), file=fp, flush=True)
                print(row["case"], len(row["singles"]), row["exact_pairs"], row["complete"], flush=True)
