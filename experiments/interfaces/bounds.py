"""Minor certificates bound every elimination order on the graph actually tested."""
import argparse,csv
from pathlib import Path
from itertools import combinations
from collections import Counter
from archive import cases
from solver import schedule


def graph(f):
    g={abs(l):set() for c in f for l in c}
    for row in f:
        for a,b in combinations(map(abs,row),2):
            g[a].add(b)
            g[b].add(a)
    return g


def lower(f,strategy):
    g=graph(f)
    best=-1
    proof=[]
    trail=[]
    while g:
        x=min(g,key=lambda v:(len(g[v]),v))
        if len(g[x])>best:
            best=len(g[x])
            proof=trail.copy()
        near=g.pop(x)
        if not near:
            trail.append((x,0))
            continue
        # Contract x into one of its neighbors.
        if strategy==0:y=min(near,key=lambda u:(len(g[u]&near),len(g[u]),u))
        elif strategy==1:y=min(near,key=lambda u:(len(g[u]),len(g[u]&near),u))
        else:y=min(near,key=lambda u:(len(g[u]&near),-len(g[u]),-u))
        trail.append((x,y))
        for u in near:
            g[u].remove(x)
            if u!=y:
                g[u].add(y)
                g[y].add(u)
    return best,proof


def check(f,proof):
    # Independently recover the minor using bags of original vertex names.
    edges={tuple(sorted(p)) for c in f for p in combinations(map(abs,c),2)}
    owner={abs(x):abs(x) for c in f for x in c}
    for x,y in proof:
        assert x in owner.values() and (y==0 or y in owner.values()) and x!=y
        if y:
            assert any({owner[i],owner[j]}=={x,y} for i,j in edges)
        for i in owner:
            if owner[i]==x:owner[i]=y
    g={i:set() for i in owner.values() if i}
    for a,b in edges:
        u,v=owner[a],owner[b]
        if u and v and u!=v:g[u].add(v);g[v].add(u)
    return min(map(len,g.values()))


def run(out,repo):
    by=Counter()
    with (out/'archive.csv').open(newline='') as fr,(out/'widths.csv').open('w',newline='') as fp:
        for j,((name,fam,n,f,truth),a) in enumerate(zip(cases(repo),csv.DictReader(fr),strict=True)):
            assert a['case']==name and a['route']!='checked'
            cap=int(a['cap'])
            lb,path=max((lower(f,t) for t in range(3)),key=lambda r:r[0])
            assert check(f,path)==lb
            _,plan,stop=schedule(f,n)
            ub=max(len(b) for _,b in plan)
            assert lb<=ub and not stop and (ub>cap)==(a['status']=='OUTSIDE')
            kind='decided' if ub<=cap else 'proved above cap' if lb>cap else 'gap'
            rec=dict(case=name,family=fam,cap=cap,lower=lb,upper=ub,verdict=kind,
                     minor=' '.join('%d>%d'%p for p in path),
                     order=' '.join(str(x) for x,_ in plan))
            by[fam,kind]+=1
            if not j:
                writer=csv.DictWriter(fp,fieldnames=rec,lineterminator='\n')
                writer.writeheader()
            writer.writerow(rec)
    print(by,flush=True)


if __name__=='__main__':
    if not __debug__:raise SystemExit('enable assertions')
    p=argparse.ArgumentParser()
    p.add_argument('--repo',type=Path,required=True)
    p.add_argument('--out',type=Path,default=Path('rerun'))
    a=p.parse_args()
    run(a.out,a.repo)
