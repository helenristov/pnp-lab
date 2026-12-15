"""Deterministic construction experiment. Labels enter only the checks."""
from collections import Counter
from hashlib import sha256
import csv,json
from pathlib import Path
from archive import fold
from cnf import dimacs,satisfies
from solver import solve
from rings import ring,scramble,pad
from check_table import verify


def sweep():
    for t in (3,4,8,16,32):
        for mode in ('free','equal','twist','defect'):
            for seed in (0,16071,16072) if t<=8 else (16071,):
                yield 7,t,mode,seed
    for L in (11,23,47,97):
        for mode in ('free','twist'):
            yield L,4,mode,16073


def run(out,ex):
    totals=Counter()
    with (out/'rings.csv').open('w',newline='') as stream:
        for j,(L,t,mode,seed) in enumerate(sweep()):
            n,f=scramble(*ring(L,t,mode=mode),seed=seed)
            expected='SAT' if mode in ('free','equal') else 'UNSAT'
            trace={}
            a=solve(n,f,trace=trace)
            raw=solve(n,f,raw=True)
            old=fold.solve(n,f)
            assert n==3*L*t and len(f)==(12 if mode=='free' else 18)*L*t*(t-1)
            assert old['contracted']==0 and old['status']=='OUTSIDE'
            assert raw['first']==6*(t-1)+2
            assert raw['status'] in ('OUTSIDE',expected)
            if mode=='defect':
                assert a['route']=='image rejected' and a['status']=='OUTSIDE'
            else:
                assert a['route']=='checked' and a['status']==expected
                assert a['variables']==3*L and a['clauses']==(12 if mode=='free' else 18)*L
                assert a['width']==8
                if expected=='SAT':assert satisfies(f,[0]+list(map(int,a['key'])))
                verify(n,f,trace)
            totals[mode,a['status']]+=1
            data=dimacs(n,f)
            if L==7 and t==4 and seed==16071:
                (ex/(mode+'.cnf')).write_bytes(data)
                if trace:(ex/(mode+'.json')).write_text(json.dumps(trace,indent=2)+'\n')
            row=dict(L=L,t=t,mode=mode,seed=seed,sha256=sha256(data).hexdigest(),expected=expected,
                     note15=old['status'],raw=raw['status'],raw_first=raw['first'],raw_width=raw['width'],**a)
            if j==0:
                dest=csv.DictWriter(stream,fieldnames=row,lineterminator='\n')
                dest.writeheader()
            dest.writerow(row)
            stream.flush()
    print('Construction',totals,flush=True)
    # Add two guards. The answer cannot change.
    with (out/'padding.csv').open('w',newline='') as stream:
        for j,mode in enumerate(('free','twist')):
            n,f=scramble(*pad(*ring(7,4,mode=mode)),seed=16200)
            a=solve(n,f)
            assert {x for c in f for x in c}==set(range(-n,n+1))-{0}
            assert a['first']==n-1 and a['status']=='OUTSIDE'
            row=dict(mode=mode,expected='SAT' if mode=='free' else 'UNSAT',**a)
            if not j:
                dest=csv.DictWriter(stream,fieldnames=row,lineterminator='\n')
                dest.writeheader()
            dest.writerow(row)


if __name__=='__main__':
    import argparse
    if not __debug__:raise SystemExit('enable assertions')
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,default=Path('rerun'))
    a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=True)
    ex=a.out/'examples'
    ex.mkdir(exist_ok=True)
    run(a.out,ex)
