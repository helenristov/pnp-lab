"""Run three complete paired, randomized passes. Linux, Python 3.12."""
import os, sys, time, random, csv, argparse, platform, json, subprocess, gc
from pathlib import Path
import multiprocessing as mp
from collections import Counter
import pysat
from pysat.solvers import Solver
import satlib, locklab

METHODS=('baseline','improved','m22','g42')
COLUMNS=['id','n','expected','round','position','cpu_id','solver','answer','cpu_ns','wall_ns','key','verified_sat'] + locklab.FIELDS + ['conflicts','decisions','propagations','restarts']
SEED=440732
HOME=Path(__file__).resolve().parent

def measure(method,n,f,expected):
    cpu=time.process_time_ns()
    wall=time.perf_counter_ns()
    if method in engines:
        result=engines[method].solve(n,f)
        answer=result['status']
        key=result['key']
    else:
        engine=Solver(name=method,bootstrap_with=f)
        ok=engine.solve()
        if ok is True:
            ones=set(engine.get_model())
            key=''.join('1' if i in ones else '0' for i in range(1,n+1))
            answer='SAT'
        elif ok is False:
            key=None
            answer='UNSAT'
        else: raise RuntimeError('Unresolved solve')
    wall=time.perf_counter_ns()-wall
    cpu=time.process_time_ns()-cpu
    if method in engines: work=result['work']
    else:
        work=engine.accum_stats()
        engine.delete()
    if answer!=expected: raise RuntimeError(f'Unexpected answer {method} {answer} expected {expected}')
    if key is not None:
        if len(key)!=n or set(key)-set('01'): raise RuntimeError('Invalid model encoding')
        literals={i if sign=='1' else -i for i,sign in enumerate(key,1)}
        if any(literals.isdisjoint(c) for c in f): raise RuntimeError('False witness')
    elif answer!='UNSAT': raise RuntimeError('Missing model')
    return dict(solver=method,answer=answer,cpu_ns=cpu,wall_ns=wall,key=key,
                verified_sat=1 if key else '',**work)

def init(queue):
    global core
    core=queue.get()
    os.sched_setaffinity(0,{core})
    for m in METHODS:
        measure(m,256,[(1,-128,256),(-1,128,-256),(256,)],'SAT')

def block(job):
    case,rep,order=job
    n,f,expected=cases[case]
    results=[]
    for position,m in enumerate(order,1):
        result=measure(m,n,f,expected)
        result.update(id=case,n=n,expected=expected,round=rep,position=position,cpu_id=core)
        results.append(result)
    return results

def main():
    global cases,engines
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--archives',type=Path,default=HOME/'archives')
    p.add_argument('--out',type=Path,default=HOME/'rerun')
    p.add_argument('--workers',type=int,default=9)
    p.add_argument('--rounds',type=int,default=3)
    p.add_argument('--smoke',action='store_true',help='Only first SAT and UNSAT case per size')
    args=p.parse_args()
    cpus=sorted(os.sched_getaffinity(0))[:args.workers]
    if not cpus or args.workers<1 or args.rounds<1: p.error('Positive workers and rounds required')
    out=args.out
    out.mkdir(exist_ok=True,parents=True)
    if (out/'timings.csv').exists(): raise SystemExit('Choose a fresh output folder')
    cases=satlib.load(args.archives,out)
    engines={m:locklab.Solver(m) for m in METHODS[:2]}
    for m in METHODS: measure(m,256,[(1,2,256),(256,)],'SAT')
    config=dict(python=sys.version,architecture=platform.machine(),pysat=pysat.__version__,seed=SEED,
                cpus=cpus,rounds=args.rounds,smoke=args.smoke,methods=METHODS,os=platform.platform(),
                cpu=next((s.split(':')[-1].strip() for s in Path('/proc/cpuinfo').read_text().splitlines() if 'model name' in s),'unknown'),
                compiler=subprocess.check_output([os.environ.get('CXX','c++'),'--version'],text=True).splitlines()[0],
                time_limit_s=None,source_sha256={p:satlib.digest((HOME/p).read_bytes()) for p in ('locklab.py','locklab.cpp','bits.hpp','satlib.py','sources.sha256','run.py')})
    (out/'system.json').write_text(json.dumps(config,indent=2)+'\n')
    print(json.dumps(config),flush=True)
    rng=random.Random(SEED)
    schedule=[]
    for rep in range(1,args.rounds+1):
        ids=sorted(k for k in cases if not args.smoke or k.endswith('-001'))
        rng.shuffle(ids)
        for ident in ids: schedule.append((ident,rep,rng.sample(METHODS,len(METHODS))))
    ctx=mp.get_context('fork')
    pins=ctx.Queue()
    for c in cpus: pins.put(c)
    gc.collect()
    gc.freeze()
    start=time.monotonic()
    with (out/'timings.csv').open('x',newline='') as fp, ctx.Pool(len(cpus),init,(pins,)) as pool:
        w=csv.DictWriter(fp,fieldnames=COLUMNS)
        w.writeheader()
        counts=Counter()
        for i,rows in enumerate(pool.imap_unordered(block,schedule,chunksize=1),1):
            w.writerows(rows); fp.flush()
            counts[rows[0]['n']]+=1
            if i%50==0 or i==len(schedule):
                print(f'{i}/{len(schedule)} blocks in {time.monotonic()-start:.1f}s {dict(counts)}',flush=True)
    print('Complete',flush=True)

if __name__=='__main__': main()
