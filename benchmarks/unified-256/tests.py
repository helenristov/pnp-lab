"""Independent truth tables and regression checks. No solver libraries are used."""
from collections import Counter
from itertools import product
import re
import random
from tempfile import TemporaryDirectory
import sys

def xor3(v, charge):
    return [tuple(-x if b else x for x, b in zip(v, bits))
            for bits in product((0, 1), repeat=3) if sum(bits) % 2 != charge]


def wire(a, b, pad, charge):
    """Encode a XOR b = charge with two binary clauses disguised as triples."""
    signed_b = b if charge else -b
    return [(s*a, s*signed_b, t*pad) for s, t in product((1, -1), repeat=2)]



from locklab import HOME, MODES, Solver, read


def columns(n):
    # Column j contains all the assignments in which bit j is one.
    mask = (1 << (1 << n)) - 1
    cols = {i+1: (mask // ((1 << (1 << i))+1)) << (1 << i) for i in range(n)}
    cols.update({-i: mask ^ x for i, x in cols.items()})
    return mask, cols


def all_keys(n, rows):
    live, cols = columns(n)
    for row in rows:
        x = 0
        for literal in row:
            x |= cols[literal]
        live &= x
    return live, cols


def check_small(s, n, f, stats):
    live, cols = all_keys(n, f)
    for mode in MODES:
        a = s.solve(n, f, mode, trace=(mode=="unified"))
        assert a["status"] == ("SAT" if live else "UNSAT"), (mode, n, f)
        if live:
            assert len(a["key"]) == n and live >> int(a["key"][::-1], 2) & 1
        else:
            assert a["key"] is None
    stats["formulas"] += 1
    stats["sat" if live else "unsat"] += 1
    w = a["work"]
    assert 0 <= w["proof_checks"] <= 32
    assert w["max_depth"] <= n
    count = 0
    for line in a["trace"]:
        match = re.fullmatch(r"(.+) permits dial (\d+) = ([01])", line)
        if not match:
            continue
        kind, d, value = match.groups()
        count += 1
        stats[kind] += 1
        dial = int(d)
        side = dial if value == "1" else -dial
        old = live
        live &= cols[side]
        # Every accepted root commitment must preserve at least one key if any existed.
        assert bool(old) == bool(live), (n, f, line)
        if old:
            stats["nonvacuous_moves"] += 1
        if kind == "Single repair":
            # Map EVERY opposite key to the chosen setting, leaving all other bits alone.
            before = old & cols[-side]
            step = 1 << (dial-1)
            after = (before << step) if value == "1" else (before >> step)
            assert after & ~live == 0, (n, f, line)
    assert count == sum(w[k] for k in ("single_repairs", "guarded_repairs", "block_repairs"))
    if live:
        assert live >> int(a["key"][::-1], 2) & 1


def fixtures(s, stats):
    for name, event in [("possible","algebra_finished"), ("impossible","algebra_conflicts"),
                        ("guarded","guarded_repairs"), ("overwrite","overwrite_repairs"),
                        ("flip","flip_repairs"), ("mixed","single_repairs")]:
        n, f = read(HOME / "examples" / (name+".cnf"))
        check_small(s, n, f, stats)
        a = s.solve(n, f)
        assert a["work"][event] > 0
        if name == "impossible":
            assert a["status"] == "UNSAT" and a["work"]["probes"] == 0
        else:
            assert a["status"] == "SAT"
        if name == "mixed":
            assert a["work"]["splits"] == 0 and not a["work"]["algebra_finished"]
            assert a["work"]["signed_links"] > 0 and a["work"]["algebra_units"] > 0
            assert s.solve(n, f, "restart")["work"]["splits"] == 2
    # Make sure a missing fourth clause cannot silently become a parity row.
    for group in (xor3([1,2,3],0), xor3([1,2,3],1)):
        assert s.solve(3, group[:3]+group[:1])["work"]["parity_equations"] == 0


def boundaries(s):
    for n in [63,64,65,80,127,128,129,150,175,191,192,193,200,225,250,255,256]:
        for mode in MODES:
            eq = xor3([1,n-1,n],0) + [(1,), (-(n-1),)]
            a = s.solve(n, eq, mode)
            assert a["key"][0] == "1" and a["key"][-2:] == "01"
            assert s.solve(n, eq + [(-n,)], mode)["status"] == "UNSAT"
            assert s.solve(n, [(n,), (-n,)], mode)["status"] == "UNSAT"
            assert s.solve(n, [], mode)["status"] == "SAT"
            assert s.solve(n, [()], mode)["status"] == "UNSAT"
    for n, rows in [(0,[]), (257,[]), (256,[(257,)]), (4,[(1,2,3,4)]), (2,[(1,-1)]),
                    (3,[(0,)]), (4,[(5,)]), (4,[(True,)]), (3,[(1,1,2)])]:
        try:
            s.solve(n, rows)
        except ValueError:
            pass
        else:
            raise AssertionError("Invalid formula accepted")
    with TemporaryDirectory() as folder:
        p = type(HOME)(folder) / "bad.cnf"
        for data in ["p cnf 3 1\n1 2 3", "p cnf 3 2\n1 2 3 0", "1 2 3 0"]:
            p.write_text(data)
            try:
                read(p)
            except ValueError:
                continue
            raise AssertionError("Malformed DIMACS accepted")


def main():
    if not __debug__:
        sys.exit("Run tests without -O.")
    for p in ("baseline","improved"):
        print(p,flush=True)
        suite(Solver(p))

def suite(s):
    stats = Counter()
    boundaries(s)
    fixtures(s, stats)
    # All output words, mixed true and false bits, very high pivots.
    for n in range(1,257):
        key = ''.join("1" if (j*31+n) % 13 < 6 else "0" for j in range(1,n+1))
        f = [(v if b=="1" else -v,) for v,b in enumerate(key,1)]
        assert s.solve(n,f)["key"] == key
        assert s.solve(n,f+[(-f[-1][0],)])["status"]=="UNSAT"
    # XOR chains crossing all three limb boundaries and the top bit.
    for ids in [(1,64,65,127,128,129,192,193,256), (2,62,70,125,150,174,200,224,250)]:
        f = [(ids[0],),(-ids[1],)]
        vals = [1,0]
        for j in range(2,len(ids)):
            f.extend(xor3(ids[j-2:j+1],j%2))
            vals.append(vals[-1]^vals[-2]^(j%2))
        res=s.solve(ids[-1],f)
        assert [int(res["key"][j-1]) for j in ids]==vals
        assert s.solve(ids[-1],f+[(-ids[-1] if vals[-1] else ids[-1],)])["status"]=="UNSAT"
    # Sparse relabelings: truth tables on 10 variables whose IDs span four limbs.
    rng=random.Random(2664)
    for _ in range(500):
        ids=sorted(rng.sample(range(1,256),9))+[256]
        f=[tuple(v*rng.choice([-1,1]) for v in rng.sample(range(1,11),3)) for j in range(rng.randint(31,57))]
        live,_=all_keys(10,f)
        lifted=[tuple(ids[abs(v)-1]*(1 if v>0 else -1) for v in c) for c in f]
        z=s.solve(256,lifted)
        assert (z['status']=='SAT')==bool(live)
        if live: assert live >> sum(int(z['key'][v-1])<<i for i,v in enumerate(ids)) & 1
    print('All 256 widths and 500 sparse relabelings passed.')
    triples = list(product((1,-1), (2,-2), (3,-3)))
    for subset in range(256):
        check_small(s, 3, [row for i, row in enumerate(triples) if subset >> i & 1], stats)
    rng = random.Random(16898813)
    for i in range(5000):
        n = rng.randint(4, 12)
        domain = range(1, n+1)
        f = []
        if i % 5 == 0:
            for _ in range(rng.randint(1,n)):
                f.extend(xor3(rng.sample(domain,3), rng.randrange(2)))
        if i % 5 == 1:
            for _ in range(rng.randint(1,4)):
                f.extend(wire(*rng.sample(domain,3), rng.randrange(2)))
        for _ in range(rng.randint(1, 6*n)):
            size = rng.choice((1,2,3,3,3,3)) if i % 5 == 2 else 3
            f.append(tuple(v*rng.choice((-1,1)) for v in rng.sample(domain, size)))
        rng.shuffle(f)
        check_small(s, n, f, stats)
    assert stats["formulas"] == 5262
    print("Truth-table comparisons passed for", len(MODES), "configurations.")
    print(dict(stats))
    print("Boundary and invalid-input tests passed.")


if __name__ == "__main__":
    main()
