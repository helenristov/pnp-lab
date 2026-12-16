"""Held-out matched stress test. Exactly 16 exceptions in every trial.
Seven dependent views of each of 16 new supports move errors outside M.
The decoder sees only clauses, and uses the Note 17 two-error idea after masking.
"""
from instances import *
from controls import plant
from algebra import *
import sys

def compute(n,f,drop):
    # Row operations on the column space of A. Keep an m-bit vector for each
    # independent dial column after deleting positions M. These induce a
    # linear reduction map R with kernel im(A). R(e_i) are syndrome columns.
    keep=[j for j in range(len(f)) if j not in drop]
    col=[0]*n;b=0
    for i,j in enumerate(keep):
        for z in f[j]:col[abs(z)-1]|=1<<i
        if sum(z<0 for z in f[j])%2==0:b|=1<<i
    piv={}
    for u in col:
        while u:
            i=u.bit_length()-1
            if i not in piv:piv[i]=u;break
            u^=piv[i]
    # Low first, so each pivot's tail reduces using previous pivots.
    unit=[1<<i for i in range(len(keep))]
    for i in sorted(piv):
        v=piv[i]^(1<<i);a=0
        while v:
            low=v&-v;v^=low
            a^=unit[low.bit_length()-1]
        unit[i]=a
    diag=0
    while b:
        u=b&-b;diag^=unit[u.bit_length()-1];b^=u
    return keep,unit,diag,len(piv)
def solve_two(n,f,use_mask=True):
    drop=matching(n,f) if use_mask else set()
    keep,col,d,r=compute(n,f,drop)
    ans=dict(rank=r,mask=len(drop),syndrome='over2',answer='OPEN',key='',edits='')
    if not d:bad=[]
    else:
        table={v:j for j,v in enumerate(col)}
        if d in table:bad=[keep[table[d]]]
        else:
            for i,v in enumerate(col):
                k=table.get(v^d)
                if k is not None:
                    assert i!=k
                    bad=[keep[i],keep[k]];break
            else:return ans
    # A sign toggle flips the target bit of the retained equation only.
    g=list(f)
    for j in bad:
        a,b,c=g[j];g[j]=(-a,b,c)
    rk,z=core(n,g,drop);assert z is not None and rk==r
    x=z[0]
    ans.update(syndrome=len(bad),edits=' '.join(str(j+1) for j in bad))
    if valid(f,x):ans.update(answer='SAT',key=pattern(x,n))
    return ans
def trials(seed):
    n=128;rng=Random(100000000+seed)
    _,f,x=next(plant(n,seed))
    key=vector(pattern(x,n));M=matching(n,f);A=rng.sample(sorted(M),16)
    used={abs(z) for j in A for z in f[j]};B=[]
    for j in rng.sample(range(len(f)),len(f)):
        if j in M or not used.isdisjoint(variables(f[j])):continue
        B.append(j);used.update(variables(f[j]))
        if len(B)==16:break
    assert len(B)==16
    alt={}
    for j in A+B:
        c=list(f[j])
        k=rng.choice([i for i,v in enumerate(c) if (v>0)!=bool(bit(v)&key)] or [0,1,2])
        c[k]=-c[k];alt[j]=tuple(c)
    for t in (0,1,2,3,4,8,16):
        g=f.copy()
        for j in A[t:]+B[:t]:g[j]=alt[j]
        assert valid(g,key) and exceptions(g,key)==sum(1<<j for j in A[t:]+B[:t])
        yield t,g,key
def run(out):
    rec=[];trial=[]
    for rep in range(16):
        seed=18112800+rep
        for outside,f,key in trials(seed):
            a=solve_two(128,f)
            if a['answer']=='SAT':assert valid(f,vector(a['key']))
            trial.append(dict(seed=seed,n=128,errors=16,outside=outside,sha256=digest(128,f),planted=pattern(key,128),plain=solve(128,f,0)['verdict'],**a))
    for seed,n,f in instances():
        a=solve_two(n,f)
        if a['answer']=='SAT':assert valid(f,vector(a['key']))
        rec.append(dict(seed=seed,n=n,**a))
    save(out/'leakage.csv',trial);save(out/'random-two.csv',rec)
    print('Random keys',sum(a['answer']=='SAT' for a in rec))
    for outside in (0,1,2,3,4,8,16):
        b=[r for r in trial if r['outside']==outside]
        print(outside,len(b),sum(r['plain']=='SAT' for r in b),sum(r['answer']=='SAT' for r in b),sum(r['key']==r['planted'] for r in b))
if __name__=='__main__':run(Path(sys.argv[1]))
