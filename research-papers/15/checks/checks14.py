"""Paper 14 finite stress checks. CPython 3.10+, standard library."""
from itertools import combinations, combinations_with_replacement, product
from math import e, log
if not __debug__:
    raise RuntimeError("Assertions must be enabled")

def forcing():
    # Per coordinate x and possible row sum v, pack all 255 nonempty
    # domain masks S into one integer. Bit S-1 means v outside S is {x}.
    triples = [sum(1 << x for x in a) for a in combinations(range(8),3)]
    hit = [[sum(1<<(s-1) for s in range(1,256) if v & ~s == 1<<x)
            for v in range(256)] for x in range(8)]
    weights = [sum(1<<(s-1) for s in range(1,256) if s.bit_count()==k)
               for k in range(9)]
    total = positive = systems = 0
    for rows in combinations(triples,4):
        if rows[0]|rows[1]|rows[2]|rows[3] != 255:
            continue
        if any((a|b|c).bit_count()<6 for a,b,c in combinations(rows,3)):
            continue
        systems += 1
        spans = [0]
        for row in rows:
            spans += [v^row for v in spans]
        # dp[t] has bit S-1 if exactly t distinct singleton projections.
        dp = [(1<<255)-1]
        for x in range(8):
            flag = 0
            for v in spans:
                flag |= hit[x][v]
            dp = [((a & ~flag) | (b & flag)) for a,b in zip(dp+[0],[0]+dp)]
        assert sum(a.bit_count() for a in dp)==255
        total += 255
        positive += 255-dp[0].bit_count()
        for t,bits in enumerate(dp):
            for s,mask in enumerate(weights):
                if bits & mask:
                    assert 5*t<=19*s
                    assert t<=s  # stronger finite observation for this domain only
    assert systems == 66780 and positive == 14662620
    print("systems, supports, positive projections",systems,total,positive)

def widths():
    count = 0
    for w in (1,2,5,31,100):
        for k in range(7):
            h = w
            sizes = {w,w+1}
            for _ in range(k):
                h = 5*(h+k+2)
                sizes.update([h-1,h,h+1])
            assert 4*h == 4*(5**k)*w + 5*(5**k-1)*(k+2)
            assert 4*(h+k+2)<=5*5**k*(w+k+2)
            for widths in combinations_with_replacement(sorted(sizes),k):
                cur = w
                for x in widths:
                    if cur<x<=5*(cur+k+2):
                        cur=5*(cur+k+2)
                assert cur<=h and all(x<=cur or x>5*(cur+k+2) for x in widths)
                count += 1
    print("width multisets",count)
    # Exact boundary n=5^(2q), w=5^q. Ceiling/floor issues disappear.
    for q in range(1,301):
        n,w,k=5**(2*q),5**q,q
        assert 5**k*(w+k+2)>=n
        assert 5**(k//2)*(w+k//2+2)*5**(q//2)<=3*n
    print("boundary and slack pairs",300)

def restriction():
    # Pivot is 1. Enumerate all sign choices on 2..4 for each parent.
    def signed(dom):
        return [frozenset(x*s for x,s in zip(dom,sign) if s)
                for sign in product((-1,0,1), repeat=len(dom))]
    def residual(c,s):
        return None if c&s else c-{-x for x in s}
    def subs(c):
        return [frozenset(q) for k in range(len(c)+1) for q in combinations(c,k)]
    count=0
    for a,b in product(signed(range(2,5)),repeat=2):
        if a&{-x for x in b}:
            continue
        for s in signed(range(1,5)):
            goal=residual(a|b,s)
            if goal is None:
                continue
            left,right=residual(a|{1},s),residual(b|{-1},s)
            if 1 in s:
                assert right<=goal
            elif -1 in s:
                assert left<=goal
            else:
                for u,v in product(subs(left),subs(right)):
                    assert u<=goal or v<=goal or (1 in u and -1 in v and
                            ((u-{1})|(v-{-1}))<=goal)
            count+=1
    print("surviving restricted resolution steps",count)

if __name__=="__main__":
    forcing()
    widths()
    restriction()
    a=1.9
    K=4*e/3*(e/a)**a*a**3
    print("K, lambda, beta threshold at alpha=0.5",K,(2*K)**-10,0.5/log(5))
    print("PASS")
