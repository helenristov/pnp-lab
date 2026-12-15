"""Reproduce Note 14. No third-party modules. See README for the archived cases."""
import argparse
from collections import Counter
import csv
from hashlib import sha256
from itertools import product, combinations
import json
from pathlib import Path
from random import Random
import sys
import gzip
from choices import solve,dimacs,rank,affine,xor_rows,cover,satisfies

HERE=Path(__file__).resolve().parent


def table(path, rows):
    with path.open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def budget(n,f):
    return (len(dimacs(n,f))*8).bit_length()-1


def shuffle(n,f,seed):
    r=Random(seed)
    p=r.sample(range(1,n+1),n)
    labels=[0]+[x*r.choice((-1,1)) for x in p]
    out=[]
    for c in f:
        row=[labels[abs(l)]*(1 if l>0 else -1) for l in c]
        r.shuffle(row)
        out.append(tuple(row))
    r.shuffle(out)
    return out


def growing(k,no,seed=0):
    # Each nonempty subset of the k basis bits has its own XOR variable.
    # Each such switch is in a private NAE triple. An odd cycle demands
    # a prescribed value for each basis bit and the all-bits parity.
    assert k>=2
    f=[]
    L=(1<<k)-1
    for i in range(1,L+1):
        lo=i&-i
        if i!=lo:
            f.extend(tuple(-x if b else x for x,b in zip((i,lo,i^lo),t))
                     for t in product((0,1),repeat=3) if sum(t)%2)
        triple=(i,L+i,2*L+i)
        f.extend([triple,tuple(-x for x in triple)])
    n=3*L
    for i in [1<<j for j in range(k)]+[L]:
        desire=(1 if i!=L else (k%2)^int(no))
        lit=i if desire else -i
        for a,b in combinations(range(n+1,n+4),2):
            f.extend([(lit,a,b),(lit,-a,-b)])
        n+=3
    assert len(f)==4*(L-k)+2*L+6*(k+1)
    return n,shuffle(n,f,90000+100*k+seed) if seed else f


def tests(out):
    rng=Random(141403)
    checks=Counter()
    worst=(0,None)
    def audit(n,f):
        nonlocal worst
        a=solve(n,f,tiny=True)
        truth=any(satisfies(f,(0,)+x) for x in product(range(2),repeat=n))
        assert (a['status']=='SAT')==truth and a['status'] in ('SAT','UNSAT')
        if truth:
            assert satisfies(f,[0]+list(map(int,a['key'])))
        checks[a["status"]]+=1
        if a['rank']!='':
            # Independent minimum: brute-force every subset that hits the triples.
            v=affine(n,xor_rows(f))[0]
            ts=[sum(1<<(abs(l)-1) for l in c) for c in f if len(c)==3]
            opt=min(rank(v[i+1] for i in range(n) if (mask>>i)&1)
                    for mask in range(1<<n) if all(mask&t for t in ts))
            assert opt==a['opt']
            checks["exact_optima"]+=1
            if opt and a['rank']/opt>worst[0]:
                worst=(a['rank']/opt,dimacs(n,f).decode())
    universe=list(product(*[(i,-i) for i in (1,2,3)]))
    for m in range(256):
        audit(3,[c for j,c in enumerate(universe) if m>>j&1])
    for t in range(3000):
        n=rng.randrange(3,9)
        f=[]
        for _ in range(rng.randrange(0,6*n+1)):
            w=3 if t%2==0 else rng.choice((1,2,2,3,3,3))
            f.append(tuple(i*rng.choice((-1,1)) for i in rng.sample(range(1,n+1),w)))
        audit(n,f)
    for n,f in [(1,[()]),(1,[]),(2,[(1,),(-1,2)]),(3,[(1,),(-1,)])]:
        audit(n,f)
    checks["worst_rank_over_optimum"]=worst[0]
    print("truth tables",dict(checks),flush=True)
    (out/'small.json').write_text(json.dumps(dict(checks),sort_keys=True,indent=2)+"\n")


def positive(out):
    rows=[]
    for k in range(2,11):
        for seed in (0,1,2) if k<=8 else (0,1):
            for no in (False,True):
                n,f=growing(k,no,seed)
                a=solve(n,f,budget(n,f))
                L=2**k-1
                assert a['status']==('UNSAT' if no else 'SAT') and a['rank']==k
                assert a['nullity']==k+2*L+3*(k+1)
                assert a['pinned']==L and (not no or a['attempts']==1<<k)
                rows.append(dict(k=k,variant=seed,**a))
        print("positive family",k,n,len(f),a['rank'],a['attempts'],flush=True)
    table(out/'growing.csv',rows)


def old(out,repo):
    data=repo/"benchmarks/data"
    sys.path.insert(0,str(repo/"benchmarks/unified"))
    from controls import bridge_set
    from bounds import make
    with (data/'labels.csv').open(newline='') as t:
        labels={r['case']:r['expected'] for r in csv.DictReader(t)}
    with gzip.open(data/'inputs.jsonl.gz','rt') as t:
        problems=[(*r,labels[r[0]]) for r in map(json.loads,t)]
    assert len(problems)==2160 and sum(x[4]=='SAT' for x in problems)==1095
    problems+=list(bridge_set())
    for connected,k in product((0,1),range(17)):
        n,f=make(k,bool(connected))
        problems.append((f'stress-{connected}-{k}','Stress',n,f,'UNSAT'))
    assert len(problems)==2294
    rows=[]
    for tag,fam,n,f,y in problems:
        a=solve(n,f,budget(n,f))
        assert a["status"] in (y,'OUTSIDE')
        cert=('proved above' if a['rounds']!='' and a['rounds']>a['cap'] else
              'inconclusive' if a['status']=='OUTSIDE' else 'decided')
        rows.append(dict(case=tag,family=fam,expected=y,certificate=cert,**a))
    table(out/'archive.csv',rows)
    print(Counter((a['family'],a['status'],a['certificate']) for a in rows))
    (out/'provenance.txt').write_text("pnp-lab a0ae5e7474a4bf48d20ac6577c2b7d2af68aa306\n"+
        ''.join(sha256((repo/'benchmarks'/p).read_bytes()).hexdigest()+'  benchmarks/'+p+'\n'
                for p in ['data/inputs.jsonl.gz','data/labels.csv','unified/controls.py','unified/bounds.py']))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument("--out",type=Path,default=HERE/'rerun')
    p.add_argument("--repo",type=Path)
    p.add_argument("--only",choices=('old','growing','tests'))
    a=p.parse_args()
    if not __debug__:
        sys.exit("Use assertions")
    a.out.mkdir(parents=True,exist_ok=True)
    if a.only in (None,'tests'):tests(a.out)
    if a.only in (None,'growing'):positive(a.out)
    if a.repo and a.only in (None,'old'):old(a.out,a.repo.resolve())
