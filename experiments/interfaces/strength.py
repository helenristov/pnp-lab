"""An exact half-size obstruction. Test autarky discovery and residual rigidity."""
from itertools import combinations,product
from random import Random
from pathlib import Path
from collections import Counter
import csv,json
from archive import cases
from partial import find
from bounds import lower,check,graph
from rigid import proof
from verify_rigid import verify
from rings import scramble
from cnf import dimacs


def enlarge(n,f):
    out=list(f)
    for i in range(1,n+1):
        for j in range(1,n+1):
            if i==j:continue
            out.extend([(i,j,n+j),(-i,-j,n+j),(-(n+i),n+j,j)])
    return 2*n,out


def valid(f,a):
    tr=set(a)
    touched=tr|{-x for x in tr}
    return len(touched)==2*len(a) and all(not touched.intersection(c) or tr.intersection(c) for c in f)


def brute(n,f,k):
    for r in range(1,k+1):
        for row in combinations(range(1,n+1),r):
            for a in product(*[(x,-x) for x in row]):
                if valid(f,a):return r
    return 0


def checks(out):
    rng=Random(1633)
    for _ in range(300):
        n=rng.randint(3,8)
        k=rng.randint(1,min(n,4))
        f=[tuple(x*rng.choice((1,-1)) for x in rng.sample(range(1,n+1),3))
           for _ in range(rng.randint(n*2,n*6))]
        for x in range(1,n+1):
            if not any(x in map(abs,c) for c in f):
                f.append((x,*rng.sample([i for i in range(1,n+1) if i!=x],2)))
        a,_=find(f,k)
        assert bool(a)==bool(brute(n,f,k)) and (not a or valid(f,a))
    with (out/'guards.csv').open('w',newline='') as dst:
        w=csv.writer(dst,lineterminator='\n')
        w.writerow(('original_n','expected','n','m','cap','degree','minimum','tested_below','found'))
        for n in [3,4,5,6,8,12,20,32]:
            for sat in (False,True):
                src=[(1,2,3)] if sat else list(product((1,-1),(2,-2),(3,-3)))
                m,f=enlarge(n,src)
                assert valid(f,range(n+1,2*n+1))
                if n<=5:assert brute(m,f,n)==n
                m,f=scramble(m,f,16400+n)
                assert all(len(z)==m-1 for z in graph(f).values())
                cap=(8*len(dimacs(m,f))).bit_length()-1
                k=min(n-1,cap)
                a,_=find(f,k)
                assert not a
                if n<=12:
                    a,_=find(f,n)
                    assert len(a)==n and valid(f,a)
                w.writerow((n,'SAT' if sat else 'UNSAT',m,len(f),cap,m-1,n,k,len(a) or ''))


def run(out,repo):
    checks(out)
    with (out/'partial.csv').open() as src:
        todo={r['case']:r for r in csv.DictReader(src) if r['status']!='unchanged'}
    count=0
    with (out/'residuals.csv').open('w',newline='') as dst:
        tab=csv.writer(dst,lineterminator='\n')
        tab.writerow(('case','remaining','lower','cap','minor','fixed','final_variable','log'))
        for name,fam,n,f,ans in cases(repo):
            if name not in todo:continue
            a=todo.pop(name)
            for piece in json.loads(a['pieces']):
                assert 0<len(piece)<=int(a['cap']) and valid(f,piece)
                f=[c for c in f if not set(piece).intersection(c)]
            names={x:i+1 for i,x in enumerate(sorted({abs(l) for c in f for l in c}))}
            g=[[names[abs(x)]*(1 if x>0 else -1) for x in c] for c in f]
            fixed,_,log,last=proof(len(names),g,True)
            assert fixed==len(names)
            log=json.dumps(log,separators=(',',':'))
            verify(len(names),g,dict(log=log,final_variable=last,fixed=fixed))
            lb,path=max((lower(g,s) for s in range(3)),key=lambda z:z[0])
            assert check(g,path)==lb>int(a['cap'])
            tab.writerow((name,len(names),lb,a['cap'],' '.join('%d>%d'%p for p in path),fixed,last,log))
            count+=1
    assert count==245 and not todo
    print('Residual obstructions checked',count,flush=True)


if __name__=='__main__':
    import argparse
    if not __debug__:raise SystemExit('Enable assertions')
    p=argparse.ArgumentParser()
    p.add_argument('--repo',type=Path,default=Path(__file__).resolve().parents[2])
    p.add_argument('--out',type=Path,default=Path('rerun'))
    a=p.parse_args()
    run(a.out,a.repo)
