"""Recreate Note 14 grids and deliberately deceptive variants.
Only the DIMACS formula crosses the solver boundary.
"""
from itertools import product
from random import Random
from reuse import normal

CORNERS=list(product((0,1),repeat=2))


def pair():
    # Candidate 28 in a seeded sample. Swap two signs of dial 1.
    # The pair was selected for opposite ground truths and matching counts.
    rng=Random(150024)
    for _ in range(28):
        bad=normal(tuple(i*rng.choice((-1,1)) for i in rng.sample(range(1,8),3))
                   for _ in range(30))
    good=list(bad)
    for i in (1,5):
        good[i]=tuple(-x if abs(x)==1 else x for x in bad[i])
    return bad,normal(good)


def grid(b,source):
    count=2*b
    f=[]
    for i in range(1,b+1):
        for j in range(1,b+1):
            for a,d in CORNERS:
                H=source(i-1,j-1,a,d)
                start=count
                count+=max(abs(t) for c in H for t in c)
                for c in H:
                    p,q,r=((1 if x>0 else -1)*(start+abs(x)) for x in c)
                    u,v=count+1,count+2
                    count+=2
                    f.extend([(i if not a else -i,p,u),(-u,q,v),
                              (-v,r,b+j if not d else -(b+j))])
    return count,f


def scrambled(n,f,seed):
    rng=Random(seed)
    # The solver never gets this signed permutation.
    names=[0]+[v*rng.choice((-1,1)) for v in rng.sample(range(1,n+1),n)]
    out=[]
    for c in f:
        row=[names[abs(x)] if x>0 else -names[-x] for x in c]
        rng.shuffle(row)
        out.append(tuple(row))
    rng.shuffle(out)
    return n,out


def allowed(masks,b):
    def ok(x):
        return all((masks[i*b+j]>>(2*x[i]+x[b+j]))&1
                   for i in range(b) for j in range(b))
    return any(ok(x) for x in product((0,1),repeat=2*b))


def patch(masks,b):
    h=pair()
    return grid(b,lambda i,j,a,d:h[masks[i*b+j]>>(2*a+d)&1])


def ladder():
    for b in (1,2,4,8,16):
        for yes,h in enumerate(pair()):
            for version in range(2):
                seed=150000+100*b+version # same signed scramble for both sources
                yield b,yes,seed,scrambled(*grid(b,lambda *_:h),seed)


def varied():
    rng=Random(150040)
    for i in range(16):
        yield f'mask-{i:02}',1,[i],151000+i
    for i in range(16):
        # The four cells are equalities (9) or disequalities (6).
        yield f'cycle-{i:02}',2,[6 if i>>j&1 else 9 for j in range(4)],152000+i
    for i in range(80):
        yield f'varied-{i:02}',3,[rng.randrange(1,16) for _ in range(9)],153000+i


def early():
    universe=list(product((1,-1),(2,-2),(3,-3)))
    for m in range(1,256):
        h=[c for j,c in enumerate(universe) if m>>j&1]
        yield f'subset-{m:03}',1,h,m<255,154000+m
    yield 'nae-square',2,[(1,2,3),(-1,-2,-3)],True,155001
    yield 'overlap',2,[(1,2,-3),(3,-2,4),(-1,-4,5),(1,-2,-5)],True,155002
