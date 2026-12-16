"""Terminal truth tables adapted from Note 18. Does not depend on the search."""
from functools import lru_cache
from algebra import *
@lru_cache(None)
def columns(q):
    z=1<<q
    full=(1<<z)-1
    # Bit i of each integer is the truth value at local assignment i.
    r=[full//((1<<(1<<j))+1) for j in range(q)]
    return full,r,[v^full for v in r]

def enumerate_cube(c,f,q):
    pos={i+1:j for j,i in enumerate(t for t,x in enumerate(c) if x=='*')}
    assert len(pos)==q
    full,neg,yes=columns(q);ok=full
    for row in f:
        values=0
        for l in row:
            j=abs(l)
            if j in pos:values|=(yes if l>0 else neg)[pos[j]]
            elif (c[j-1]=='1')==(l>0):break
        else:
            ok&=values
            if not ok:return 0,None
    if not ok:return 0,None
    w=(ok&-ok).bit_length()-1
    k=vector(c.replace('*','0'))|sum(bit(i) for i,j in pos.items() if w>>j&1)
    return ok.bit_count(),k

def affine(c,directions):
    if not c:return []
    return basis([c[0]^v for v in c[1:]]+list(directions))
