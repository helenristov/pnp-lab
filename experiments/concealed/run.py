"""Produce data and replay independently. See README for parameters."""
import os,sys,subprocess as sp,json,gzip,csv,tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from hashlib import sha256
import numpy as np
from build import build
from construct import sample,digest,fingerprint
from discover import solve
from audit import verify,proofs
HOME=Path(__file__).resolve().parent

def tasks():
    for h in [1,2]:
        for seed in (range(20261215,20261220) if h==1 else range(20261215,20261218)):
            for mode in ('free','shift','equal','opposite','conflict'):
                yield 'dense',h,seed,mode
    for t in (2,4,8,16,32):
        for mode in ('free','shift','opposite','conflict','wide'):
            if mode=='shift' and t==2:continue
            yield 'network',t,20000000+t,mode

def name(t):
    return '-'.join(map(str,t))

def run(args):
    t,binpath,output=args
    fam,s,seed,mode=t
    ident=name(t)
    dst=output/'proofs'/(ident+'.json.gz')
    n,f,labels=sample(*t)
    fp,signs=fingerprint(n,f)
    info,ev,m=solve(n,f,binpath/'local')
    assert info['result']!='OPEN',(ident,info)
    encoded=dict(mapping=m.tolist() if info['result']=='SAT' else [],events=ev)
    del ev
    data=json.dumps(encoded,separators=(',',':')).encode()
    dst.write_bytes(gzip.compress(data,compresslevel=5,mtime=0))
    del data,encoded
    result,count,sizes=verify(n,f,proofs(dst),binpath/'check')
    assert (result,count)==(info['result'],info['keys'])
    if fam=='dense':r=(s+1 if mode in ('free','shift') else s)
    else:r=2*s if mode=='wide' else s.bit_length()
    assert count==(0 if mode=='conflict' else 1<<r)
    if count:
        assert len(sizes)==r
    # Hash the canonical grouping separately with and without its signs.
    rec=dict(id=ident,family=fam,size=s,seed=seed,mode=mode,n=n,clauses=len(f),each_sign=signs,
             **info,sizes=' '.join(map(str,sizes)),checked='yes',sha256=digest(f),
             summary_sha256=fp,partition=digest(np.abs(m)) if count else '',
             signed_partition=digest(m) if count else '')
    print(ident,result,count,info['groups'],info['nodes'],flush=True)
    return rec

def checkrows(rows):
    groups={}
    for r in rows:groups.setdefault((r['family'],r['size'],r['seed']),{})[r['mode']]=r
    for (fam,t,seed),g in groups.items():
        assert len(set(x['summary_sha256'] for x in g.values()))==1
        assert len(set(x['sha256'] for x in g.values()))==len(g)
        base='free' if fam=='network' else 'equal'
        assert g[base]['partition']==g['opposite']['partition']
        assert g[base]['signed_partition']!=g['opposite']['signed_partition']
        if 'shift' in g:assert g['shift']['partition']!=g['free']['partition']
    return len(groups)

def save(out,rows):
    with out.open('w',newline='') as fp:
        w=csv.DictWriter(fp,fieldnames=rows[0],lineterminator='\n')
        w.writeheader();w.writerows(rows)

def do(binpath,out,workers,ts=None):
    (out/'proofs').mkdir(exist_ok=True,parents=True)
    with ProcessPoolExecutor(workers) as pool:
        rows=list(pool.map(run,[(t,binpath,out) for t in (list(tasks()) if ts is None else ts)]))
    save(out/'runs.csv',rows)
    print('Complete',len(rows),checkrows(rows),flush=True)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    dest=Path(sys.argv[1]);dest.mkdir(parents=True,exist_ok=False)
    with tempfile.TemporaryDirectory() as td:
        do(build(td),dest,int(sys.argv[2]) if len(sys.argv)>2 else 2)
