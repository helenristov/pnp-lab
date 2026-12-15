"""A local quadratic consequence of two not-all-equal clauses. One round only."""
from itertools import product,permutations
from collections import defaultdict,Counter
from pathlib import Path
import csv
from archive import cases
from rings import ring,scramble


def q(x,y,z):
    return (1^x^y)&(1^y^z)


def check(out):
    with (out/'identity.csv').open('w',newline='') as dst:
        wr=csv.writer(dst,lineterminator='\n')
        wr.writerow(('u','a','b','c','A','B','left','right'))
        for u,a,b,c in product((0,1),repeat=4):
            A=q(u,a,b)
            B=q(1^u,b,c)
            left=q(a,b,c)
            right=((1^b^c)&A)^((1^a^b)&B)
            assert left==int(a==b==c)==right
            wr.writerow((u,a,b,c,A,B,left,right))
        assert all(q(*row)==int(len(set(row))==1) for row in product((0,1),repeat=3))


def pair_step(f):
    # Both orientations of each complementary clause pair.
    orig={tuple(sorted(c)) for c in f}
    both={c for c in orig if len(c)==3 and tuple(sorted(-v for v in c)) in orig}
    index=defaultdict(set)
    for c in both:
        for x,b,a in permutations(c):
            index[x,b].add(a)
    new=set()
    for (u,b),left in index.items():
        if u<0:continue
        for a,c in product(left,index.get((-u,b),())):
            if abs(a)==abs(c):continue
            pos=tuple(sorted((a,b,c)))
            neg=tuple(sorted((-a,-b,-c)))
            if pos not in both:new.add(min(pos,neg))
    return len(both)//2,new


def run(out,repo):
    check(out)
    totals=Counter()
    with (out/'algebra.csv').open('w',newline='') as dst:
        wr=csv.writer(dst,lineterminator='\n')
        wr.writerow(('case','family','initial_pairs','new_pairs'))
        for name,fam,n,f,_ in cases(repo):
            old,extra=pair_step(f)
            totals[fam,'entries']+=1
            totals[fam,'matched']+=bool(old)
            totals[fam,'extra']+=bool(extra)
            totals[fam,'new pairs']+=len(extra)
            wr.writerow((name,fam,old,len(extra)))
    print('Quadratic rule',totals)
    with (out/'algebra_rings.csv').open('w',newline='') as dst:
        wr=csv.writer(dst,lineterminator='\n')
        wr.writerow(('L','t','initial_pairs','all_new_pairs','internal_cell_pairs'))
        for L,t in ((7,3),(7,4),(7,8),(7,16),(7,32)):
            n,f=ring(L,t)
            old,extra=pair_step(f)
            cells={(-j-2,-j-1,-j) for j in range(1,n+1,3)}
            assert cells<=extra
            wr.writerow((L,t,old,len(extra),len(cells)))


if __name__=='__main__':
    import argparse
    if not __debug__:raise SystemExit('Enable assertions')
    p=argparse.ArgumentParser()
    p.add_argument('--repo',type=Path,default=Path(__file__).resolve().parents[2])
    p.add_argument('--out',type=Path,default=Path('rerun'))
    a=p.parse_args()
    a.out.mkdir(exist_ok=True,parents=True)
    run(a.out,a.repo)
