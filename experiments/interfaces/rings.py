"""Generators only. Cell labels and planted symmetries never enter solve()."""
from itertools import product
from random import Random

def arrow(x,y,mode='free'):
    # y=(c,a,b) in cyclic order from the viewpoint of one source x[j].
    # A twist complements the source. On rigid edges also enforce x[j]=c.
    out=[]
    for j in range(3):
        u=-x[j] if mode=='flip' else x[j]
        c,a,b=y[j],y[(j+1)%3],y[(j+2)%3]
        out.extend([(u,a,b),(-u,-a,-b),(-u,b,c),(u,-b,-c)])
        if mode!='free':
            out.extend([(u,-c,b),(-u,c,-b)])  # other two already in NAE
    return sorted(set(out))


def ring(L,t,layout='crown',mode='free'):
    assert L>=3 and t>=1 and layout in ('crown','full') and mode in ('free','equal','twist','defect')
    assert layout!='crown' or t>=3
    def cell(i,a):
        start=3*((i%L)*t+a)
        return tuple(range(start+1,start+4))
    f=[]
    for i,a,b in product(range(L),range(t),range(t)):
        if layout=='crown' and a==b:
            continue
        flip=(mode=='twist' and i==L-1) or (mode=='defect' and i==0 and a==0 and b==1)
        label='free' if mode=='free' else ('flip' if flip else 'equal')
        f.extend(arrow(cell(i,a),cell(i+1,b),label))
    return 3*L*t,f


def scramble(n,f,seed):
    if seed==0:return n,f
    r=Random(seed)
    labels=[0]+[x*r.choice((-1,1)) for x in r.sample(range(1,n+1),n)]
    rows=[]
    for c in f:
        row=[labels[abs(x)]*(1 if x>0 else -1) for x in c]
        r.shuffle(row)
        rows.append(tuple(row))
    r.shuffle(rows)
    return n,rows


def tags(n):
    return [(i+1,i+2,i+3) for i in range(0,n,3)]


def pad(n,f):
    # A complete primal graph with no pure dials. Two fresh guards set to 1
    # satisfy all new clauses independently of every old variable.
    z,w=n+1,n+2
    out=list(f)
    for i in range(1,n+1):
        for j in range(i+1,n+1):
            out.extend([(i,j,z),(-i,-j,w)])
        out.extend([(i,-z,w),(-i,z,-w)])
    return n+2,out
