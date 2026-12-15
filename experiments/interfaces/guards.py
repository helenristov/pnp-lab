"""Discover a large guard assignment from raw clauses, without the planted labels."""
from collections import Counter,defaultdict
from itertools import combinations
from pathlib import Path
from hashlib import sha256
import csv
from strength import enlarge,valid
from cnf import dimacs
from archive import cases
from rings import scramble


def recover(m,f):
    if m<6 or m%2 or any(len(c)!=3 for c in f):return None
    n=m//2
    supports={tuple(sorted(map(abs,c))) for c in f}
    count=Counter(p for s in supports for p in combinations(s,2))
    partner={}
    for (x,y),v in count.items():
        if v!=2*(n-1):continue
        if x in partner or y in partner:return None
        partner[x]=y
        partner[y]=x
    if len(partner)!=m:return None
    single=defaultdict(list)
    for c in {tuple(sorted(c)) for c in f}:
        for i,j in combinations(range(3),2):
            if partner[abs(c[i])]==abs(c[j]):
                a=c[3-i-j]
                single[abs(a)].append(a)
    selected=[]
    for x,y in partner.items():
        if x>y:continue
        a,b=sorted((single[x],single[y]),key=len)
        if len(a)!=n-1 or len(b)!=2*(n-1) or len(set(a))!=1:return None
        selected.append(-a[0])
    if not valid(f,selected):return None
    positive=set(selected)
    keep=[c for c in f if not positive.intersection(c)]
    return sorted(selected),keep


def run(out,repo):
    total=0
    with (out/'recovered.csv').open('w',newline='') as dst:
        wr=csv.writer(dst,lineterminator='\n')
        wr.writerow(('case','family','expected','original_n','enlarged_n','enlarged_m','recovered_m','sha256','signed_assignment'))
        # A fixed stratified sample of earlier formulas, named explicitly.
        by=Counter()
        for name,fam,n,f,truth in cases(repo):
            if by[fam,truth]>=4:continue
            by[fam,truth]+=1
            m,g=enlarge(n,f)
            for seed in (16077,16078):
                _,scr=scramble(m,g,seed)
                a,h=recover(m,scr)
                # Independently reconstruct only the expected signed permutation.
                from random import Random
                rng=Random(seed)
                labels=[0]+[x*rng.choice((-1,1)) for x in rng.sample(range(1,m+1),m)]
                assert sorted(labels[n+1:])==a
                expected=sorted(tuple(sorted(labels[abs(x)]*(1 if x>0 else -1) for x in c)) for c in f)
                assert sorted(tuple(sorted(c)) for c in h)==expected
                wr.writerow((name+'-'+str(seed),fam,truth,n,m,len(scr),len(h),sha256(dimacs(m,scr)).hexdigest(),' '.join(map(str,a))))
                total+=1
    assert total==48
    print('Recognized assignments in',total,'signed encodings',flush=True)


if __name__=='__main__':
    import argparse
    if not __debug__:raise SystemExit('Enable assertions')
    p=argparse.ArgumentParser()
    p.add_argument('--repo',type=Path,default=Path(__file__).resolve().parents[2])
    p.add_argument('--out',type=Path,default=Path('rerun'))
    a=p.parse_args()
    a.out.mkdir(exist_ok=True,parents=True)
    run(a.out,a.repo)
