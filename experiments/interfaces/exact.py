"""Exhaustive prefix DP for a fixed width threshold. Diagnostic only."""
import csv,json
from pathlib import Path
from collections import Counter
from bounds import graph
from archive import cases
from retry import by_order
from rigid import proof
from verify_rigid import verify


def exact(f,k):
    src=graph(f)
    n=len(src)
    assert set(src)==set(range(1,n+1))
    g=[sum(1<<(x-1) for x in src[i+1]) for i in range(n)]
    dead=set()
    def search(live,g):
        if live in dead:return None
        if live.bit_count()<=k+1:return [x+1 for x in range(n) if live>>x&1]
        eligible=[x for x in range(n) if live>>x&1 and g[x].bit_count()<=k]
        for x in sorted(eligible,key=lambda i:g[i].bit_count()):
            child=live^(1<<x)
            if child in dead:continue
            h=g.copy()
            row=g[x]
            z=row
            while z:
                b=z&-z
                j=b.bit_length()-1
                h[j]=(g[j]|row)&(child^b)
                z-=b
            ans=search(child,h)
            if ans is not None:return [x+1]+ans
        dead.add(live)
        return None
    sol=search((1<<n)-1,g)
    return sol,dead


def run(out,repo):
    counts=Counter()
    with (out/'retry.csv').open() as src:
        todo={a['case']:a for a in csv.DictReader(src) if a['status']=='gap'}
    with (out/'exact.csv').open('w',newline='') as dst:
        writer=None
        for name,fam,n,f,label in cases(repo):
            if name not in todo:continue
            k=int(todo[name]['cap'])
            seq,dead=exact(f,k)
            rec=dict(case=name,family=fam,cap=k,expected=label,dead=len(dead),order='',width='',
                     fixed='',final_variable='',log='',status='',key='')
            if seq:
                w,ans,key=by_order(n,f,seq,k)
                assert ans==label
                rec.update(order=' '.join(map(str,seq)),width=w,status=ans,key=key)
            else:
                fixed,_,log,last=proof(n,f,True)
                assert fixed==n
                rec.update(fixed=fixed,final_variable=last,log=json.dumps(log,separators=(',',':')),
                           status='proved above cap')
                verify(n,f,rec)
            counts[fam,rec['status']]+=1
            if writer is None:
                writer=csv.DictWriter(dst,fieldnames=rec,lineterminator='\n')
                writer.writeheader()
            writer.writerow(rec)
            print(name,rec['status'],len(dead),flush=True)
    print(counts)


if __name__=='__main__':
    import argparse
    if not __debug__:raise SystemExit('Enable assertions')
    p=argparse.ArgumentParser()
    p.add_argument('--repo',type=Path,required=True)
    p.add_argument('--out',type=Path,default=Path('rerun'))
    a=p.parse_args()
    run(a.out,a.repo)
