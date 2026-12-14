"""Stop a Note 07 refutation as soon as a P2 call covers all remaining clauses.
Do not use proof labels, saved answers, or full truth tables to make a decision.
"""
import argparse, json, csv, shutil, subprocess, sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from study import start, extend

def keep(c):
    import probe
    from kernel import Kernel
    from instances import check_key,uid
    from pair_search import try_pairs
    before=probe.resume(c,'repair',2)
    direct=probe.resume(c,'direct',c['n'])
    paired=try_pairs(extend(c,before['trace'])) if before['status']=='UNKNOWN' else None
    baseline=before['calls']+(paired['trials'] if paired else 0)
    old_simplify=probe.simplify
    fixed={t for block in c['prefix'] for t in block}
    calls=0
    class Found(Exception):
        pass
    class Capture(Kernel):
        def call(self,a=(),need_block=True):
            nonlocal calls
            calls+=1
            # Force access to the block, including inside refute().
            v,w=super().call(a,True)
            if v==0:
                chosen=fixed|w
                assert all(-z not in chosen for z in chosen)
                key=''.join('1' if i in chosen else '0' for i in range(1,c['n']+1))
                assert check_key(key,c['rows'])
                raise Found(dict(key=key,source='regular' if need_block else 'refutation',
                                 assumptions=list(a),fixed=sorted(fixed,key=abs),
                                 closure=sorted(w,key=abs)))
            return v,w
    def mark(f,w):
        fixed.update(w)
        return old_simplify(f,w)
    probe.Kernel,probe.simplify=Capture,mark
    try:
        old=probe.resume(c,'repair',2)
        item=dict(key=old['key'],source='end',assumptions=[],fixed=sorted(fixed,key=abs),closure=[])
        status=old['status']
    except Found as found:
        item=found.args[0]
        status='SAT'
    finally:
        probe.Kernel,probe.simplify=Kernel,old_simplify
    assert calls<=before['calls']
    if status!="UNKNOWN": assert status==direct["status"]
    if status=='SAT':
        assert check_key(item['key'],c['rows'])
    else:
        assert before["status"]==status and status in ("UNSAT","UNKNOWN")
    return dict(case=uid(c),truth=direct["status"],paired=paired["status"] if paired else before["status"],original=before['status'],status=status,calls=calls,old_calls=before['calls'],
                with_pair_calls=baseline,direct_calls=direct['calls'],**item)

def run(cases,out,workers,tmp,label='captured'):
    with ProcessPoolExecutor(workers,initializer=start,initargs=(tmp,)) as pool:
        rows=list(pool.map(keep,cases))
    with (out/(label+'.jsonl')).open('w') as fp:
        for r in rows:
            print(json.dumps(r,separators=(',',':'),sort_keys=True),file=fp)
    with (out/(label+'.csv')).open('w',newline='') as fp:
        w=csv.DictWriter(fp,fieldnames=['case','original','status','truth','paired','source','calls','old_calls',
                                        'with_pair_calls','direct_calls','key'],extrasaction='ignore')
        w.writeheader()
        w.writerows(rows)
    def stats(sample):
        return dict(n=len(sample),direct=dict(Counter(r["truth"] for r in sample)),paired=dict(Counter(r["paired"] for r in sample)),source=dict(Counter(r['source'] for r in sample)),
                    status=dict(Counter(r['status'] for r in sample)),
                    **{k:sum(r[k] for r in sample) for k in ['calls','old_calls','with_pair_calls','direct_calls']})
    summary={'all':stats(rows),'previous_stalls':stats([r for r in rows if r['original']=='UNKNOWN'])}
    text=json.dumps(summary,indent=2,sort_keys=True)
    print(text)
    (out/(label+'-summary.json')).write_text(text+'\n')

def unfiltered():
    from random import Random
    from itertools import product,combinations
    rng=Random(321947)
    pool=[tuple(i*sign for i,sign in zip(v,s)) for v in combinations(range(1,65),3)
          for s in product((-1,1),repeat=3)]
    return [dict(rows=rng.sample(pool,256),group='new',id=i,n=64,prefix=[]) for i in range(1,101)]

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--repo',type=Path,required=True)
    ap.add_argument('--out',type=Path,default=Path('rerun'))
    ap.add_argument('--workers',type=int,default=1)
    ap.add_argument('--native',action='store_true')
    a=ap.parse_args()
    if not __debug__ or a.workers<1:ap.error('Use assertions and a positive worker count.')
    src=a.repo.resolve()/'experiments'/'proof-gaps'
    a.out.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory() as d:
        tmp=Path(d)
        for name in ['instances.py','kernel.py','probe.py','reference.py','pair_search.py']:
            shutil.copyfile(src/name,tmp/name)
        shutil.copytree(src/'inputs',tmp/'inputs')
        if a.native:
            if not sys.platform.startswith('linux'): ap.error('Use Linux/WSL with c++ for --native.')
            subprocess.run(['c++','-std=c++17','-O3','-fPIC','-shared',str(src/'fast.cpp'),'-o',str(tmp/'fast.so')],check=True)
        start(tmp)
        from instances import inputs
        saved=list(inputs())
        run(saved,a.out,a.workers,tmp)
        cases=unfiltered()
        assert len(set(frozenset(c['rows']) for c in cases+saved))==220
        with (a.out/'new-inputs.jsonl').open('w') as fp:
            for c in cases:
                print(json.dumps(c,separators=(',',':')),file=fp)
        run(cases,a.out,a.workers,tmp,'new')
