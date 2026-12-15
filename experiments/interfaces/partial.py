"""Find partial assignments satisfying every clause touched. Variable budget k."""
from collections import Counter
from archive import cases
from bounds import lower,check
from cnf import satisfies
from solver import solve
from pathlib import Path
from rings import scramble,pad,ring
import csv,json


def find(f,k):
    occurrence=Counter()
    masks=[]
    for j,c in enumerate(f):
        for a in c:occurrence[a]|=1<<j
        masks.append(sum(1<<abs(x) for x in c))
    calls=0
    chosen=[]
    def branch(x,used,sat,pending):
        nonlocal calls
        calls+=1
        chosen.append(x)
        used|=1<<abs(x)
        sat|=occurrence[x]
        pending=(pending|occurrence[-x])&~sat
        if not pending:return True
        remaining=k-len(chosen)
        if remaining>0:
            # Disjoint groups of unassigned variables give a lower bound
            # on the number of further dials needed to cover pending clauses.
            spent=0
            scan=pending
            row=(pending&-pending).bit_length()-1
            while scan:
                b=scan&-scan
                i=b.bit_length()-1
                scan-=b
                a=masks[i]&~used
                if not a:break
                if a&(a-1)==0:row=i
                if not a&spent:
                    remaining-=1
                    if remaining<0:break
                    spent|=a
            else:
                for y in f[row]:
                    if not used>>abs(y)&1 and branch(y,used,sat,pending):return True
        chosen.pop()
        return False
    if k>0:
        for x in sorted({abs(a) for a in occurrence}):
            for lit in (x,-x):
                if branch(lit,0,0,0):return chosen,calls
    return [],calls


def peel(f,k):
    f=list(f)
    removed=[]
    calls=0
    while True:
        assignment,count=find(f,k)
        calls+=count
        if not assignment:return f,removed,calls
        pos=set(assignment)
        touched=pos|{-x for x in pos}
        assert len(touched)==2*len(assignment) and len(assignment)<=k
        assert all(not touched.intersection(c) or pos.intersection(c) for c in f)
        new=[c for c in f if not touched.intersection(c)]
        assert len(new)<len(f)
        f=new
        removed.append(assignment)


def run(out,repo):
    with (out/'classification.csv').open() as src:
        todo={r['case']:int(r['cap']) for r in csv.DictReader(src) if r['verdict']=='proved above cap'}
    counts=Counter()
    with (out/'partial.csv').open('w',newline='') as dst:
        wr=csv.writer(dst,lineterminator='\n')
        wr.writerow(('case','family','expected','cap','calls','pieces','removed','clauses_left','lower','status','key'))
        for name,fam,n,f,label in cases(repo):
            if name not in todo:continue
            k=todo[name]
            rest,seq,num=peel(f,k)
            lb=''
            key=''
            status='unchanged'
            if seq:
                a=solve(n,rest,cap=k,raw=True)
                status=a['status']
                if status=='OUTSIDE':
                    lb,path=max((lower(rest,s) for s in range(3)),key=lambda z:z[0])
                    if lb>k:
                        assert check(rest,path)==lb
                        status='proved above cap'
                else:
                    assert status==label
                    if status=='SAT':
                        bits=[0]+list(map(int,a['key']))
                        for t in seq:
                            for x in t:bits[abs(x)]=int(x>0)
                        assert satisfies(f,bits)
                        key=''.join(map(str,bits[1:]))
            counts[fam,status]+=1
            wr.writerow((name,fam,label,k,num,json.dumps(seq,separators=(',',':')),len(f)-len(rest),len(rest),lb,status,key))
    print('Partial assignments',counts,flush=True)
    for mode in ('free','twist'):
        n,f=scramble(*pad(*ring(7,4,mode=mode)),seed=16200)
        rest,seq,_=peel(f,2)
        assert len(seq)==1 and len(seq[0])==2 and len(rest)==(1008 if mode=='free' else 1512)


if __name__=='__main__':
    import argparse
    if not __debug__:raise SystemExit('Enable assertions')
    p=argparse.ArgumentParser()
    p.add_argument('--repo',type=Path,default=Path(__file__).resolve().parents[2])
    p.add_argument('--out',type=Path,default=Path('rerun'))
    a=p.parse_args()
    run(a.out,a.repo)
