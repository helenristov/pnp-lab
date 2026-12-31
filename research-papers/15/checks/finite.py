"""Finite stress tests of the proposed extension. No solver or network required."""
from itertools import combinations, combinations_with_replacement
if not __debug__:
    raise RuntimeError("Enable assertions")

def stress_order():
    count=0
    for k in range(0,8):
        for w in (1,3,6):
            for d in combinations_with_replacement(range(w+2*k+4),k):
                j=max([0]+[i for i,x in enumerate(d,1) if x<=w+2*i])
                h=w+2*j
                assert all(x<=h for x in d[:j])
                used=h+2
                for x in d[j:]:
                    assert x>used
                    used+=1
                assert used<=w+2*k+2
                count+=1
    print("ordered multisets",count)

def stress_closure():
    # The tests stress the structural rules, without the asymptotic cutoffs.
    # All triples of distinct equations on six variables. Some are dense.
    n=6
    triples=[sum(1<<v for v in a) for a in combinations(range(n),3)]
    sets=range(1<<n)
    checked=chain=systems=0
    for rows in combinations(triples,3):
        for r in (1,2,3):
            systems+=1
            relations=set()
            for j in range(1,r+1):
                for c in combinations(rows,j):
                    z=0
                    for x in c:z^=x
                    relations.add(z)
            def step(s):
                z=s
                for a in relations:
                    t=a&~s
                    if t.bit_count()==1:z|=t
                return z
            cl=[]
            for s in sets:
                a=step(s)
                b=a
                while (t:=step(b))!=b:b=t
                cl.append(b)
                chain+=a!=b
            d=[min(s.bit_count() for s in sets if x&~cl[s]==0) for x in sets]
            for s in sets:
                assert cl[cl[s]]==cl[s]
                assert d[s]==d[cl[s]]<=s.bit_count()
                for v in range(n):
                    u=s|(1<<v)
                    assert cl[s]&~cl[u]==0
                    assert d[s]<=d[u]<=d[s]+1
                # For every X of larger dimension there is a position outside cl(s).
                for x in sets:
                    if d[x]>d[s]:assert x&~cl[s]
                checked+=1
    print("systems with radius, domains, multi-round domains",systems,checked,chain)
    assert chain>0

if __name__=="__main__":
    stress_closure()
    stress_order()
    print("PASS")
