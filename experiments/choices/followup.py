"""Search the rank budget exactly on the remaining 58 structured cases.
The C++ routine chooses vectors only. Python verifies and solves each cover.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse,csv,gzip,json,subprocess,sys
from random import Random
from collections import Counter
from choices import affine,xor_rows,solve
from study import table,budget
from packing import verify

ROOT=Path(__file__).resolve().parent


def request(p,n,ts,v,cap):
    assert 1<=n<=63
    data=[n,len(ts),cap,*v[1:]]
    for e in ts:
        data.extend(e)
    p.stdin.write(' '.join(map(str,data))+'\n')
    p.stdin.flush()
    nodes,m,*chosen=map(int,p.stdout.readline().split())
    assert (m==-1 and not chosen) or len(chosen)==m<=cap
    return nodes,None if m<0 else chosen


def small(p):
    rng=Random(78123)
    tests=0
    for _ in range(300):
        n=rng.randrange(3,10)
        v=[0]+[rng.randrange(1<<rng.randrange(1,n+1)) for _ in range(n)]
        ts=[tuple(rng.sample(range(1,n+1),3)) for _ in range(rng.randrange(1,15))]
        from choices import rank,exact
        optimum=exact(ts,v,n)
        for cap in {optimum,max(0,optimum-1)}:
            _,sel=request(p,n,ts,v,cap)
            assert (sel is not None)==(optimum<=cap)
            if sel is not None:
                basis=[v[i] for i in sel]
                assert rank(basis)==optimum and all(any(rank(basis+[v[j]])==optimum for j in e) for e in ts)
            tests+=1
    print("Threshold cross-checks",tests,flush=True)


def run(repo,out,p,folder):
    small(p)
    verify(repo,folder/'packings.csv')
    with (folder/'archive.csv').open(newline='') as t:
        rows={r['case']:r for r in csv.DictReader(t) if r['family'] in ('Parity','Mixed') and r['status']=='OUTSIDE'}
    records=[]
    with gzip.open(repo/'benchmarks/data/inputs.jsonl.gz','rt') as f:
        for name,group,n,cnf in map(json.loads,f):
            if name not in rows:
                continue
            cap=budget(n,cnf)
            v=affine(n,xor_rows(cnf))[0]
            ts=sorted({tuple(sorted(map(abs,c))) for c in cnf if len(c)==3})
            nodes,sel=request(p,n,ts,v,cap)
            ans=solve(n,cnf,cap,selected=sel)
            assert (ans['status']=='OUTSIDE')==(sel is None)
            assert ans['status'] in ('OUTSIDE',rows[name]['expected'])
            records.append(dict(case=name,family=group,nodes=nodes,
                            selected=' '.join(map(str,sel or [])),expected=rows[name]['expected'],**ans))
            print(name,nodes,ans['status'],ans['attempts'],flush=True)
    assert len(records)==len(rows)==58
    table(out/'followup.csv',records)
    print(Counter((r['family'],r['status']) for r in records))


if __name__=='__main__':
    if not __debug__: sys.exit('Use assertions')
    a=argparse.ArgumentParser()
    a.add_argument('--repo',type=Path,required=True)
    a.add_argument('--out',type=Path,default=ROOT/'rerun')
    a.add_argument('--data',type=Path,default=ROOT/'data')
    arg=a.parse_args()
    arg.out.mkdir(exist_ok=True,parents=True)
    with TemporaryDirectory() as d:
        tmp=Path(d)/'threshold'
        subprocess.run(['c++','-O3','-std=c++17',ROOT/'rank.cpp','-o',tmp],check=True)
        with subprocess.Popen([tmp],text=True,stdin=subprocess.PIPE,stdout=subprocess.PIPE) as p:
            try:
                run(arg.repo,arg.out,p,arg.data)
            finally:
                p.stdin.close()
            assert p.wait()==0
