"""One supplementary randomized local search. See Note 22 for limits."""
from random import Random
def walk(n,F,seed):
    rng=Random(seed)
    x=[rng.getrandbits(1) for _ in range(n)]
    adj=[[] for _ in x];pos={};bad=[]
    for j,t in enumerate(F):
        for i in t:adj[i].append(j)
    def update(j):
        a,b,c=F[j]
        if x[a]==x[b]==x[c]:
            if j not in pos:pos[j]=len(bad);bad.append(j)
        elif j in pos:
            k=pos.pop(j);v=bad.pop()
            if k<len(bad):bad[k]=v;pos[v]=k
    for j in range(len(F)):update(j)
    for step in range(10*n):
        if not bad:return x,step
        t=F[rng.choice(bad)]
        if rng.random()<0.30:u=rng.choice(t)
        else:
            best=100;pick=[]
            for v in t:
                x[v]^=1
                cost=0
                for j in adj[v]:
                    a,b,c=F[j];cost+=(x[a]==x[b]==x[c])
                x[v]^=1
                if cost<best:best=cost;pick=[v]
                elif cost==best:pick.append(v)
            u=rng.choice(pick)
        x[u]^=1
        for j in adj[u]:update(j)
    return (x if not bad else None),10*n
def run(dest):
    from panels import jobs,generate,independent,keystring
    from data import pack,writecsv,digest
    rows=[];sol={}
    for group in ['prior','new','density','small','large']:
        hits=0
        for case in jobs(group):
            label,n,k,s=case
            F,_=generate(case)
            x,t=walk(n,F,74000000+s)
            if x is not None:assert independent(n,F,x);hits+=1
            sol[str(s)]=keystring(x)
            rows.append(dict(panel=group,n=n,seed=s,edits=k,success=int(x is not None),flips=t,sha256=digest(n,F)))
        print(group,'walk hits',hits,flush=True)
    assert len(rows)==len(sol)
    pack(dest/'walk.json.gz',sol);writecsv(dest/'walk.csv',rows)
if __name__=='__main__':
    import sys
    from pathlib import Path
    run(Path(sys.argv[1]))

