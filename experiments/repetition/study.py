"""Deterministic experiments, independent ground truths and sample CNFs."""
from pathlib import Path
import argparse,csv,json
from random import Random
from itertools import product,combinations
from collections import Counter
from hashlib import sha256
from fixtures import pair,grid,scrambled,early,ladder,varied,allowed,patch
from fold import solve,contract
from cnf import dimacs,satisfies
from reuse import fingerprint,matching,satisfied
from archive import exact_smallest
from blocks import optimum
ROOT=Path(__file__).resolve().parent


def table(path,rows):
    with path.open('w',newline='') as f:
        tab=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        tab.writeheader()
        tab.writerows(rows)


def record(n,f,yes,**kw):
    a=solve(n,f,**kw)
    assert a['status']==('SAT' if yes else 'UNSAT')
    key=a.pop('key')
    if yes:
        assert len(key)==n
        # Direct literal-by-literal comparison on the original clauses.
        assert all(any(key[abs(t)-1]==('1' if t>0 else '0') for t in row) for row in f)
    return dict(input_sha256=sha256(dimacs(n,f)).hexdigest(),
                key_sha256=sha256(key.encode()).hexdigest() if key else '',**a)


def tiny(out):
    rng=Random(150076)
    stats=Counter()
    def one(n,f):
        keys=[(0,)+x for x in product((0,1),repeat=n) if satisfies(f,(0,)+x)]
        rows,recipe,_,hidden=contract(f)
        active=sorted({abs(t) for c in rows for t in c})
        # Exhaustively compare the projections, including cycle and tautology cases.
        old={tuple(x[i] for i in active) for x in keys}
        new=set()
        for bits in product((0,1),repeat=len(active)):
            x=[0]*(n+1)
            for i,v in zip(active,bits):x[i]=v
            if satisfies(rows,x):
                new.add(bits)
        assert old==new
        stats['projections']+=1
        stats['with_elimination']+=int(bool(hidden))
        for merge in (False,True):
            a=record(n,f,bool(keys),cap=n,merge=merge)
            stats[a['status']]+=1
            if a['blocks']>=2:
                stats['multi_step']+=1
            rows,_,hubs,_=contract(f,merge)
            k=optimum(rows,hubs)
            assert k==exact_smallest(rows)[0]
            stats['width_checks']+=1
            at=solve(n,f,cap=k,merge=merge)
            assert at['status']==a['status']
            if k:
                assert solve(n,f,cap=k-1,merge=merge)['status']=='OUTSIDE'
                stats['below_optimum']+=1
    universe=list(product((1,-1),(2,-2),(3,-3)))
    for i in range(256):
        one(3,[c for j,c in enumerate(universe) if i>>j&1])
    for i in range(2400):
        n=rng.randint(3,8)
        f=[tuple(x*rng.choice((-1,1)) for x in rng.sample(range(1,n+1),rng.choice((1,2,2,3,3,3)) if i%2 else 3))
           for _ in range(rng.randrange(1,5*n+1))]
        one(n,f)
    for n,f in ((1,[]),(1,[()]),(2,[(1,2),(-1,-2)]),(3,[(1,2,3),(-1,-2,-3)])):
        one(n,f)
    (out/'tiny.json').write_text(json.dumps(dict(stats),sort_keys=True,indent=2)+'\n')
    print(stats,flush=True)


def earlier(out):
    rows=[]
    for tag,b,h,yes,seed in early():
        n,f=scrambled(*grid(b,lambda *_:h),seed)
        a=record(n,f,yes,width=True)
        assert a['optimum']<=max(abs(t) for c in h for t in c)
        rows.append(dict(case=tag,b=b,seed=seed,**a))
    table(out/'prior.csv',rows)
    print('prior',Counter(a['status'] for a in rows),flush=True)


def growth(out):
    rows=[]
    for b,yes,seed,(n,f) in ladder():
        for cache in (False,True):
            a=record(n,f,yes,caching=cache)
            assert a['blocks']==4*b*b and a['largest']==7
            assert a['queries']==4*b*b and a['fresh']==(1 if cache else 4*b*b)
            assert a['contracted']==240*b*b
            if not yes:
                assert a['local_trials']==128*a['fresh']
            rows.append(dict(case=f'grid-{b}-{yes}-{seed}',b=b,seed=seed,cache=int(cache),**a))
            print(b,yes,seed,cache,a['local_trials'],a['hits'],flush=True)
    table(out/'growth.csv',rows)


def mixed(out):
    bad,good=pair()
    assert [sum(satisfied(h,x) for x in product((0,1),repeat=7)) for h in (bad,good)]==[0,3]
    assert len(bad)==len(good)==30 and fingerprint(7,bad)==fingerprint(7,good)
    assert Counter(t for c in bad for t in c)==Counter(t for c in good for t in c)
    assert Counter(tuple(sorted(map(abs,c))) for c in bad)==Counter(tuple(sorted(map(abs,c))) for c in good)
    assert matching(7,bad,good)[0] is None
    rows=[]
    for tag,b,masks,seed in varied():
        n,f=scrambled(*patch(masks,b),seed)
        yes=allowed(masks,b)
        a=record(n,f,yes)
        kinds=len({m>>i&1 for m in masks for i in range(4)})
        assert a['fresh']==kinds
        assert a['forbidden']==sum(4-m.bit_count() for m in masks)
        if kinds==2:assert a['rejected']>0
        rows.append(dict(case=tag,b=b,masks=' '.join(map(str,masks)),seed=seed,**a))
    table(out/'mixed.csv',rows)
    print('mixed',Counter(a['status'] for a in rows),flush=True)


def examples(out):
    out.mkdir(parents=True,exist_ok=True)
    for title,(n,f) in {
      'seven-no':(7,pair()[0]),'seven-yes':(7,pair()[1]),
      'cycle-no':scrambled(*patch([6,9,9,9],2),152001),
      'cycle-yes':scrambled(*patch([9,9,9,9],2),152000),
      'grid-yes':scrambled(*grid(2,lambda *_:pair()[1]),150200),
      'grid-no':scrambled(*grid(2,lambda *_:pair()[0]),150200),
      'outside':(9,list(combinations(range(1,10),3)))
       }.items():
        (out/(title+'.cnf')).write_bytes(dimacs(n,f))
        if title=='cycle-no':
            log=[]
            a=solve(n,f,trace=log)
            (out/'cycle-no.json').write_text(json.dumps(dict(result=a,steps=log),indent=2)+'\n')


if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions')
    modes={'tiny':tiny,'prior':earlier,'mixed':mixed,'growth':growth}
    cli=argparse.ArgumentParser()
    cli.add_argument('--out',type=Path,default=ROOT/'rerun')
    cli.add_argument('--examples',type=Path,help='Also write sample files to this directory')
    cli.add_argument('--only',choices=list(modes))
    a=cli.parse_args()
    a.out.mkdir(exist_ok=True,parents=True)
    if a.examples:examples(a.examples)
    for label,fn in modes.items():
        if a.only is None or label==a.only:
            fn(a.out)
