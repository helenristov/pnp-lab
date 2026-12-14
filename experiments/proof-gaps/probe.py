"""Try extra splits only at a stall. The solver never receives counts or correct answers."""
import argparse
import json
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from instances import inputs, uid, residual, check_key, simplify, OUT, DEPTHS
from kernel import Kernel, LIB


def tails(f, w):
    """The nontrivial obligations for writing w, with one-based clause indices."""
    for j, c in enumerate(f, 1):
        if not w.isdisjoint(c):
            continue
        d = tuple(v for v in c if -v not in w)
        if len(d) != len(c):
            yield j, d


def refute(k, a, depth):
    # One inconclusive child defeats this proof. The other child can be skipped.
    v, _ = k.call(a, need_block=False)
    if v < 0:
        return True
    if v == 0 or depth == 0:
        return False
    return refute(k, a+(-v,), depth-1) and refute(k, a+(v,), depth-1)


def valid(k, seed, w, depth):
    return all(refute(k, (-seed,) + tuple(-x for x in d), depth)
               for _, d in tails(k.f, w))


def direct(k, a, depth):
    """Separate comparison. A whole key can end the tree, unlike refutation."""
    v, w = k.call(a)
    if v < 0:
        return "UNSAT", None
    if v == 0:
        return "SAT", w
    if depth == 0:
        return "UNKNOWN", None
    left = direct(k, a + (-v,), depth-1)
    if left[0] == "SAT":
        return left
    right = direct(k, a + (v,), depth-1)
    if right[0] == "SAT":
        return right
    if left[0] == right[0] == "UNSAT":
        return "UNSAT", None
    return "UNKNOWN", None


def propose(k):
    """Replay Note 06 on the current clauses before any new inference."""
    v, block = k.call()
    if v < 0:
        return ("conflict", 0, set()), []
    if block:
        return ("forced", 0, block), []
    options = []
    for t in (lit for i in k.vs for lit in (-i, i)):
        v, w = k.call((t,))
        if v < 0:
            return ("refuted", t, {-t}), []
        if v == 0:
            return ("key", t, w), []
        options.append((t, w))
    for t, w in options:
        if valid(k, t, w, 0):
            return ("old_repair", t, w), []
    return None, options


def key_for(case, chosen):
    chosen = set(chosen) | {x for w in case["prefix"] for x in w}
    assert all(-x not in chosen for x in chosen)
    key = "".join("1" if i in chosen else "0" for i in range(1, case["n"]+1))
    assert check_key(key, case["rows"])
    return key


def resume(case, method, depth):
    f = residual(case)
    accepted, calls, chosen = [], 0, set()
    if method == "direct":
        k = Kernel(f)
        status, w = direct(k, (), depth)
        return dict(status=status, calls=k.calls, key=key_for(case, w) if w is not None else None)
    assert method in ("repair", "force")
    while f:
        k = Kernel(f)
        step, options = propose(k)
        if step is None and depth > 0:
            # Look for one proof in variable order, without using any exact label.
            for t, w in options:
                if method == "repair" and valid(k, t, w, depth):
                    step = ("extra_repair", t, w)
                    break
                if method == "force" and refute(k, (-t,), depth):
                    step = ("extra_force", t, w)
                    break
        calls += k.calls
        if step is None:
            return dict(status="UNKNOWN", calls=calls, trace=accepted, key=None)
        action, seed, w = step
        accepted.append([action, seed, sorted(w, key=abs)])
        if action == "conflict":
            return dict(status="UNSAT", calls=calls, trace=accepted, key=None)
        assert w and all(t not in chosen and -t not in chosen for t in w)
        chosen.update(w)
        f = simplify(f, w)
    return dict(status="SAT", calls=calls, trace=accepted, key=key_for(case, chosen))


def experiment(case):
    results = {"case": uid(case)}
    for method in ("repair", "force", "direct"):
        for depth in DEPTHS:
            r = resume(case, method, depth)
            if depth == 0:
                assert r["status"] == "UNKNOWN" and not r.get("trace")
            results[f"{method}{depth}"] = r
    return results


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--workers", type=int, default=1)
    cli.add_argument("--case", help="Example selected-64-65. Omit for all 120 cases.")
    args = cli.parse_args()
    print("Native accelerator enabled", LIB is not None, flush=True)
    if args.case:
        r = next(row for row in inputs() if uid(row) == args.case)
        print(json.dumps(experiment(r), indent=2))
    else:
        OUT.mkdir(exist_ok=True)
        with ProcessPoolExecutor(args.workers) as pool, (OUT / "probes.jsonl").open("w", newline="\n") as out:
            for i, record in enumerate(pool.map(experiment, inputs()), 1):
                print(json.dumps(record, separators=(",", ":")), file=out, flush=True)
                if i % 10 == 0:
                    print("Checked", i, flush=True)
