"""Optional one-key test from the reduced signed clauses alone.
All arithmetic in elimination is over F_3. Failure is always OPEN.
"""
from itertools import product
import numpy as np
from discover import Signed

def rainbow(n,f,mapping):
    # Reconstruct the quotient without access to any planted labels.
    v=int(np.max(np.abs(mapping)))
    orient=Signed(v)
    triples=set()
    groups=mapping[np.abs(f)]*np.sign(f)
    for row in groups.tolist():
        u,w,z=row
        if u==-w or w==-z or u==-z:continue
        if len(set(row))<3:return 'OPEN',None,0,0,None
        orient.union(u,w);orient.union(w,z)
        triples.add(tuple(sorted(map(abs,row))))
    if orient.conflict or not triples:return 'OPEN',None,0,0,None
    E=np.array(sorted(triples),np.int32)-1
    # Choose the first component bit as zero in each component (color shifts).
    roots=orient.mapping()[1:]
    gauges=np.unique(abs(roots),return_index=True)[1]
    mat=np.zeros((len(E)+len(gauges),v),np.int64)
    for j,line in enumerate(E):mat[j,line]=1
    for j,t in enumerate(gauges):mat[len(E)+j,t]=1
    k=0;piv=[]
    for x in range(v):
        p=np.flatnonzero(mat[k:,x])
        if not len(p):continue
        m=int(p[0])+k
        mat[[m,k]]=mat[[k,m]]
        if mat[k,x]==2:mat[k]=(2*mat[k])%3
        for i in np.flatnonzero(mat[:,x]):
            if i!=k:mat[i]=(mat[i]-mat[i,x]*mat[k])%3
        piv.append(x);k+=1
    free=sorted(set(range(v))-set(piv));d=len(free)
    if 3**d>96*len(f):return 'OPEN',d,0,0,None
    tested=0;good=0;witness=None
    for values in product(range(3),repeat=d):
        c=np.zeros(v,np.int64)
        c[free]=values
        c[piv]=(-mat[:k,free]@c[free])%3
        tested+=1
        if np.any(c[E[:,0]]==c[E[:,1]]):continue
        assert np.all(c[E].sum(axis=1)%3==0)
        # Color zero gets +1, colors one and two get -1.
        bias=np.sign(roots)*np.where(c==0,1,-1)
        key=np.zeros(n+1,np.int32)
        key[1:]=np.sign(mapping[1:])*bias[abs(mapping[1:])-1]
        assert np.all((key[abs(f)]==np.sign(f)).any(axis=1))
        good+=1
        if witness is None:witness=''.join('1' if i==1 else '0' for i in key[1:])
    return 'SAT' if witness else 'OPEN',d,tested,good,witness
