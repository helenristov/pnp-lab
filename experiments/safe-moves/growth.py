"""New inputs generated independently of the archive. Fixed density, no filtering."""
import importlib.util,csv
from random import Random
from statistics import median
from collections import Counter
from engine import ROOT,REF,Path,sha256,generate,dimacs,compile_tool,save,write_records
from verify import finish
from cnf import satisfies


def stock():
    base=REF/'benchmarks/unified'
    for s,h in [('locklab.cpp','c6eea0fc3e2159e989cbefd6258c74bf14f62bff61553117bdf9d14655f3179b'),
                ('locklab.py','cbe054849f9c222546c5282cd7bf9152d47986b2cc22b5663cf035d19668683a')]:
        assert sha256((base/s).read_bytes()).hexdigest()==h
    spec=importlib.util.spec_from_file_location('baseline17',base/'locklab.py')
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.Solver()


def series():
    for n in [32,50,64,80,96,112,128]:
        for i in range(40):
            seed=17000000+n*100+i
            rng=Random(seed)
            # Each clause has three distinct indices. Clauses are sampled with replacement.
            f=[tuple(v*rng.choice((1,-1)) for v in rng.sample(range(1,n+1),3))
               for _ in range((426*n+50)//100)]
            yield seed,n,f


def run(exe,out,jobs):
    u=stock()
    items=list(series())
    logs=generate(exe,[(n,f) for _,n,f in items],4,jobs)
    write_records(out/'growth.jsonl.gz',logs)
    rows=[]
    for (seed,n,f),rec in zip(items,logs,strict=True):
        a=finish(n,f,rec,True,scalar=True)
        b=u.solve(n,f)
        if b['key']:assert satisfies(f,[0]+list(map(int,b['key'])))
        assert a['answer'] in ('OPEN',b['status'])
        rows.append(dict(seed=seed,sha256=sha256(dimacs(n,f)).hexdigest(),unified=b['status'],
                         splits=b['work']['splits'],unified_key=b['key'] or '',**a))
    save(out/'growth.csv',rows)
    summary=[]
    for n in sorted({a['n'] for a in rows}):
        g=[a for a in rows if a['n']==n]
        v=dict(n=n,m=g[0]['m'],count=len(g),sat=sum(a['unified']=='SAT' for a in g),
               changed=sum(a['steps']>0 for a in g),direct=sum(a['rewrite']!='OPEN' for a in g),
               finished=sum(a['answer']!='OPEN' for a in g),sat_solved=sum(a['answer']=='SAT' for a in g),
               unsat_solved=sum(a['answer']=='UNSAT' for a in g),
               untouched=sum(a['steps']==0 for a in g),
               open_changed=sum(a['steps']>0 and a['answer']=='OPEN' for a in g),
               calls_median=median(a['propagations'] for a in g),splits_median=median(a['splits'] for a in g))
        summary.append(v)
        print(v,flush=True)
    save(out/'sizes.csv',summary)


if __name__=='__main__':
    import argparse,tempfile
    if not __debug__:raise SystemExit('enable assertions')
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,default=Path('rerun'))
    p.add_argument('--jobs',type=int,default=3)
    a=p.parse_args()
    a.out.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory() as d:run(compile_tool(Path(d)/'rewrite'),a.out,a.jobs)
