"""Small exact controls plus parity checks between portable and accelerated inference."""
from itertools import product
from random import Random
from instances import inputs, residual, check_key
from kernel import LIB, Kernel
from probe import resume
from pair_search import try_pairs
from demonstrate import five, sixty_five
from solve import solve


def compare(f, n):
    case = dict(n=n, rows=f, prefix=[])
    keys = ["".join(b) for b in product("01", repeat=n) if check_key("".join(b), f)]
    for method in ("repair", "force", "direct"):
        r = resume(case, method, 2)
        if r["status"] == "SAT":
            assert r["key"] in keys
        if r["status"] == "UNSAT":
            assert not keys
    r = try_pairs(case)
    if r["status"] == "SAT":
        assert r["key"] in keys
    for direct in (False, True):
        answer = solve(case, direct=direct)
        if answer["status"] == "UNKNOWN":
            assert not direct
        else:
            assert answer["status"] == ("SAT" if keys else "UNSAT")
            if keys:
                assert answer["key"] in keys


if __name__ == "__main__":
    if not __debug__:raise SystemExit("Run without -O.")
    five()
    sixty_five()
    triples = [(i, j, k) for i in (-1,1) for j in (-2,2) for k in (-3,3)]
    for mask in range(256):
        compare([c for i,c in enumerate(triples) if (mask >> i) & 1], 3)
    rng = Random(22777)
    for _ in range(256):
        n = rng.randrange(4,9)
        f = [tuple(v*rng.choice((-1,1)) for v in rng.sample(range(1,n+1),rng.choice((1,2,3,3,3,3))))
             for _ in range(rng.randrange(2, n*5))]
        compare(f,n)
    print("512 exact small comparisons passed.")
    if LIB is not None:
        for case in inputs():
            f = residual(case)
            k, python = Kernel(f), Kernel(f, native=False)
            for _ in range(20):
                t = tuple(rng.choice((-i,i)) for i in rng.sample(k.vs, rng.randrange(1,7)))
                assert k.call(t) == python.call(t)
        print("2,400 additional accelerator comparisons passed.")
