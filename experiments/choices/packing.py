"""Independent lower certificates for the 2,000 archived SATLIB inputs.

We seek floor(log2 N)+1 disjoint supports in each file. This diagnostic does
not change the solver or optimize the bound. A missed packing proves nothing.
"""
from collections import Counter
from pathlib import Path
import argparse,csv,gzip,json,sys
from random import Random
from choices import xor_rows
from study import table,budget


def pack(n,f,target,rng):
    edges=sorted({tuple(sorted(map(abs,c))) for c in f})
    assert all(len(e)==3 for e in edges)
    best=[]
    for _ in range(64):
        bag=edges.copy()
        rng.shuffle(bag)
        selected=[]
        while bag:
            deg=[0]*(n+1)
            for a,b,c in bag:
                deg[a]+=1
                deg[b]+=1
                deg[c]+=1
            low=min(deg[i] for i in range(1,n+1) if deg[i])
            pivot=next(i for e in bag for i in e if deg[i]==low)
            pick=min((e for e in bag if pivot in e),key=lambda t:sum(deg[i] for i in t))
            selected.append(pick)
            if len(selected)==target:
                return selected
            bag=[e for e in bag if not (e[0] in pick or e[1] in pick or e[2] in pick)]
        if len(selected)>len(best):
            best=selected
    return best


def cases(repo):
    with gzip.open(repo/"benchmarks/data/inputs.jsonl.gz","rt") as t:
        for name,family,n,f in map(json.loads,t):
            if family=='SATLIB':
                yield name,n,f


def run(repo,dest):
    rng=Random(145111)
    rows=[]
    for name,n,f in cases(repo):
        cap=budget(n,f)
        p=pack(n,f,cap+1,rng)
        rows.append(dict(case=name,cap=cap,lower=len(p),
                         triples=" ".join(",".join(map(str,e)) for e in p)))
    table(dest,rows)


def verify(repo,dest):
    counts=Counter()
    with dest.open(newline='') as src:
        for (name,n,f),r in zip(cases(repo),csv.DictReader(src),strict=True):
            assert name==r["case"] and budget(n,f)==int(r['cap'])
            assert not xor_rows(f)  # each coordinate is its own free bit
            p=[tuple(map(int,t.split(','))) for t in r['triples'].split()]
            edges={tuple(sorted(map(abs,c))) for c in f}
            assert set(p)<=edges and int(r['lower'])==len(p)
            assert len(set(x for t in p for x in t))==3*len(p)
            counts[len(p),int(r['cap'])]+=1
    assert sum(counts.values())==2000
    print('Packing certificate counts (lower, cap)',counts)


if __name__=="__main__":
    if not __debug__:sys.exit("Enable assertions")
    parser=argparse.ArgumentParser()
    parser.add_argument("--repo",type=Path,required=True)
    parser.add_argument("--file",type=Path,default=Path(__file__).resolve().parent/"data/packings.csv")
    parser.add_argument("--new",action='store_true')
    a=parser.parse_args()
    if a.new:run(a.repo,a.file)
    verify(a.repo,a.file)
