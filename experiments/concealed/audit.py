"""Certificate verifier. No construction or discovery code. Assertions required."""
from pathlib import Path
import subprocess as sp
import numpy as np
import gzip,json

class Classes:
    # Explicit sets and signed labels, independent of search's parent trees.
    def __init__(self,n):
        self.lab=list(range(n+1));self.pools={i:[i] for i in range(1,n+1)}
        self.fail=False
    def value(self,l):
        return self.lab[l] if l>0 else -self.lab[-l]
    def tie(self,i,j):
        a,b=self.value(i),self.value(j)
        if a==b:return
        if a==-b:self.fail=True;return
        if len(self.pools[abs(a)])>len(self.pools[abs(b)]):a,b=b,a
        for x in self.pools.pop(abs(a)):
            self.lab[x]=b if self.lab[x]==a else -b
            self.pools[abs(b)].append(x)
    def canonical(self):
        ans=[0];alias={}
        for x in self.lab[1:]:
            y=alias.setdefault(abs(x),(len(alias)+1)*(1 if x>0 else -1))
            ans.append(y if x>0 else -y)
        return ans

def proofs(path):
    with gzip.open(path,'rt') as fp:return json.load(fp)

def extract(n,f,events,exe):
    local=[a for a in events if len(a)==3]
    adj=None
    if any(not a[1] for a in local):
        ids=np.abs(f).ravel()
        assert np.all(np.bincount(ids,minlength=n+1)[1:]==80)
        adj=(ids.argsort(kind='stable')//3).reshape(n,80)
        del ids
    for base in range(0,len(local),50):
        group=local[base:base+50]
        batch=[str(len(group))]
        for vs,ix,tr in group:
            assert len(vs)==len(set(vs))==81 and min(vs)>0 and max(vs)<=n
            if ix:
                assert len(ix)==len(set(ix))==1080 and min(ix)>=0 and max(ix)<len(f)
                a=f[ix]
            else:
                unique=np.unique(adj[np.array(vs)-1])
                af=f[unique]
                a=af[np.isin(np.abs(af),vs,kind='sort').all(axis=1)]
                assert len(a)==1080
            # Use a lookup map to validate and serialize actual original clauses.
            lab={v:i+1 for i,v in enumerate(vs)}
            assert 1<=len(tr)<=512
            assert all(-1<=v<=81 for v in tr)
            z=np.abs(a)
            take=np.array(sorted(lab))
            loc=np.searchsorted(take,z)
            assert loc.max()<81 and np.array_equal(take[loc],z)
            clauses=np.sign(a)*np.array([lab[i] for i in take])[loc]
            batch.extend([f'81 1080 0 {len(tr)}', ' '.join(map(str,clauses.ravel().tolist())), ' '.join(map(str,tr))])
        txt=sp.check_output([str(Path(exe).resolve())],input=('\n'.join(batch)+'\n').encode()).decode().splitlines()
        assert len(txt)==len(group)
        for s in txt:yield s.split()

def verify(n,f,log,exe,allow_residual=False):
    assert __debug__ and n>=81 and f.shape[1]==3
    g=Classes(n)
    trees=iter(extract(n,f,log['events'],exe))
    for event in log['events']:
        if len(event)==3:
            vs,ix,tr=event
            masks=next(trees)
            if not masks:g.fail=True
            else:
                assert all(len(m)==81 for m in masks)
                bits={}
                for i,v in enumerate(vs):
                    w=''.join(m[i] for m in masks)
                    t=w.translate(str.maketrans('01','10'))
                    if w in bits:g.tie(v,bits[w])
                    elif t in bits:g.tie(v,-bits[t])
                    else:bits[w]=v
        else:
            assert len(event)==2 and min(event)>=0 and max(event)<len(f)
            a,b=({g.value(int(l)) for l in f[h]} for h in event)
            assert a=={-t for t in b} and len(a) in (1,2)
            if len(a)==1:g.fail=True
            else:
                u,v=a
                g.tie(u,-v)
    assert next(trees,None) is None
    if g.fail:
        assert log['mapping']==[]
        return 'UNSAT',0,[]
    m=g.canonical()
    assert m==log['mapping']
    # Any choice of one bit per class satisfies each clause if it contains
    # a complementary pair. This proves completeness without listing keys.
    arr=np.array(m,np.int32)
    remain=set()
    for base in range(0,len(f),120000):
        a=f[base:base+120000]
        c=np.where(a>0,arr[np.abs(a)],-arr[np.abs(a)])
        valid=np.max(c[:,:,None]==-c[:,None,:],axis=(1,2))
        if not valid.all():
            assert allow_residual
            remain.update(tuple(sorted(set(map(int,row)))) for row in c[~valid])
    sizes=sorted(map(len,g.pools.values()),reverse=True)
    if remain:
        if len(sizes)>(96*len(f)).bit_length()-1:return 'OPEN',None,sizes
        # Bit-parallel full truth table, independent of the solver's scan.
        t=np.arange(1<<len(sizes),dtype=np.int64)
        mask=np.ones(len(t),bool)
        for row in remain:
            ok=np.zeros(len(t),bool)
            for lit in row:
                ok|=((t>> (abs(lit)-1))&1)==(lit>0)
            mask&=ok
        return 'SAT' if mask.any() else 'UNSAT',int(mask.sum()),sizes
    return 'SAT',1<<len(sizes),sizes
