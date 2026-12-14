"""Post hoc exact model enumeration. Never imported by the discovery code."""
from pathlib import Path
from itertools import combinations, product
from random import Random
from collections import Counter
import json

ROOT=Path(__file__).resolve().parent
SEED=14012613

def cases():
    old=[json.loads(line)['rows'] for line in (ROOT/'inputs/new-inputs.jsonl').read_text().splitlines()]
    assert len(old)==100
    for i,rows in enumerate(old,1):
        yield f'prior-{i:03}', 64, [tuple(c) for c in rows]
    gen=Random(SEED)
    pool=[(a*i,b*j,c*k) for a,b,c in combinations(range(1,65),3)
          for i,j,k in product((1,-1),repeat=3)]
    for i in range(1,101):
        yield f'fresh-{i:03}', 64, gen.sample(pool,256)


def dimacs(path):
    lines=(ROOT/'inputs'/path).read_text().splitlines()
    _,_,n,m=lines[0].split()
    F=[tuple(map(int,line.split()[:-1])) for line in lines[1:]]
    assert len(F)==int(m)
    return int(n),F


def keys(n,F):
    """Represent the set of still unsatisfied clauses by a bit vector.
    Split on a variable in a shortest unsatisfied clause. Branches partition keys.
    """
    pos=[0]*n
    neg=[0]*n
    masks=[]
    for i,c in enumerate(F):
        masks.append(sum(1<<(abs(x)-1) for x in c))
        for x in c:
            (pos if x>0 else neg)[abs(x)-1] |= 1<<i
    occ=[p|q for p,q in zip(pos,neg)]
    # Relabel clause bits in input order. Track unit / binary / ternary sets.
    groups=[sum(1<<i for i,c in enumerate(F) if len(c)==j) for j in range(4)]
    if groups[0]:return
    def search(opened, value, u,b,t):
        while u:
            cand=masks[(u&-u).bit_length()-1]&opened
            j=cand.bit_length()-1
            hit=bool(u&pos[j])
            false=neg[j] if hit else pos[j]
            if u&false:return
            if hit:value |= cand
            opened ^= cand
            u=(u&~occ[j])|(b&false)
            b=(b&~occ[j])|(t&false)
            t=t&~occ[j]
        if not (b|t):
            extra=opened
            while True:
                yield value|extra
                if not extra:return
                extra=(extra-1)&opened
        pool=b or t
        live=b|t
        candidates=masks[(pool&-pool).bit_length()-1]&opened
        best=-1
        while candidates:
            v=candidates&-candidates
            candidates-=v
            i=v.bit_length()-1
            score=(b&occ[i]).bit_count()*3+(live&occ[i]).bit_count()
            if score>best:
                best=score
                j=i
        v=1<<j
        for truth, false in ((False,pos[j]),(True,neg[j])):
            yield from search(opened^v,value|v if truth else value,
                              b&false,(b&~occ[j])|(t&false),t&~occ[j])
    yield from search((1<<n)-1,0,*groups[1:])


def bit(lit):
    return 1<<(abs(lit)-1)


def valid(x,F):
    return all(any(bool(x&bit(v))==(v>0) for v in c) for c in F)


def profile(n,models):
    if not models:return {}
    joint=missing=0
    for x in models:
        joint|=x
        missing|=~x
    return dict(vary=(joint&missing).bit_count())


if __name__=='__main__':
    for name,n,F in cases():
        S=set(keys(n,F))
        print(name,len(S),profile(n,S).get('vary',-1),flush=True)
