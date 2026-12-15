"""Cross-check solver traces, including damage to the stored evidence."""
from pathlib import Path
from copy import deepcopy
from random import Random
from collections import Counter
import argparse,json
from fold import solve
from check_trace import check
from fixtures import scrambled,patch,varied,grid,early,pair
from cnf import read

def audit(out):
    stats=Counter()
    def one(n,f,cap=None):
        log=[]
        a=solve(n,f,trace=log,cap=cap)
        bundle=dict(result=a,steps=log)
        verdict=check(n,f,bundle)
        stats[verdict]+=1
    for _,b,masks,seed in varied():
        one(*scrambled(*patch(masks,b),seed))
    for _,b,h,_,seed in early():
        one(*scrambled(*grid(b,lambda *_:h),seed))
    for h in pair():
        one(*scrambled(*grid(4,lambda *_:h),150400))
    rng=Random(1507)
    for _ in range(500):
        n=rng.randint(3,8)
        f=[tuple(i*rng.choice((1,-1)) for i in rng.sample(range(1,n+1),rng.randint(1,3)))
           for j in range(rng.randint(0,4*n))]
        one(n,f,n)
    folder=Path(__file__).resolve().parent/'examples'
    n,f=read(folder/'cycle-no.cnf')
    bundle=json.loads((folder/'cycle-no.json').read_text())
    assert check(n,f,bundle)=='UNSAT'
    for damage in ('map','residual','omitted','clause','key','outcome'):
        copy=deepcopy(bundle)
        rows=copy['steps']
        reuse=next(t for r in rows[:-1] for t in r['table'] if t['action'][0]=='reuse')
        if damage=='map':reuse['action'][2][0]=0
        if damage=='residual':rows[-1]['residual'].pop()
        if damage=='omitted':rows[0]['table'].pop()
        if damage=='clause':rows[0]['clauses'].pop()
        if damage=='key':reuse['local_key']=None if reuse['local_key'] else [0]*7
        if damage=='outcome':copy['result']['status']='SAT'
        try:
            check(n,f,copy)
        except AssertionError:
            stats['tamper_rejected']+=1
        else:
            raise AssertionError(damage)
    print(stats,flush=True)
    (out/'traces.json').write_text(json.dumps(dict(stats),sort_keys=True,indent=2)+'\n')


if __name__=='__main__':
    if not __debug__:raise SystemExit('Use assertions')
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,default=Path('rerun'))
    out=p.parse_args().out
    out.mkdir(exist_ok=True,parents=True)
    audit(out)
