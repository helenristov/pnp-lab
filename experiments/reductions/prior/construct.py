"""Synthetic inputs only. These functions are not imported by the detector."""
import numpy as np
from functools import lru_cache
from template import versions,dim,vec,idx
from hashlib import sha256
from math import prod
M=81
@lru_cache(None)
def tables():
    a=np.array([vec(i) for i in range(81)],dtype=np.int32)
    add=(a[:,None,:]+a[None,:,:])%3 @ np.array([1,3,9,27],dtype=np.int32)
    mul=np.zeros((81,81),dtype=np.int32)
    for i in range(81):
        for j in range(81):
            tmp=np.convolve(a[i],a[j])
            for h in (6,5,4):
                tmp[h-3]-=tmp[h]      # x^4 + x + 2
                tmp[h-4]-=2*tmp[h]
            mul[i,j]=idx(tmp[:4])
    assert all(len(set(row))==81 for row in mul[1:])
    return add,mul
@lru_cache(None)
def base():
    return {name:np.array(dim(f),dtype=np.int32) for name,f in versions().items()}
def patch(out,labels,mode):
    s=base()[mode]
    out[:]=labels[np.abs(s)-1]*np.sign(s)
def dense(h,mode):
    # Mode 'shift' changes the point or the whole flag while retaining (A,b).
    add,mul=tables()
    if h==1:
        F=np.empty((1080,3),np.int32)
        patch(F,1+add[32 if mode=='shift' else 0],'free' if mode=='shift' else mode)
        return 81,F
    assert h==2
    pid,anchor=(11,44) if mode=='shift' else (81,0)
    lines=np.empty((82,81,81),np.int32)
    x=np.arange(81,dtype=np.int32)
    lines[:81,:,:]=81*x[None,None,:]+add[mul[:,None,:],x[None,:,None]]
    lines[81]=81*x[:,None]+x[None,:]
    pivot=lines[pid,0,:]
    in_pivot=np.zeros(6561,bool)
    in_pivot[pivot]=True
    out=np.empty((82,81,1080,3),np.int32)
    for j in range(82):
        ids=lines[j]
        for b,row in enumerate(ids):
            if j==pid:
                center=anchor if b==0 else 0
                use=mode if b==0 and mode in ('equal','opposite') else ('free' if b==0 else 'equal')
            else:
                center=int(np.argmax(in_pivot[row]))
                use='free'
                if mode=='conflict' and j==0 and b in (1,2):
                    use='equal' if b==1 else 'opposite'
            patch(out[j,b],1+row[add[center]],use)
    return 6561,out.reshape((-1,3))
def network(t,seed,mode):
    # Vertex i has a bulk bit U_i and an output column bit V_i.
    # Row j of tile i has a port wired to column V_{i+floor(j/2)}.
    assert t>=2
    k=t.bit_length()
    rng=np.random.default_rng(seed+4000)
    cuts=set(map(int,rng.choice(t,size=k,replace=False)))
    phase=rng.integers(0,2,(2,t))
    if mode=='opposite':phase[0,0]^=1
    if mode=='shift':
        # Rotate all cuts unless every edge is cut.
        cuts={(i+1)%t for i in cuts}
    F=np.empty((t,162,1080,3),np.int32)
    L=np.arange(1,6561*t+1,dtype=np.int32).reshape(t,81,81)
    for i in range(t):
        for j in range(81):
            v=(i+j//2)%t
            link='free'
            if mode!='wide' and (j==0 or (j==2 and i not in cuts)):
                link='opposite' if phase[0,i]!=phase[1,v] else 'equal'
            if mode=='conflict' and i==j==0:link='equal'
            if mode=='conflict' and i==0 and j==1:link='opposite'
            nodes=L[i,j,:].copy()
            nodes[0]=L[v,j,0]
            patch(F[i,j],nodes,link)
            patch(F[i,81+j],L[i,:,j],'equal')
    return 6561*t,F.reshape((-1,3))

def hide(n,F,seed):
    rng=np.random.default_rng(seed)
    order=rng.permutation(n).astype(np.int32)+1
    order*=rng.choice(np.array([-1,1],dtype=np.int32),size=n)
    # First canonicalize slot order & row order independently of sign changes.
    # This matters for a shifted special point in a dense test.
    if n<=6561:
        z=np.abs(F)
        F=np.take_along_axis(F,np.argsort(z,axis=1),axis=1)
        del z
        i,j,k=np.abs(F).T
        F=F[np.lexsort((k,j,i))].copy()
        del i,j,k
    for start in range(0,len(F),100000):
        a=F[start:start+100000]
        a[:]=order[np.abs(a)-1]*np.sign(a)
        # Fisher-Yates within each triple.
        for j in (2,1):
            u=np.arange(len(a));v=rng.integers(0,j+1,len(a))
            a[:,j],a[u,v]=a[u,v].copy(),a[:,j].copy()
    F=F[rng.permutation(len(F))]
    return F,order
def sample(family,s,seed,mode):
    n,F=dense(s,mode) if family=='dense' else network(s,seed,mode)
    return n,*hide(n,F,seed)
def digest(a):
    return sha256(np.ascontiguousarray(a,dtype='<i4')).hexdigest()
def fingerprint(n,F):
    # One hash retains every ordered ID and just the product of the three signs.
    h=sha256()
    c=np.zeros(2*n+1,dtype=np.int64)
    for off in range(0,len(F),200000):
        a=F[off:off+200000]
        b=np.abs(a)
        b[:,0]*=np.prod(np.sign(a),axis=1)
        h.update(np.ascontiguousarray(b,dtype='<i4'))
        c+=np.bincount(a.flatten()+n,minlength=2*n+1)
    assert c[n]==0 and np.all(c[:n]==c[0]) and np.all(c[n+1:]==c[0])
    return h.hexdigest(),int(c[0])

if __name__=='__main__':
    print(tables()[1][4,:10])
    for fam,k in [('dense',1),('network',2)]:
        for m in ['free','shift','equal','opposite','conflict']:
            n,f,g=sample(fam,k,1001,m)
            print(fam,m,len(f),fingerprint(n,f))
