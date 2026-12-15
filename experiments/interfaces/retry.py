"""Try other orders or strengthen minor certificates, only on the initial 33 gaps."""
from random import Random
import csv,json
from pathlib import Path
from collections import Counter
from archive import cases
from cnf import satisfies
from bounds import graph,check
from solver import eliminate
from rigid import proof
from verify_rigid import verify


def order(f,k,r,t):
    g=graph(f)
    seq=[]
    while g:
        def score(v):
            a=g[v]
            m=len(a)
            if t%3==0:return m
            missing=sum(len(a-g[j])-1 for j in a)
            return missing if t%3==1 else missing+m
        opts=[x for x in sorted(g) if len(g[x])<=k]
        if not opts:return None
        x=min(opts,key=lambda v:(score(v),r.random()))
        a=g.pop(x)
        seq.append(x)
        for y in a:
            g[y].remove(x)
            g[y].update(a-{y})
    return seq


def contract(f,k,r,t):
    g=graph(f)
    path=[]
    while len(g)>k+1:
        d=min(map(len,g.values()))
        if d>k:return path
        x=r.choice([v for v in sorted(g) if len(g[v])<=d+t%3])
        a=g.pop(x)
        if not a:
            path.append((x,0))
            continue
        y=min(sorted(a),key=lambda v:(len(g[v]&a)+r.random()*(1+(t%2)),len(g[v])))
        path.append((x,y))
        for z in a:
            g[z].remove(x)
            if z!=y:
                g[z].add(y)
                g[y].add(z)


def by_order(n,f,seq,k):
    pairs={abs(v):set() for c in f for v in c}
    for c in f:
        for v in c:
            pairs[abs(v)].update(abs(t) for t in c if t!=v)
    plan=[]
    for x in seq:
        a=pairs.pop(x)
        plan.append((x,a))
        for y in a:
            pairs[y]=(pairs[y]|a)-{x,y}
    w=max(len(a) for _,a in plan)
    assert w<=k and not pairs
    key=eliminate(n,set(map(tuple,f)),plan,None)
    if key is None:return w,'UNSAT',''
    assert satisfies(f,key)
    return w,'SAT',''.join(map(str,key[1:]))


def run(out,repo):
    counts=Counter()
    with (out/'widths.csv').open() as src,(out/'retry.csv').open('w',newline='') as dst:
        writer=None
        for (name,fam,n,f,label),a in zip(cases(repo),csv.DictReader(src),strict=True):
            if a['verdict']!='gap':continue
            k=int(a['cap'])
            r=Random('LockLab16'+name)
            rec=dict(case=name,family=fam,expected=label,cap=k,attempt=0,order='',width='',
                     minor='',lower='',fixed='',final_variable='',log='',status='gap',key='')
            for t in range(4096 if n==36 else 256):
                rec['attempt']=t+1
                seq=order(f,k,r,t)
                if seq:
                    w,ans,key=by_order(n,f,seq,k)
                    assert ans==label
                    rec.update(order=' '.join(map(str,seq)),width=w,status=ans,key=key)
                    break
                if fam=='Mixed':
                    path=contract(f,k,r,t)
                    if path:
                        lb=check(f,path)
                        assert lb>k
                        fixed,_,log,last=proof(n,f,True)
                        assert fixed==n
                        rec.update(minor=' '.join('%d>%d'%p for p in path),lower=lb,fixed=fixed,
                                   final_variable=last,log=json.dumps(log,separators=(',',':')),
                                   status='proved above cap')
                        verify(n,f,rec)
                        break
            counts[fam,rec['status']]+=1
            if writer is None:
                writer=csv.DictWriter(dst,fieldnames=rec,lineterminator='\n')
                writer.writeheader()
            writer.writerow(rec)
            print(name,rec['status'],rec['attempt'],flush=True)
    print(counts)


if __name__=='__main__':
    import argparse
    if not __debug__:raise SystemExit('Enable assertions')
    p=argparse.ArgumentParser()
    p.add_argument('--repo',type=Path,required=True)
    p.add_argument('--out',type=Path,default=Path('rerun'))
    a=p.parse_args()
    run(a.out,a.repo)
