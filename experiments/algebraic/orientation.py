#!/usr/bin/env python3
"""Companion to 'Can every lock open on all ones?' Python 3.10+, standard library.

Run python orientation.py for the paper's tests. Or try
  python orientation.py --example 010110101101
  python orientation.py --dimacs my.cnf -k 3
Define each clause using three distinct variables. Positive indices are
unnegated, negative indices are negated. Printed strings run x1 through xn.
The solver returns UNKNOWN if the deductions plus one verified candidate
are inconclusive. Exhaustive search is used only by the test harness.
"""
from argparse import ArgumentParser
from collections import defaultdict
from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations, product
from math import comb
from random import Random
from pathlib import Path


def bits(x, n):
    return format(x, f"0{n}b")[::-1]


def masks(c):
    """Return variable support and the one local assignment the clause forbids."""
    return (sum(1 << (abs(l)-1) for l in c), sum(1 << (-l-1) for l in c if l < 0))


def satisfies(f, x):
    return all(any(((x >> (abs(l)-1)) & 1) == (l > 0) for l in c) for c in f)


def flip(f, mask):
    return [tuple(-l if (mask >> (abs(l)-1)) & 1 else l for l in c) for c in f]


def equation(A, row, b):
    """Insert parity(row)=b in triangular basis A. False iff inconsistent."""
    while row:
        p = row.bit_length()-1
        if p not in A:
            A[p] = row, b
            return True
        old, bit = A[p]
        row ^= old
        b ^= bit
    return not b


def compatible(A, variables, row):
    B = A.copy()
    return all(equation(B, 1 << j, (row >> j) & 1) for j in variables)


def candidate(A, n):
    """Set nonpivots to 1. Back substitute, lowest-index pivot first."""
    x = (1 << n)-1
    for p in sorted(A):
        row, b = A[p]
        if ((row & x).bit_count() & 1) != b:
            x ^= 1 << p
    return x


def components(g):
    """Iterative Kosaraju algorithm on vertices (parity mask << 1) | truth."""
    rev = defaultdict(list)
    for u in g:
        for v in g[u]:
            rev[v].append(u)
    seen, order = set(), []
    for root in g:
        if root in seen:
            continue
        seen.add(root)
        stack = [(root, iter(g[root]))]
        while stack:
            u, it = stack[-1]
            v = next(it, None)
            if v is None:
                order.append(u)
                stack.pop()
            elif v not in seen:
                seen.add(v)
                stack.append((v, iter(g[v])))
    seen.clear()
    for root in reversed(order):
        if root in seen:
            continue
        group, stack = {root}, [root]
        seen.add(root)
        while stack:
            for v in rev[stack.pop()]:
                if v not in seen:
                    seen.add(v)
                    group.add(v)
                    stack.append(v)
        yield group


@lru_cache(maxsize=4096)
def local(k, rows, pairs):
    """Derive constant parities and all forbidden parity pairs in local coordinates."""
    full = (1 << len(rows))-1
    cols = {}
    units, edges = [], []
    for p in range(1, 1 << k):
        truth = sum(((p & x).bit_count() & 1) << j for j,x in enumerate(rows))
        cols[p] = (full ^ truth, truth)
        if truth in (0, full):
            units.append((p, int(truth == full)))
    if pairs:
        for p,q in combinations(cols, 2):
            for a,b in product(range(2), repeat=2):
                if not (cols[p][a] & cols[q][b]):
                    edges.append((p, a, q, 1-b))
                    edges.append((q, b, p, 1-a))
    return units, edges


@dataclass(frozen=True)
class Result:
    status: str
    witness: int | None
    ranks: tuple
    reason: str


def orient(n, f, k=3, pairs=True):
    """A sound, incomplete polynomial-time procedure for any fixed k >= 3."""
    if not 3 <= k <= n:
        raise ValueError("require 3 <= k <= n")
    f = list(f)
    if any(len(c) != 3 or len({abs(l) for l in c}) != 3 or
           any(not 1 <= abs(l) <= n for l in c) for c in f):
        raise ValueError("each clause must use three distinct dials from 1 to n")
    groups = defaultdict(set)
    for c in f:
        s, bad = masks(c)
        groups[s].add(bad)
    # Exact-size windows containing a clause suffice. A smaller window's
    # constraints are included in every larger window that contains it.
    windows = []
    for w in combinations(range(n), k):
        support = sum(1 << j for j in w)
        if k == 3:
            if support not in groups:
                continue
            rules = [(support, groups[support])]
        else:
            rules = [(s, bad) for s,bad in groups.items() if s & support == s]
            if not rules:
                continue
        lift = [sum(1 << j for i,j in enumerate(w) if (a >> i) & 1)
                for a in range(1 << k)]
        allowed = tuple(a for a,x in enumerate(lift)
                        if all((x & s) not in bad for s,bad in rules))
        windows.append((w,lift,allowed))
    A, history = {}, [0]
    def no(msg):
        return Result("UNSAT", None, tuple(history), msg)
    while True:
        learned = set()
        g = defaultdict(set)
        for w,lift,allowed in windows:
            rows = tuple(a for a in allowed if not A or compatible(A,w,lift[a]))
            if not rows:
                return no("empty window")
            units, edges = local(k, rows, pairs)
            for p,b in units:
                learned.add((lift[p],b))
                if pairs:
                    u = (lift[p] << 1) | b
                    g[u ^ 1].add(u)
                    g.setdefault(u, set())
            for p,a,q,b in edges:
                u, v = (lift[p]<<1)|a, (lift[q]<<1)|b
                g[u].add(v)
                g.setdefault(v, set())
        for block in components(g):
            u = min(block)
            for v in block:
                if (v ^ 1) in block:
                    return no("contradictory implications")
                if u != v:
                    learned.add(((u ^ v) >> 1, (u ^ v) & 1))
        before = len(A)
        for row,b in sorted(learned):
            if not equation(A,row,b):
                return no("inconsistent parity equations")
        if len(A) == before:
            break
        history.append(len(A))
        if len(A) == n:
            break
    x = candidate(A,n)
    if satisfies(f,x):
        return Result("SAT", x, tuple(history), "checked all clauses")
    if len(A) == n:
        return no("only candidate fails")
    return Result("UNKNOWN", None, tuple(history), "candidate fails with free bits")


def lock(n):
    # A clause is false on exactly one local row. Omit row 111 from the bans.
    return [tuple(-j if b else j for j,b in enumerate(t,1))
            for t in product(range(2),repeat=3) if t != (1,1,1)] + [
            (-1,-2,j) for j in range(4,n+1)]


def ring(impossible=False):
    # Terminals 1,5,9. Between consecutive terminals use three fresh bits.
    f = [(1,5,9)]
    if impossible:
        f.append((-1,-5,-9))
    for p,q in [(1,5),(5,9),(9,1)]:
        a,b,c = p+1,p+2,p+3
        for scope, fails in [
            ((p,a,b), lambda t,u,v: t and not (u^v)),
            ((a,b,c), lambda u,v,w: (u^v) and not (v^w)),
            ((b,c,q), lambda v,w,t: (v^w) and not t)]:
            for row in product(range(2),repeat=3):
                if fails(*row):
                    f.append(tuple(-j if s else j for j,s in zip(scope,row)))
    return f


SIX = [(-2,-4,-6), (-3,4,-5), (1,-2,6), (-3,5,6), (2,3,-4), (2,3,6),
       (4,5,-6), (-1,3,6), (3,4,-6), (1,2,-4), (-1,-3,-5), (2,-3,5)]


def demo(s):
    n = len(s)
    if n < 3 or set(s) - set("01"):
        raise ValueError("supply a binary target with at least three digits")
    hidden = int(s[::-1],2)
    mask = hidden ^ ((1<<n)-1)
    f = flip(lock(n),mask)
    result = orient(n,f)
    print("Solver receives only these signed clauses:", f)
    recovered = result.witness ^ ((1<<n)-1)
    print("Recovered:", bits(result.witness,n), "Flip mask:", bits(recovered,n),
          "Ranks:", result.ranks)
    assert recovered == mask and satisfies(flip(f,recovered),(1<<n)-1)


def models(n,f):
    return [x for x in range(1<<n) if satisfies(f,x)]


def tests():
    n,ones = 12,4095
    f = lock(n)
    assert models(n,f) == [ones]
    for mask in range(1<<n):
        r = orient(n,flip(f,mask))
        assert r.witness == (ones ^ mask) and r.ranks == (0,3,12)
    print("Lab: 4096/4096 masks recovered, ranks 0 -> 3 -> 12")
    target = int("010110101101"[::-1],2)
    assert orient(n,flip(f,ones ^ target),4).witness == target
    for unsat in (False,True):
        f = ring(unsat)
        exact = models(n,f)
        plain, enhanced = orient(n,f,pairs=False), orient(n,f)
        assert len(exact)==(0 if unsat else 8) and plain.status=="UNKNOWN"
        assert enhanced.status==("UNSAT" if unsat else "SAT")
        if not unsat:
            assert enhanced.witness in exact
        wider = orient(n,f,4)
        assert wider.status == enhanced.status
        assert unsat or wider.witness in exact
        print("Ring:",len(f),"clauses,",len(exact),"models. Parity only:",plain,
              "With pairs:",enhanced)
    for m in (11,12):
        f = SIX[:m]
        exact = models(6,f)
        assert [bits(x,6) for x in exact] == (["101101"] if m==11 else [])
        print("Six-dial:",m,"clauses,",len(exact),"models")
        for k in range(3,7):
            r = orient(6,f,k)
            print("  k =",k, r)
            assert k != 3 or (r.status=="UNKNOWN" and r.ranks==(0,))
            assert r.status != "SAT" or r.witness in exact
            assert r.status != "UNSAT" or not exact
    # Two disjoint copies of the eleven-clause instance, relabeled to give
    # exactly the same single solution as the worked 12-dial example.
    twin = SIX[:-1] + [tuple(l+6 if l > 0 else l-6 for l in c) for c in SIX[:-1]]
    twin = flip(twin, (45 | (45<<6)) ^ target)
    assert models(12,twin) == [target]
    assert orient(12,twin,3).status == "UNKNOWN"
    assert orient(12,twin,4).witness == target
    print("Same-key 12-dial twin:",orient(12,twin,3),orient(12,twin,4))
    for k in (3,4):
        rng = Random(20261213)  # same formulas at both widths
        counts = {"SAT":0,"UNSAT":0,"UNKNOWN":0}
        sat_total = 0
        for n in range(4,10):
            pool = [tuple(a*b for a,b in zip(t,s)) for t in combinations(range(1,n+1),3)
                    for s in product((-1,1),repeat=3)]
            assert len(pool)==8*comb(n,3)
            for _ in range(100):
                f = rng.sample(pool, 4*n)
                r = orient(n,f,k)
                exact = models(n,f)
                sat_total += bool(exact)
                counts[r.status] += 1
                assert r.status != "SAT" or r.witness in exact
                assert r.status != "UNSAT" or not exact
        print("Random checks: k =",k,counts,"SAT ground truth",sat_total,
              "no incorrect definitive answers")


def read_dimacs(path):
    f, row, n, m = [], [], None, None
    for line in Path(path).read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("c"):
            continue
        if line.startswith("p cnf "):
            n,m = map(int,line.split()[2:])
            continue
        for x in map(int,line.split()):
            if x:
                row.append(x)
            else:
                f.append(tuple(row))
                row=[]
    if row or n is None or len(f) != m:
        raise ValueError("bad DIMACS header or clause count")
    return n,f


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    inputs = parser.add_mutually_exclusive_group()
    inputs.add_argument("--example",help="construct a relabeled lab lock with this target")
    inputs.add_argument("--dimacs",help="read a 3-CNF formula")
    parser.add_argument("-k",type=int,default=3,help="window size for DIMACS input")
    args = parser.parse_args()
    if args.dimacs:
        n,f = read_dimacs(args.dimacs)
        ans = orient(n,f,args.k)
        print(ans.status, ans.reason, "ranks",ans.ranks)
        if ans.witness is not None:
            print("Witness",bits(ans.witness,n))
            print("Flip mask",bits(((1<<n)-1)^ans.witness,n))
    elif args.example:
        demo(args.example)
    else:
        tests()
