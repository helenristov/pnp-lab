"""Run the structured cases against the bounded methods and a complete search."""
import argparse,json,shutil,subprocess,sys
from tempfile import TemporaryDirectory
from pathlib import Path
from itertools import product
from study import start,extend
from keep_keys import keep
from conditional import examples,next_step
from grids import make,all_keys,literal_bits,bit,true
from audit_masks import large,large_keys
from trigger import repair
from flips import find

def run(label,f,n):
    from kernel import Kernel
    from probe import resume
    from instances import residual,check_key
    from exact import cubes,num
    case=dict(n=n,id=label,group='grid',prefix=[],rows=f)
    old=keep(case)
    direct=resume(case,'direct',n)
    assert direct['status']=='SAT' and check_key(direct['key'],f)
    guarded=next_step(Kernel(f))
    triggered=repair(Kernel(f))
    cur=case
    trace=[]
    while True:
        remaining=residual(cur)
        step,stats=find(Kernel(remaining))
        if not step:
            trace.append(dict(stats=stats,step=None))
            status='UNKNOWN'
            key=None
            break
        t,g,m=step
        cur=dict(cur,prefix=cur['prefix']+[[t]])
        run=resume(cur,'repair',2)
        trace.append(dict(stats=stats,step=[t,g,[literal_bits(x,n) for x in m]],after=run))
        if run['status']!='UNKNOWN':
            status=run['status']
            key=run['key']
            assert status=='SAT' and check_key(key,f)
            break
        cur=extend(cur,run['trace'])
    # Only now enumerate all keys and check each transformation separately.
    keys=large_keys() if n==27 else all_keys(f,n)
    assert num(cubes(f),n)==len(keys)
    active=keys.copy()
    for rec in trace:
        if rec['step'] is None:break
        t,g,flips=rec['step']
        out=set()
        for x in active:
            m=sum(bit(v) for v in flips[int(bool(g and true(x,g)))])
            y=x if true(x,t) else x^m
            assert y in active and true(y,t)
            out.add(y)
        assert out=={x for x in active if true(x,t)}
        rec.update(before=len(active),survive=len(out))
        extra=[v for _,_,w in rec['after']['trace'] for v in w]
        active={x for x in out if all(true(x,v) for v in extra)}
        assert active
    if n in (18,27):
        assert all(old[k]=='UNKNOWN' for k in ('status','paired','original'))
        assert not guarded[0] and not triggered[0]
    if n==27:assert status=='UNKNOWN' and not trace[0]['stats']['first_hit']
    if label=='challenge':
        assert trace[0]['step']==[1,4,[[1,3,5,6,7,8],[1,2,7,8]]]
        assert trace[0]['survive']==60 and not trace[0]['stats']['first_hit']
    return dict(case=label,n=n,m=len(f),keys=len(keys),keep=old,direct=direct,
                guarded=guarded,triggered=triggered,flips=trace,status=status,key=key)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--repo',type=Path,required=True)
    ap.add_argument('--out',type=Path,default=Path('rerun'))
    ap.add_argument('--native',action='store_true')
    a=ap.parse_args()
    if not __debug__:ap.error('Use assertions.')
    src=a.repo.resolve()/'experiments'/'proof-gaps'
    a.out.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory() as d:
        tmp=Path(d)
        for name in ['instances.py','kernel.py','probe.py','reference.py','exact.py','pair_search.py']:
            shutil.copyfile(src/name,tmp/name)
        if a.native:
            if not sys.platform.startswith('linux'):ap.error('Use Linux/WSL for --native.')
            subprocess.run(['c++','-std=c++17','-O3','-fPIC','-shared',str(src/'fast.cpp'),'-o',str(tmp/'fast.so')],check=True)
        start(tmp)
        cases=[('five',examples()['five'],5),('even_odd',examples()['even_odd'],5),
               ('control',make(False),18),('challenge',make(True),18),('barrier',large(),27)]
        results=[]
        for name,f,n in cases:
            (a.out/(name+'.cnf')).write_text('p cnf %d %d\n'%(n,len(f))+''.join(' '.join(map(str,c))+' 0\n' for c in f))
            row=run(name,f,n)
            print(name,len(f),row['keys'],row['status'],row['key'],row['direct']['key'],flush=True)
            results.append(row)
        (a.out/'structured.json').write_text(json.dumps(results,indent=2,sort_keys=True)+'\n')
