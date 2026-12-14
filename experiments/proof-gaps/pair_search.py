"""Independent follow-up: two guesses then P2. No access to the exact audit."""
import argparse
import json
from itertools import combinations, product
from concurrent.futures import ProcessPoolExecutor
from instances import inputs, OUT, uid, residual
from kernel import Kernel
from probe import key_for


def try_pairs(case):
    f = residual(case)
    k = Kernel(f)
    for i, j in combinations(k.vs, 2):
        for a in product((-i, i), (-j, j)):
            v, w = k.call(a)
            if v == 0:
                # No exact solution oracle. Replay the successful test without C++.
                assert Kernel(f, native=False).call(a) == (0, w)
                return dict(status="SAT", key=key_for(case, w), trials=k.calls, seeds=a,
                            block=sorted(w, key=abs))
    return dict(status="UNKNOWN", key=None, trials=k.calls, seeds=None)


def run(spec):
    case, probes = spec
    assert uid(case) == probes["case"]
    raw = try_pairs(dict(case, prefix=[]))
    plain = try_pairs(case) if case["prefix"] else raw
    fixed = probes["repair2"]
    if fixed["status"] == "UNKNOWN":
        if fixed["trace"]:
            prefix = case["prefix"] + [t[2] for t in fixed["trace"]]
            hybrid = try_pairs(dict(case, prefix=prefix))
        else:
            hybrid = plain
    else:
        hybrid = dict(status=fixed["status"], key=fixed["key"], trials=0, seeds=None)
    return dict(case=uid(case), raw=raw, plain=plain, hybrid=hybrid)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    cli = argparse.ArgumentParser()
    cli.add_argument("--workers", type=int, default=1)
    args = cli.parse_args()
    with (OUT / "probes.jsonl").open() as fp:
        specs = list(zip(inputs(), map(json.loads, fp), strict=True))
    with ProcessPoolExecutor(args.workers) as pool, (OUT / "pair_search.jsonl").open("w", newline="\n") as fp:
        for i, result in enumerate(pool.map(run, specs), 1):
            print(json.dumps(result, separators=(",", ":")), file=fp, flush=True)
            if i % 10 == 0:
                print("Pairs", i, flush=True)
