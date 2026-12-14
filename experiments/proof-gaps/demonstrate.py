"""Verify the worked trace and the five-dial counterexample without using an answer key."""
from itertools import product
from instances import inputs, uid, residual, check_key, simplify
from pair_search import try_pairs
from kernel import Kernel
from probe import resume


def five():
    rules = [(1, 2, 3), (-1, -2, -3), (3, 4, 5), (-3, -4, -5)]
    case = dict(n=5, rows=rules, prefix=[])
    solutions = ["".join(k) for k in product("01", repeat=5) if check_key("".join(k), rules)]
    assert len(solutions) == 18 and "01001" in solutions
    assert resume(case, "repair", 2)["status"] == "UNKNOWN"
    res = try_pairs(case)
    assert res["status"] == "UNKNOWN" and res["trials"] == 40
    print("Five dials, 18 keys. All 40 two-dial trials stall. One verified solution is 01001.")


def sixty_five():
    case = next(c for c in inputs() if uid(c) == "selected-64-65")
    f = case["rows"]
    assert not case["prefix"] and len(f) == 256 and f[143] == (-11,-48,-62)
    k = Kernel(f, native=False)
    for assumptions in ((-11,), (-11,48,62)):
        assert k.call(assumptions)[0] == 18
        assert k.call(assumptions+(-18,))[0] == -1
        assert k.call(assumptions+(18,))[0] == -1
    print("With dial 11 off, each value of dial 18 causes a contradiction.")
    prior = try_pairs(case)
    assert not prior["key"] and prior["trials"] == 8064
    r = resume(case, "repair", 2)
    assert r["status"] == "UNKNOWN"
    bits = [t[2] for t in r["trace"]]
    assert bits == [[11], [-42], [59]]
    smaller = dict(case, prefix=bits)
    assert len(residual(smaller)) == 226
    after = try_pairs(smaller)
    assert after["seeds"] == (-17,21) and after["trials"] == 3194
    assert check_key(after["key"], f)
    print("Committed 11=1, 42=0, 59=1. After 3,194 pair trials, 17=0 and 21=1 finish the lock.")
    print("All 256 original clauses passed for", after["key"])
    direct = resume(case, "direct", case["n"])
    assert direct["status"] == "SAT" and check_key(direct["key"], f)
    print(f"Calls to P2 on this lock were {r['calls'] + after['trials']:,} for repairs then pairs,"
          f" {direct['calls']} for direct search.")


if __name__ == "__main__":
    if not __debug__:raise SystemExit("Run without -O.")
    sixty_five()
    five()
