"""Blind signed group finder. Only the original n, clauses & a compiled executable.
No geometry, planted labels, truth maps, or benchmark names enter the search.
Do not run with -O. Variable IDs are 1-based. An inconclusive run returns OPEN.
"""
from pathlib import Path
from itertools import combinations
from random import Random
import numpy as np,subprocess as sp

class Signed:
    def __init__(self,n):
        self.link=list(range(n+1));self.mass=[1]*(n+1);self.left=n
        self.conflict=False
    def root(self,x):
        if x<0:return -self.root(-x)
        if self.link[x]==x:return x
        self.link[x]=self.root(self.link[x]);return self.link[x]
    def union(self,x,y):
        a,b=self.root(x),self.root(y)
        if a==b:return
        if a==-b:self.conflict=True;return
        if self.mass[abs(a)]>self.mass[abs(b)]:a,b=b,a
        self.link[abs(a)]=b if a>0 else -b
        self.mass[abs(b)]+=self.mass[abs(a)];self.left-=1
    def mapping(self):
        labels={};out=[0]
        for i in range(1,len(self.link)):
            t=self.root(i)
            if abs(t) not in labels:labels[abs(t)]=(len(labels)+1)*(1 if t>0 else -1)
            out.append(labels[abs(t)]*(1 if t>0 else -1))
        return np.array(out,np.int32)

def uniform(f,n):
    freq=np.bincount(np.abs(f).ravel(),minlength=n+1)
    return int(freq[1]) if np.all(freq[1:]==freq[1]) else -1

def dense_patches(n,f,ds,stats,exhaust=False):
    # A pair uniquely determines its third variable. This shortcut is used
    # only to propose candidate subsets. Check every induced subproblem.
    if n>10000: return
    ids=np.zeros((n+1,n+1),np.int32)
    for lo in range(0,len(f),100000):
        a=np.abs(f[lo:lo+100000])
        ix=np.arange(lo+1,lo+len(a)+1,dtype=np.int32)
        for i in range(3):
            x,y=a[:,i],a[:,i-1]
            ids[x,y]=ix;ids[y,x]=ix
    if np.count_nonzero(ids)!=n*(n-1):return
    # Build the closure of five points under completion of each pair.
    third=np.zeros(len(f)+1,np.int32)
    for lo in range(0,len(f),100000):
        a=np.abs(f[lo:lo+100000])
        third[lo+1:lo+1+len(a)]=a.sum(axis=1)
    def close(seed):
        s=np.array(seed,dtype=np.int32)
        while True:
            i=ids[np.ix_(s,s)]
            if len(s)==81:
                return s,np.unique(i)[1:]-1
            nei=third[i]-(s[:,None]+s)
            v=np.unique(nei)
            t=np.union1d(s,v[v>0])
            if len(t)==len(s) or len(t)>81:return None
            s=t
    seen=set();rng=Random(200021)
    def choices():
        if n==81:
            yield tuple(range(1,82))
            return
        stall=0
        pool=list(range(1,n+1))
        for _ in range(4*n):
            one=[i for i in pool if ds.mass[i]==1 and ds.link[i]==i]
            old=ds.left
            if len(one)<5 and ds.left<=n.bit_length():break
            group=one if len(one)>=5 else pool
            yield tuple(rng.sample(group,5))
            stall=0 if old!=ds.left else stall+1
            if stall>=64:break
        if exhaust and ds.left>n.bit_length():yield from combinations(pool,5)
    for seed in choices():
        stats['starts']+=1
        p=close(seed)
        if p is None:continue
        points,ix=p
        key=tuple(map(int,points))
        if key in seen:continue
        seen.add(key)
        if len(ix)==1080:yield points,ix

def sparse_patches(n,f,ds,stats):
    # In a simple bipartite incidence construction the common neighbors
    # of two adjacent dials complete one clique. No partition is supplied.
    pos=np.argsort(np.abs(f).ravel(),kind='stable')
    adj=(pos//3).astype(np.int32).reshape(n,80)
    del pos
    def hood(x):
        return set(map(int,np.abs(f[adj[x-1]]).ravel()))
    visited=np.zeros(n+1,np.int32);seen=set()
    for x in range(1,n+1):
        if visited[x]>=2: continue
        left=whole=hood(x)
        if len(whole)!=161: continue
        left=whole-{x}
        for _ in range(2):
            if not left:break
            y=min(left);stats['starts']+=1
            p=whole & hood(y);left-=p
            if len(p)!=81:continue
            ids=tuple(sorted(p))
            if ids in seen:continue
            seen.add(ids)
            v=np.array(ids,np.int32)
            visited[v]+=1
            indices,counts=np.unique(adj[v-1].ravel(),return_counts=True)
            take=indices[counts==3]
            if len(take)==1080:yield v,take

    # A second search covers other regular pair graphs. E.g. in the
    # NAE construction two positions 20 apart have no common external
    # neighbor, so the closed common neighborhood is exactly their block.
    for x in np.flatnonzero(visited[1:]==0)+1:
        if visited[x]:continue
        h=hood(x)
        for y in sorted(h-{int(x)}):
            ids=tuple(sorted(h & hood(y)))
            stats['starts']+=1
            if len(ids)!=81 or ids in seen:continue
            seen.add(ids)
            v=np.array(ids,np.int32)
            indices,counts=np.unique(adj[v-1].ravel(),return_counts=True)
            take=indices[counts==3]
            if len(take)!=1080:continue
            visited[v]+=1
            yield v,take
            break

def local_rows(f,v,ix):
    if len(v)!=81 or len(ix)!=1080 or len(np.unique(ix))!=1080:return None
    a=f[ix]
    t=np.abs(a)
    z=np.searchsorted(v,t)
    if z.max()>=81 or not np.array_equal(v[z],t):return None
    return np.ascontiguousarray((z+1)*np.sign(a),np.int32)

def conclude(f,n,ds):
    if ds.conflict:return dict(result='UNSAT',reason='local or cycle conflict',keys=0)
    m=ds.mapping()
    assert int(np.max(m))==ds.left
    red=set()
    for lo in range(0,len(f),200000):
        a=f[lo:lo+200000]
        x,y,z=(m[np.abs(a)]*np.sign(a)).T
        keep=(x!=-y)&(x!=-z)&(y!=-z)
        if keep.any():
            red.update(tuple(map(int,c)) for c in np.stack((x[keep],y[keep],z[keep]),axis=1))
    if not red:
        # All choices work. Evaluate one complete key again on original rows.
        b=m>0
        for lo in range(0,len(f),200000):
            a=f[lo:lo+200000]
            assert (b[np.abs(a)]==(a>0)).any(axis=1).all()
        return dict(result='SAT',reason='all rows tautological',keys=1<<ds.left)
    if ds.left>(96*len(f)).bit_length()-1:
        return dict(result='OPEN',reason='quotient exceeds cap',keys=None)
    count=0
    for x in range(1<<ds.left):
        if all(any(bool((x>>(abs(i)-1))&1)==(i>0) for i in r) for r in red):count+=1
    return dict(result='SAT' if count else 'UNSAT',reason='quotient exhausted',keys=count)

def binaries(f,n,ds,proofs):
    """Two clauses A v B and -A v -B imply A=-B. No search."""
    m=ds.mapping()
    pairs={};before=ds.left
    for lo in range(0,len(f),100000):
        a=f[lo:lo+100000]
        mapped=m[np.abs(a)]*np.sign(a)
        # Only strict binary remainders from repeated signed labels.
        for j in range(3):
            x,y,z=mapped[:,j],mapped[:,j-1],mapped[:,j-2]
            take=np.flatnonzero((x==y)&(x!=z)&(x!=-z))
            if not len(take):continue
            u,v=x[take],z[take]
            uv=np.where(abs(u)<abs(v),u,v).astype(np.int64)
            vu=np.where(abs(u)<abs(v),v,u)
            tags=uv*(2*n+1)+vu
            tags,at=np.unique(tags,return_index=True)
            for jj,k in zip(at.tolist(),tags.tolist()):
                if k in pairs:continue
                row=lo+int(take[jj])
                pairs[k]=row
                if -k not in pairs:continue
                aa=int(f[row,j]);bb=int(f[row,j-2])
                if ds.root(aa)==ds.root(-bb):continue
                ds.union(aa,-bb)
                proofs.append([row,pairs[-k]])
                if ds.conflict:return before-ds.left
    return before-ds.left

def solve(n,f,engine,exhaust=False,combine=True):
    if not __debug__:raise RuntimeError('Enable checks')
    assert f.ndim==2 and f.shape[1]==3 and f.dtype==np.int32
    for lo in range(0,len(f),200000):
        a=np.abs(f[lo:lo+200000])
        assert a.min()>0 and a.max()<=n
        x,y,z=a.T
        assert np.all((x!=y)&(x!=z)&(y!=z))
    ds=Signed(n)
    stats=dict(binary_merges=0,passes=0,starts=0,patches=0,open_patches=0,nodes=0,max_nodes=0)
    proofs=[]
    d=uniform(f,n)
    gen=dense_patches(n,f,ds,stats,exhaust) if 2*d==n-1 and n>=81 else sparse_patches(n,f,ds,stats) if d==80 and n>161 else ()
    with sp.Popen([str(Path(engine).resolve())],stdin=sp.PIPE,stdout=sp.PIPE) as p:
        for v,ix in gen:
            a=local_rows(f,v,ix)
            if a is None:continue
            stats['patches']+=1
            p.stdin.write(a.tobytes());p.stdin.flush()
            line=p.stdout.readline().split()
            if not line:raise RuntimeError('local solver failed')
            if line[0]==b'OPEN':
                stats['open_patches']+=1
                stats['nodes']+=512;stats['max_nodes']=512
                continue
            cnt=int(line[0]);stats['nodes']+=cnt;stats['max_nodes']=max(cnt,stats['max_nodes'])
            models=line[cnt+1:]
            assert len(models)==line[1:cnt+1].count(b'-1')
            before=ds.left
            if not models:ds.conflict=True
            else:
                rep={}
                for ii,t in enumerate(v):
                    key=tuple(x[ii]!=models[0][ii] for x in models)
                    y=int(t) if models[0][ii]==49 else -int(t)
                    if key in rep:ds.union(rep[key],y)
                    else:rep[key]=y
            if ds.left!=before or ds.conflict:
                proofs.append([v.tolist(),ix.tolist() if d!=80 else [],list(map(int,line[1:cnt+1]))])
            if combine and n>81 and 2*d==n-1 and stats['passes']==0 and n-ds.left>=n//8:
                stats['binary_merges']+=binaries(f,n,ds,proofs)
                stats['passes']+=1
            if ds.conflict:break
        p.stdin.close()
        if p.wait()!=0:raise RuntimeError('local solver stopped')
    if combine and 2*d==n-1 and n>81 and not ds.conflict and ds.left<n:
        stats['binary_merges']+=binaries(f,n,ds,proofs)
        stats['passes']+=1
    stats.update(conclude(f,n,ds))
    stats.update(groups=None if ds.conflict else ds.left,proofs=len(proofs))
    return stats,proofs,ds.mapping()
