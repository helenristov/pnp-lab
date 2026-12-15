"""Descriptive cache ablation on selected grids. Wall times vary by host."""
from random import Random
from hashlib import sha256
from time import perf_counter_ns
from pathlib import Path
from statistics import median
import argparse,gc,platform
from fixtures import grid,scrambled,pair
from reuse import normal,brute
from cnf import dimacs,satisfies
from study import table
from fold import solve


def bigger():
    # First 60-distinct-clause unsatisfiable sample of ten seeds 150120..150129.
    rng=Random(150129)
    h=normal(tuple(j*rng.choice([1,-1]) for j in rng.sample(range(1,13),3)) for _ in range(60))
    assert len(h)==60 and brute(12,h)[0] is None
    return h


def run(out,reps):
    out.mkdir(exist_ok=True,parents=True)
    all_rows=[]
    cpu='unspecified'
    if Path('/proc/cpuinfo').exists():
        cpu=next((t.split(':',1)[1].strip() for t in Path('/proc/cpuinfo').read_text().splitlines()
                  if t.startswith('model name')),cpu)
    for b,k,yes in [(4,7,0),(4,12,0),(16,7,0),(16,7,1)]:
        h=bigger() if k==12 else pair()[yes]
        seed=150000+100*b
        n,f=scrambled(*grid(b,lambda *_:h),seed)
        name=sha256(dimacs(n,f)).hexdigest()
        times=[[],[]]
        for run in range(reps+1):
            for j,flag in enumerate((0,1) if run%2 else (1,0)):
                gc.collect()
                t=perf_counter_ns()
                a=solve(n,f,caching=flag)
                ns=perf_counter_ns()-t
                assert a['status']==('SAT' if yes else 'UNSAT')
                if yes:assert satisfies(f,[0]+list(map(int,a['key'])))
                assert a['fresh']==(1 if flag else 4*b*b)
                if not run:continue # warm both modes
                times[flag].append(ns/1e6)
                all_rows.append(dict(k=k,b=b,seed=seed,status=a['status'],n=n,m=len(f),round=run,
                              position=j+1,cache=flag,ns=ns,trials=a['local_trials'],hits=a['hits'],
                              digest=name,python=platform.python_version(),cpu=cpu))
        print(k,b,yes,'median ms (off/on)',*[round(median(t),3) for t in times],flush=True)
        table(out/'timing.csv',all_rows)


if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions')
    cli=argparse.ArgumentParser()
    cli.add_argument('--out',type=Path,default=Path('rerun'))
    cli.add_argument('--rounds',type=int,default=6)
    a=cli.parse_args()
    run(a.out,a.rounds)
