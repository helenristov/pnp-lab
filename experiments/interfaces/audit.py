"""Scalar truth-table tests, closure census, one-cell moves and key witnesses."""
from itertools import combinations,product,permutations
from copy import deepcopy
from collections import Counter
from random import Random
from pathlib import Path
import csv,json
from cnf import read,satisfies
from solver import solve,expand
from check_table import verify
from rings import ring,arrow,tags
from rigid import proof


def census(out):
    count=Counter()
    with (out/'relations.csv').open('w',newline='') as dest:
        tab=csv.writer(dest,lineterminator='\n')
        tab.writerow(('mask','values','binary_closure','affine_closure','signed_meet','orientations'))
        for m in range(256):
            R={x for x in range(8) if m>>x&1}
            maj=all(((x&y)|(x&z)|(y&z)) in R for x,y,z in product(R,repeat=3))
            aff=all((x^y^z) in R for x,y,z in product(R,repeat=3))
            meet=[j for j in range(8) if all((((x^j)&(y^j))^j) in R for x,y in product(R,repeat=2))]
            # Test the strongest binary relaxation, allowing unit and empty clauses.
            hull={x for x in range(8) if all(any((x&j)==(y&j) for y in R) for j in (3,5,6))}
            assert maj==(hull==R)
            if m==126:assert not (maj or aff or meet) and len(hull)==8
            count['binary']+=maj
            count['affine']+=aff
            count['signed_meet']+=bool(meet)
            count['outside_all']+=not (maj or aff or meet)
            tab.writerow((m,' '.join(f'{v:03b}' for v in sorted(R)),int(maj),int(aff),int(bool(meet)),' '.join(map(str,meet))))
    return dict(count)


STATES=['001','011','010','110','100','101']


def gadgets(out):
    with (out/'edges.csv').open('w',newline='') as dst:
        wr=csv.writer(dst,lineterminator='\n')
        wr.writerow(('from','to','free','equal','flip'))
        for i,j in product(range(8),repeat=2):
            x,y=f'{i:03b}',f'{j:03b}'
            expect=[x in STATES and y in (x,STATES[(STATES.index(x)+1)%6]),
                    x in STATES and x==y,x in STATES and i+j==7]
            flags=[satisfies(arrow((1,2,3),(4,5,6),mode),[0]+list(map(int,x+y)))
                   for mode in ('free','equal','flip')]
            assert flags==expect
            wr.writerow([x,y]+list(map(int,flags)))


def witness(out):
    L,t=7,4
    n,f=ring(L,t)
    keys={s*(n//3) for s in STATES}
    with (out/'witnesses.csv').open('w',newline='') as dest:
        wr=csv.writer(dest,lineterminator='\n')
        wr.writerow(('dial','key_a','key_b'))
        for x in range(n):
            j=x%3
            i=x//(3*t)
            r=next(q for q in range(6) if STATES[q][j]!=STATES[(q+1)%6][j])
            a=''.join(STATES[(r+min((p-i)%L,6))%6]*t for p in range(L))
            b=a[:x]+str(1-int(a[x]))+a[x+1:]
            for key in (a,b):
                keys.add(key)
                keys.add(''.join(str(1-int(z)) for z in key))
            wr.writerow((x+1,a,b))
    assert all(satisfies(f,[0]+list(map(int,k))) for k in keys)
    assert all(len({(k[i],k[j]) for k in keys})==4 for i,j in combinations(range(n),2))
    # Check every direct single-cell substitution, fixing everything else.
    blocks=tags(n)
    rows={frozenset(c) for c in f}
    attempts=passed=0
    for u in blocks:
        touched=[c for c in rows if any(abs(y) in u for y in c)]
        for v in blocks:
            if v==u:continue
            for w in permutations(v):
                for sig in product((1,-1),repeat=3):
                    d={a:b*s for a,b,s in zip(u,w,sig)}
                    def mapped(y):return d.get(abs(y),abs(y))*(1 if y>0 else -1)
                    attempts+=1
                    passed+=all(frozenset(map(mapped,c)) in rows for c in touched)
    assert attempts==36288 and passed==0
    return dict(dials=n,keys=len(keys),pairs=n*(n-1)//2,attempts=attempts,passed=passed)


def independent(n,f):
    for v in range(1<<n):
        if all(any(((v>>(abs(x)-1))&1)==(x>0) for x in c) for c in f):return 'SAT'
    return 'UNSAT'


def test(out,ex):
    summary={'closure':census(out),'witness':witness(out)}
    gadgets(out)
    rng=Random(1622026)
    counts=Counter()
    for test in range(2000):
        n=rng.randint(3,9)
        f=[tuple(x*rng.choice([-1,1]) for x in rng.sample(range(1,n+1),3 if test%2 else rng.randint(1,3)))
           for _ in range(rng.randint(0,6*n))]
        if test%91==0:f.append(())
        t={}
        a=solve(n,f,trace=t)
        assert a['status']==independent(n,f)
        counts[a['status']]+=1
        verify(n,f,t)
    summary['random']=dict(counts)
    for m in range(256):
        f=[tuple(-(j+1) if (i>>j)&1 else j+1 for j in range(3)) for i in range(8) if not ((m>>i)&1)]
        assert solve(3,f)['status']==('SAT' if m else 'UNSAT')
    checks=0
    for d in range(8):
        for mask in range(1<<d):
            small=[i for i in range(d) if mask>>i&1]
            for _ in range(5):
                q=rng.getrandbits(1<<len(small))
                tab=expand(q,small,list(range(d)))
                for v in range(1<<d):
                    idx=sum(((v>>x)&1)<<j for j,x in enumerate(small))
                    assert ((tab>>v)&1)==((q>>idx)&1)
                    checks+=1
    summary['table_entries']=checks
    bad=0
    for name in ['free','twist','equal']:
        n,f=read(ex/(name+'.cnf'))
        t=json.loads((ex/(name+'.json')).read_text())
        verify(n,f,t)
        for what in ('map','table','decision'):
            z=deepcopy(t)
            if what=='map':z['rho'][0]=0
            elif what=='table':z['steps'][0]['table']=hex(int(z['steps'][0]['table'],16)^1)
            else:z['status']='SAT' if z['status']=='UNSAT' else 'UNSAT'
            try:verify(n,f,z)
            except AssertionError:bad+=1
            else:raise RuntimeError('accepted corrupted trace')
    assert bad==9
    summary['corruptions_rejected']=bad
    (out/'checks.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(summary,flush=True)


if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions')
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,default=Path('rerun'))
    a=p.parse_args()
    a.out.mkdir(exist_ok=True,parents=True)
    test(a.out,Path(__file__).resolve().parent/'examples')
