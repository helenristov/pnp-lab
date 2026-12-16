"""Fixed test panels. No generator annotations reach either method."""
from data import *
from solve import solve,pairs
from collections import Counter
from screen import scores
from method import decide,keystring
from distance import descent,correct
from algebra import sections
from check import valid
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import sys,os

@lru_cache
def archive():
    return {int(r['seed']):r for r in csv.DictReader((ROOT/'old/rescue.csv').open())},unpack(ROOT/'old/rescue-keys.json.gz')

def jobs(group):
    if group in ('prior','small'):
        for r in archive()[0].values():
            if r['phase']!=('fresh' if group=='prior' else 'random'):continue
            yield group,int(r['n']),int(r['edits']),int(r['seed'])
    elif group=='new':
        for h in (8,32):
            for k in (1,4,8,16,32,64):
                for i in range(10):yield group,96*h,k,22000000+10000*h+100*k+i
    elif group=='density':
        for h in (8,32,64):
            for scale in (2,4,8,16):
                for i in range(10):yield group,96*h,h*scale,23000000+10000*h+100*scale+i
    elif group=='large':
        for h in (8,32,64):
            for i in range(10):yield group,96*h,0,24000000+10000*h+i
    else:raise ValueError(group)

def generate(case):
    label,n,k,s=case
    if label in ('small','large'):return randomized(n,s)[0],None
    return quickchange(n,weave(n//96,s+16),s,k,same=label=='density')

def reference(case,F):
    label,n,k,s=case
    if label in ('prior','small'):
        assert archive()[0][s]['sha256']==digest(n,F)
        return list(map(int,archive()[1][str(s)]['reference']))
    if label=='large':return None
    order=list(range(n));Random(s+17).shuffle(order)
    x=[0]*n
    for i,j in enumerate(order):x[j]=known(i)
    if label=='density':
        assert valid(F,x)
        return x
    return correct(n,F,descent(n,F,x)[0])[0]

def independent(n,F,x):
    return len(x)==n and set(x)<={0,1} and all({x[i] for i in t}=={0,1} for t in F)

def runone(case):
    label,n,k,s=case
    F,ops=generate(case)
    row=dict(panel=label,n=n,m=len(F),edits=k,seed=s,sha256=digest(n,F))
    x,z=solve(n,F);prev,y,info=decide(n,F)
    ref=reference(case,F)
    assert prev!='UNSAT'
    if label in ('prior','small'):
        assert archive()[0][s]['final']==prev and keystring(y)==archive()[1][str(s)]['main']
    for a in (x,y,ref):
        if a is not None:assert independent(n,F,a)
    sid=z['choice'];log=z['attempts'];first=log[0]
    best=log[sid] if x else min(log,key=lambda v:float('inf') if v['q']==None else v['q'])
    block,bs,kept,own,parts=sections(n,F)
    row.update(old=prev,old_max=max(map(len,parts)),answer=z['status'],route=z['route'],ref='SAT' if ref else '-',
        supported=first['selected'],retained=first['retained'],max_size=first['largest'],max_d=first['max_d'],
        first_core=first['core'],first_dense=first['dense'],first_q=first['q'],passes=len(log),choice=sid,
        local_tests=sum(a['tests'] for a in log if a['rotation']==0),core=best['core'],dense=best['dense'],q=best['q'],
        guesses=sum(a['tries'] for a in log),calls=sum(a['binary'] for a in log),
        reason='OK' if x else 'conflict' if best['q']==None else 'cap' if best['q']>(96*len(F)).bit_length()-1 else 'mixed or empty')
    if ops is not None:
        mod,span,home=tag(n,s+17,F,weave(n//96,s+16),ops)
        mask=[v>=2 for v in scores(n,F)]
        oldset=set(kept)
        row.update(changed=sum(mod),flagged_modified=sum(m and not keep for m,keep in zip(mod,mask)),
            flagged_unchanged=sum(not m and not keep for m,keep in zip(mod,mask)),
            old_flagged_modified=sum(m and t not in oldset for m,t in zip(mod,F)),
            old_flagged_unchanged=sum(not m and t not in oldset for m,t in zip(mod,F)),
            cross_kept=sum(q>1 and keep for q,keep in zip(span,mask)),internal_deferred=sum(q==1 and not keep for q,keep in zip(span,mask)))
    return row,dict(current=keystring(x),previous=keystring(y),reference=keystring(ref),**z)

def panel(dest,group,workers=4):
    records={};rows=[]
    with ProcessPoolExecutor(workers) as pool:
        for row,log in pool.map(runone,jobs(group)):
            records[str(row['seed'])]=log;rows.append(row)
            if len(rows)%30==0:print(group,len(rows),flush=True)
    assert len(records)==len(rows)
    writecsv(dest/(group+'.csv'),rows);pack(dest/(group+'.json.gz'),records)
    for column in ['old','route','reason','ref']:print(group,column,Counter(r[column] for r in rows),flush=True)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    path=Path(sys.argv[1]);path.mkdir(exist_ok=True)
    for group in sys.argv[2:]:panel(path,group,int(os.environ.get('WORKERS',4)))

