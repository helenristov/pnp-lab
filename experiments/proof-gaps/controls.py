"""Unrestricted comparison, exact replay of prefixes, and independent depth-six search."""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import json
from exact import cubes, num, masks
from examine import records, verify_answer
from instances import uid, OUT, simplify, residual
from kernel import Kernel
from probe import valid


def search(case, rows, pre, limit):
    """Separate implementation of direct search. No proof labels or repair hints."""
    k = Kernel(rows, native=False)
    def dfs(a, depth):
        v, w = k.call(a)
        if v < 0:
            return "UNSAT", None, depth
        if v == 0:
            bits = set(pre).union(w)
            return "SAT", "".join("1" if i in bits else "0" for i in range(1, case["n"]+1)), depth
        if depth == limit:
            return "UNKNOWN", None, depth
        low, key, level = dfs(a+(-v,), depth+1)
        if low == "SAT":
            return low, key, level
        high, key, level2 = dfs(a+(v,), depth+1)
        if high != "SAT" and low == "UNKNOWN":
            high = "UNKNOWN"
        return high, key, max(level, level2)
    status, key, peak = dfs((), 0)
    answer = dict(status=status, key=key, peak=peak, calls=k.calls)
    verify_answer(case, answer, pre)
    return answer


def compare(spec):
    case, info, r, a = spec
    f = case["rows"]
    cs = list(cubes(f))
    original = num(cs, case["n"])
    pre = set()
    for w in case["prefix"]:
        left, right = masks(w)
        rules = list(map(masks, f))
        for p, q in cs:
            P, Q = (p & ~right) | left, (q & ~left) | right
            assert all(P & l or Q & h for l, h in rules)
        cs = [(p | left, q | right) for p, q in cs if not (p & right or q & left)]
        f = simplify(f, set(w))
        pre.update(w)
    assert num(cs, case["n"]) == info["models"]
    assert bool(original) == bool(info["models"])
    out = dict(case=uid(case), original=original)
    out["unlimited"] = search(case, f, pre, None)
    out["raw"] = search(case, case["rows"], set(), None)
    out["raw6"] = search(case, case["rows"], set(), 6)
    for key in ("raw", "unlimited"):
        assert out[key]["status"] == ("SAT" if original else "UNSAT")
    check = search(case, f, pre, 6)
    assert all(check[t] == r["direct6"][t] for t in ("status", "key", "calls"))
    # Verify each distinct positive repair certificate with the Python implementation.
    seen = set()
    for d in (1, 2, 3, 4, 6):
        current = f
        for reason, t, block in r[f"repair{d}"]["trace"]:
            w = set(block)
            label = (tuple(current), reason, t, tuple(block))
            if label not in seen:
                k = Kernel(current, native=False)
                if reason.endswith("repair"):
                    assert k.call((t,))[1] == w and valid(k, t, w, d if reason == "extra_repair" else 0)
                elif reason == "refuted":
                    assert k.call((t,))[0] == -1 and w == {-t}
                elif reason == "key":
                    assert k.call((t,)) == (0, w)
                elif reason == "forced":
                    assert k.call(())[1] == w
                else:
                    assert reason == "conflict" and k.call(())[0] == -1
                seen.add(label)
            current = simplify(current, w)
        if d == 2:
            if r["repair2"]["status"] == "UNKNOWN":
                fixed = pre | {v for step in r["repair2"]["trace"] for v in step[2]}
                backup = search(case, current, fixed, 6)
                assert all(backup[t] == a["hybrid"]["6"][t] for t in ("status", "key"))
                assert backup["calls"] + r["repair2"]["calls"] == a["hybrid"]["6"]["calls"]
                if "after" in a:
                    k = Kernel(current, native=False)
                    out["later"] = {c["seed"]: next((j for j in range(1, 7)
                         if valid(k, c["seed"], set(c["block"]), j)), 7)
                         for c in a["after"]["candidates"]}
    out["proof_steps"] = len(seen)
    return out


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions.")
    cli = argparse.ArgumentParser()
    cli.add_argument("--workers", type=int, default=1)
    args = cli.parse_args()
    with ProcessPoolExecutor(args.workers) as pool, (OUT / "controls.jsonl").open("w", newline="\n") as fp:
        for i, out in enumerate(pool.map(compare, records()), 1):
            print(json.dumps(out, separators=(",", ":")), file=fp, flush=True)
            if i % 10 == 0:
                print("Confirmed", i, flush=True)
