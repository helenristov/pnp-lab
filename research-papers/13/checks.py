"""Finite checks for the private Paper 13 draft. Python 3.12, standard library."""
from itertools import combinations, product
from math import comb, exp, e, log
from fractions import Fraction as Q

if not __debug__:
    raise SystemExit("Run without -O")

def restrict(g, a):
    # A set of true signed literals represents a consistent assignment.
    return [c - {-v for v in a} for c in g if not c & a]

def conflict(g):
    while True:
        if any(not c for c in g):
            return True
        u = next((c for c in g if len(c) == 1), None)
        if u is None:
            return False
        g = restrict(g, u)

def pr(g, c, t):
    base = restrict(g, {-v for v in c})
    return bool(t & c) and all(conflict(restrict(base, {-v for v in d}))
                                for d in restrict(g, t))

for n in (2,3):
    assignments = [frozenset(i*v for i,v in enumerate(a,1) if v)
                   for a in product((-1,0,1), repeat=n)]
    clauses = [c for c in assignments if c]
    count = valid = nonrup = 0
    for k in range((len(clauses) if n==2 else 2)+1):
        for g in combinations(clauses,k):
            for c in clauses:
                rup = conflict(restrict(g, {-v for v in c}))
                for t in assignments:
                    if not c & t:
                        continue
                    extra = {-v for v in c if v not in t and -v not in t}
                    if not extra:
                        continue
                    count += 1
                    if pr(g,c,t):
                        valid += 1
                        nonrup += not rup
                        assert pr(g,c,t | extra), (g,c,t)
    print("completion n, tested, PR, non-RUP PR:",n,count,valid,nonrup)

triples = list(map(set, combinations(range(6),3)))
total = blocked = 0
for a,b in combinations(triples,2):
    if len(a|b)<4 or len(a^b)>2:
        continue
    for edge in triples:
        total += 1
        if (a^b)<=edge:
            assert a!=edge and b!=edge and len(a|b|edge)<6
            blocked += 1
print("two-row tests, excluded by triple expansion:",total,blocked)
# Boundary of any union of two subfamilies in the complete 3-graph on 5 points.
edges = list(map(set, combinations(range(5),3)))
boundary = [sum(1<<v for v in range(5)
                if sum(v in row for i,row in enumerate(edges) if mask>>i&1)==1)
            for mask in range(1<<len(edges))]
for a,x in enumerate(boundary):
    for b,y in enumerate(boundary):
        assert not boundary[a|b] & ~(x|y)
print("ordered pairs of subfamilies:",len(boundary)**2)
assert Q(1,5)-Q(2,11)==Q(1,55)
assert Q(1,5)-Q(2,10)==0
for W in range(8,10001):
    d = W//2
    assert 4*d*(W-d-1)>=(W-4)**2
print("width rounding checks:",10001-8)
k=(4*e/3)*(e/1.6)**1.6*1.6**3
rho=(2*k)**(-2.5)
print("B, rho, c:",59*sum(9**j for j in range(12)),rho,rho*rho/(800*log(2)))
print("PASS")
