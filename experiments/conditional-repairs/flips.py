"""Generate flips from parity equations and certify each change on the original CNF."""
from itertools import combinations
from grids import bit, true, literal_bits, scopes

def basis(f):
    """Homogeneous system on flips for scopes that are exactly parity tables."""
    pivots={}
    active=sorted({abs(v) for c in f for v in c})
    for support,allowed in sorted(scopes(f).items()):
        if (len(allowed)*2!=1<<support.bit_count()
            or len({x.bit_count()%2 for x in allowed})!=1):
            continue
        p=support
        while p:
            i=p.bit_length()
            if i not in pivots:
                pivots[i]=p
                break
            p ^= pivots[i]
    vectors=[]
    for free in active:
        if free in pivots:continue
        y=bit(free)
        for i,p in sorted(pivots.items()):
            if (y&p).bit_count()%2:y|=bit(i)
        vectors.append(y)
    return vectors

def find(k,degree=2):
    # This test is for a structured residual with at least one recognized
    # parity relation. Higher-dimensional subspaces can be missed.
    base=basis(k.f)
    if len(base)==len(k.vs):return None,{'calls':0,'first_hit':0}
    options=[]
    for d in range(1,degree+1):
        for group in combinations(base,d):
            x=0
            for vec in group:x^=vec
            options.append(x)
    options.sort(key=lambda x:(x.bit_count(),x))
    cache={}
    first=0
    def valid(t,h,mask):
        nonlocal first
        for c in k.f:
            if not any(bit(x)&mask for x in c):continue
            a={-t,h} if h else {-t}
            a.update(x if bit(x)&mask else -x for x in c)
            if any(-x in a for x in a):continue
            q=tuple(sorted(a,key=abs))
            if q not in cache:
                v,_=k.call(q)
                if not v and not first:first=k.calls
                cache[q]=v<0
            if not cache[q]:return False
        return True
    def info():
        return dict(calls=k.calls,first_hit=first,basis_size=len(base),candidates=len(options))
    for i in k.vs:
        for t in (-i,i):
            for g in [0]+[a for a in k.vs if a!=i]:
                masks=[]
                for h in ((-g,g) if g else (0,)):
                    choice=next((m for m in options if m&bit(t) and (not g or not m&bit(g))
                                 and valid(t,h,m)),None)
                    if choice is None:break
                    masks.append(choice)
                else:return (t,g,masks),info()
    return None,info()
