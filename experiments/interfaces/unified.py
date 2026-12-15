"""Run stock Unified from a hash-checked local checkout. No source changes."""
from archive import cases,past
from solver import solve
from cnf import read,satisfies
from rings import ring,scramble
from random import Random
from pathlib import Path
from hashlib import sha256
from time import perf_counter_ns
from statistics import median
import csv,sys,importlib.util


def load(repo):
    src=repo/'benchmarks/unified'
    for fn,digest in [('locklab.cpp','c6eea0fc3e2159e989cbefd6258c74bf14f62bff61553117bdf9d14655f3179b'),
                      ('locklab.py','cbe054849f9c222546c5282cd7bf9152d47986b2cc22b5663cf035d19668683a')]:
        assert sha256((src/fn).read_bytes()).hexdigest()==digest
    spec=importlib.util.spec_from_file_location('stock',src/'locklab.py')
    mod=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.Solver()


def newer():
    for name,fam,n,f,label in past():
        if fam in ('linked','cross'):yield name,n,f,label
    for t in (3,4,6):
        for mode in ('free','twist','equal'):
            n,f=scramble(*ring(7,t,mode=mode),seed=16071)
            yield f'{mode}-{n}',n,f,'UNSAT' if mode=='twist' else 'SAT'


def run(out,repo,timing=False):
    u=load(repo)
    with (out/'unified.csv').open('w',newline='') as dst:
        wr=csv.writer(dst,lineterminator='\n')
        wr.writerow(('case','expected','status','splits','key'))
        for name,fam,n,f,label in cases(repo):
            a=u.solve(n,f)
            assert a['status']==label
            if a['key']:assert satisfies(f,[0]+list(map(int,a['key'])))
            wr.writerow((name,label,a['status'],a['work']['splits'],a['key'] or ''))
    print('Unified archive complete',flush=True)
    if not timing:return
    rng=Random(16000)
    with (out/'times.csv').open('w',newline='') as dst:
        wr=csv.writer(dst,lineterminator='\n')
        wr.writerow(('case','n','m','round','order','engine','ns','status','key','splits'))
        for name,n,f,label in newer():
            times={'unified':[],'tables':[]}
            modes=[('unified',u.solve),('tables',solve)]
            for _,fn in modes:assert fn(n,f)['status']==label
            for j in range(7):
                rng.shuffle(modes)
                for rank,(tag,fn) in enumerate(modes):
                    start=perf_counter_ns()
                    a=fn(n,f)
                    dt=perf_counter_ns()-start
                    assert a['status']==label
                    if a['key']:assert satisfies(f,[0]+list(map(int,a['key'])))
                    times[tag].append(dt)
                    wr.writerow((name,n,len(f),j+1,rank+1,tag,dt,label,a['key'] or '',a.get('work',{}).get('splits','')))
            print(name,{k:round(median(v)/1e6,3) for k,v in times.items()},flush=True)


if __name__=='__main__':
    import argparse
    if not __debug__:raise SystemExit('Enable assertions')
    p=argparse.ArgumentParser()
    p.add_argument('--repo',type=Path,required=True)
    p.add_argument('--out',type=Path,default=Path('rerun'))
    p.add_argument('--timing',action='store_true')
    a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=True)
    run(a.out,a.repo,a.timing)
