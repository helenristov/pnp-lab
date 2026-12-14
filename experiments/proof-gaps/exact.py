"""Retrospective analysis only. This module is never imported by the bounded solver."""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import json
from instances import inputs, uid, residual, OUT
from reference import Propagator


def cubes(f, p=0, q=0):
    """Disjoint sets of solutions. Bits absent from p and q are free."""
    while f:
        shortest = min(f, key=len)
        if not shortest:
            return
        if len(shortest) > 1:
            cnt = Counter(abs(l) for c in f for l in c)
            i = max(cnt, key=cnt.get)
            for x in (-i, i):
                yield from cubes([(x,)] + f, p, q)
            return
        x = shortest[0]
        if x > 0:
            p |= 1 << (x-1)
        else:
            q |= 1 << (-x-1)
        f = [tuple(v for v in c if v != -x) if -x in c else c for c in f if x not in c]
    assert not (p & q)
    yield p, q


def masks(clause):
    return (sum(1 << (x-1) for x in clause if x > 0),
            sum(1 << (-x-1) for x in clause if x < 0))


def num(cs, n):
    return sum(1 << (n-(p | q).bit_count()) for p, q in cs)


def exact(case):
    f = residual(case)
    left = case["n"] - sum(map(len, case["prefix"]))
    cs = list(cubes(f))
    rules = list(map(masks, f))
    assert all(all(p & a or q & b for a, b in rules) for p, q in cs)
    info = dict(case=uid(case), prefix_steps=len(case["prefix"]), rules=len(f),
                models=num(cs, left), candidates=[], forced=[])
    prop = Propagator(f)
    assert prop.close([]) == set()
    if not cs:
        info["kind"] = "impossible"
        return info
    cache = {}
    def entailed(d):
        # A non-tautological clause holds on an entire cube iff a fixed bit
        # satisfies it. Otherwise the free bits can all falsify it at once.
        if d not in cache:
            a, b = masks(d)
            cache[d] = all(p & a or q & b for p, q in cs)
        return cache[d]
    for i in prop.active:
        for t in (-i, i):
            w = prop.close([t])
            assert w and t in w
            if entailed((t,)):
                info["forced"].append(t)
            ds = [(j, tuple(x for x in c if -x not in w)) for j, c in enumerate(f, 1)
                  if w.isdisjoint(c) and any(-x in w for x in c)]
            if not all(entailed(d) for j, d in ds):
                continue
            # Independently replay each valid overwrite on every cube.
            a, b = masks(w)
            for p, q in cs:
                P, Q = (p & ~b) | a, (q & ~a) | b
                assert all(P & r or Q & s for r, s in rules)
            x, y = masks([t])
            on_branch = num(((p | x, q | y) for p, q in cs if not (p & y or q & x)), left)
            assert 0 < on_branch <= info["models"]
            assert (on_branch == info["models"]) == (t in info["forced"])
            info["candidates"].append(dict(seed=t, block=sorted(w, key=abs),
                     keeping=on_branch, tests=len(ds), forced=t in info["forced"]))
    info["kind"] = "proof" if info["candidates"] else "proposal"
    return info


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions must be enabled.")
    cli = argparse.ArgumentParser()
    cli.add_argument("--workers", type=int, default=1)
    args = cli.parse_args()
    OUT.mkdir(exist_ok=True)
    with ProcessPoolExecutor(args.workers) as pool:
        records = list(pool.map(exact, inputs()))
    with (OUT / "exact.jsonl").open("w", newline="\n") as out:
        for row in records:
            print(json.dumps(row, separators=(",", ":")), file=out)
    print(Counter((r["case"].split("-")[0], r["kind"]) for r in records))
