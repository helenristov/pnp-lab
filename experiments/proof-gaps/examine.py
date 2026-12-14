"""Analysis after solving. Independent model replay and retrospective comparison."""
import argparse
import json
from concurrent.futures import ProcessPoolExecutor
from collections import Counter
from instances import inputs, uid, residual, simplify, check_key, OUT, DEPTHS
from exact import exact, masks, cubes, num
from kernel import Kernel
from probe import valid, resume
from reference import Propagator


def replay(case, f, cs, answer, active_checks):
    """Check every accepted move on all original solutions at its stage."""
    chosen = {x for w in case["prefix"] for x in w}
    m = case["n"] - len(chosen)
    for reason, seed, block in answer.get("trace", []):
        if reason == "conflict":
            assert answer["status"] == "UNSAT" and not cs
            continue
        assert block and not any(x in chosen or -x in chosen for x in block)
        w = set(block)
        if seed:
            assert (-seed if reason == "refuted" else seed) in w
        a, b = masks(block)
        assert not (a & b)
        after = [(p | a, q | b) for p, q in cs if not (p & b or q & a)]
        assert bool(after) == bool(cs)
        signature = (reason, tuple(sorted(chosen)), tuple(block))
        if signature not in active_checks:
            if reason in ("old_repair", "extra_repair"):
                rules = list(map(masks, f))
                assert all(all(((p & ~b) | a) & left or ((q & ~a) | b) & right
                               for left, right in rules) for p, q in cs)
            elif reason in ("forced", "refuted", "extra_force"):
                assert num(after, m) == num(cs, m)
            else:
                assert reason == "key" and not simplify(f, w)
            active_checks.add(signature)
        cs = after
        chosen.update(w)
        f = simplify(f, w)
    verify_answer(case, answer, chosen)
    return f, cs


def verify_answer(case, answer, chosen):
    key = answer["key"]
    if answer["status"] == "SAT":
        assert key and len(key) == case["n"] and set(key) <= {"0", "1"}
        assert check_key(key, case["rows"])
        assert all((key[abs(t)-1] == "1") == (t > 0) for t in chosen)
    else:
        assert key is None and answer["status"] in ("UNKNOWN", "UNSAT")


def run_one(spec):
    case, info, results = spec
    assert uid(case) == info["case"] == results["case"]
    f = residual(case)
    cs = list(cubes(f))
    m = case["n"] - sum(map(len, case["prefix"]))
    assert num(cs, m) == info["models"]
    checked = set()
    for method in ("repair", "force", "direct"):
        for depth in DEPTHS:
            answer = results[f"{method}{depth}"]
            if answer["status"] != "UNKNOWN":
                assert (answer["status"] == "SAT") == bool(cs)
            replay(case, f, cs, answer, checked)
    out = dict(case=uid(case), verified_steps=len(checked))
    k = Kernel(f)
    # Audit all legitimate proposals at the *original stall*. The solver
    # ran without knowing which candidates are good or how deep to search.
    depths = {}
    for c in info["candidates"]:
        t, w = c["seed"], set(c["block"])
        assert k.call((t,))[1] == w
        assert not valid(k, t, w, 0)
        depths[t] = next((d for d in range(1, 7) if valid(k, t, w, d)), 7)
    out["depths"] = depths
    if cs:
        for d in DEPTHS:
            steps = results[f"repair{d}"]["trace"]
            first = next((t for t, depth in depths.items() if depth <= d), None)
            assert (steps[0][1] if steps else None) == first
    # Investigate the terminal position reached by depth-two repair.
    completion = results["repair2"]
    case2 = dict(case, prefix=case["prefix"] + [step[2] for step in completion["trace"] if step[2]])
    if completion["status"] == "UNKNOWN" and completion["trace"]:
        out["after"] = exact(case2)
    # Exploratory follow-up. Exactly the same pivot and branch order in both searches.
    out["hybrid"] = {}
    out["plain"] = {}
    for d in range(9):
        plain = results[f"direct{d}"] if d in DEPTHS else resume(case, "direct", d)
        if completion["status"] == "UNKNOWN":
            follow = resume(case2, "direct", d)
        else:
            follow = dict(key=completion["key"], status=completion["status"], calls=0)
        for which, instance, answer in (("plain", case, plain), ("hybrid", case2, follow)):
            if answer["status"] != "UNKNOWN":
                assert (answer["status"] == "SAT") == bool(cs)
            verify_answer(instance, answer, {x for w in instance["prefix"] for x in w})
            out[which][d] = dict(answer)
        out["hybrid"][d]["calls"] += completion["calls"]
    return out


def read(name):
    with (OUT / name).open() as fp:
        return list(map(json.loads, fp))


def records():
    return zip(inputs(), read("exact.jsonl"), read("probes.jsonl"), read("analysis.jsonl"), strict=True)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    cli = argparse.ArgumentParser()
    cli.add_argument("--workers", type=int, default=1)
    args = cli.parse_args()
    specs = zip(inputs(), read("exact.jsonl"), read("probes.jsonl"), strict=True)
    with ProcessPoolExecutor(args.workers) as pool, (OUT / "analysis.jsonl").open("w", newline="\n") as fp:
        for i, rec in enumerate(pool.map(run_one, specs), 1):
            print(json.dumps(rec, separators=(",", ":")), file=fp, flush=True)
            if i % 10 == 0:
                print("Audited", i, flush=True)
