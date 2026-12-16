"""Matched follow-up. This reuses the new panel, not an independent test set."""
from panels import jobs,generate,independent
from screen import scores
from data import *
from method import keystring
from solve import solve
from algebra import sections
from concurrent.futures import ProcessPoolExecutor
import os
from collections import Counter

def one(case):
    _,n,_,seed=case
    F,_=generate(case)
    sc=scores(n,F)
    z=sc.copy();Random(seed+901).shuffle(z)
    selected=set(sections(n,F)[2])
    prior=[3 if t in selected else 0 for t in F]
    keys={};row=dict(seed=seed)
    for variant,params in [('permuted',dict(forced=z)),('previous',dict(forced=prior)),
              ('strict',dict(threshold=3)),('onepass',dict(seal_modes=(False,),rotations=1)),
              ('static',dict(refine=False)),('norest',dict(allow_sparse=False))]:
        x,log=solve(n,F,**params)
        assert x is None or independent(n,F,x)
        keys[variant]=keystring(x)
        row[variant]=log['route']
    return row,keys

def run(dest):
    rows=[];keys={}
    with ProcessPoolExecutor(int(os.environ.get('WORKERS',4))) as pool:
        for r,k in pool.map(one,jobs('new')):
            rows.append(r);keys[str(r['seed'])]=k
            if len(rows)%20==0:print('Ablation',len(rows),flush=True)
    writecsv(dest/'ablation.csv',rows);pack(dest/'ablation.json.gz',keys)
    for col in rows[0]:
        if col!='seed':print(col,Counter(v[col] for v in rows))
if __name__=='__main__':run(Path(sys.argv[1]))
