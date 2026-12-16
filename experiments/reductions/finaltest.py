"""Third stage. Freeze the center rule and compare with a blind random start.
The old cases informed this rule. Separate new cases are reported by size."""
from stress import change
from storage import ROOT,writecsv,pack,unpack
from families import weave,randomized,digest
from method import decide,keystring
from distance import descent,correct,center,radius_limit
from check import valid
from collections import Counter
from pathlib import Path
from random import Random
import csv,sys

def reference(n,seed,F):
    # This control has the generator's layout. It is never used by the solver.
    x=[int(i%12<4) for i in range(n)]
    for i in range(n//96):x[i*96+12*6+5]=1
    perm=list(range(n));Random(seed+17).shuffle(perm)
    z=[None]*n
    for i in range(n):z[perm[i]]=x[i]
    x,m=descent(n,F,z)
    y,c=correct(n,F,x)
    if y:assert valid(F,y)
    return y

def cases(dest):
    for r in csv.DictReader((dest/'exchange.csv').open()):
        if r['phase']=='followup' and r['family']=='weave':
            seed=int(r['seed']);n=int(r['n']);k=int(r['edits'])
            F,ops=change(n,weave(n//96,seed+16),seed,k)
            assert digest(n,F)==r['sha256']
            yield 'prior',n,k,seed,F,r['final']
    for h in [8,32]:
        for k in [1,4,8,16,32,64]:
            for j in range(10):
                seed=3100000+10000*h+100*k+j
                n=h*96
                F,ops=change(n,weave(h,seed+16),seed,k)
                yield 'fresh',n,k,seed,F,None
    for r in csv.DictReader((dest/'controls.csv').open()):
        seed=int(r['seed']);n=int(r['n']);F,_=randomized(n,seed)
        assert digest(n,F)==r['sha256']
        yield 'random',n,0,seed,F,r['answer']

def run(dest):
    rows=[];keys={}
    prev=unpack(dest/'control-keys.json.gz')
    for phase,n,k,seed,F,before in cases(dest):
        status,x,report=decide(n,F)
        assert status!='UNSAT'
        if x:assert valid(F,x)
        base='SAT' if x and report['route']!='local repair' else 'OPEN'
        if before:assert base==before
        # Same descent and radius on a deterministic random starting key.
        r=Random(9400000+seed)
        z=[r.randrange(2) for _ in range(n)]
        z,steps=descent(n,F,z)
        u,c=correct(n,F,z)
        if u:assert valid(F,u)
        # Count Hamming-only hits on precisely the previous misses.
        raw=None
        if phase=='prior' and before=='OPEN':
            trial=center(n,report['trace']);raw=int(correct(n,F,trial)[0]!=None)
        if phase=='random':
            old=prev[str(seed)][1]
            y=list(map(int,old)) if old else None
        else:y=reference(n,seed,F)
        if y:assert valid(F,y)
        check=report.get('repair',{})
        rows.append(dict(phase=phase,n=n,edits=k,seed=seed,structural=base,
                         final=status,route=report['route'],radius=radius_limit(F),descent_steps=report.get('descent_moves'),
                         after_descent=check.get('bad'),trials=check.get('tries'),distance=check.get('changes'),
                         random_start='SAT' if u else 'OPEN',random_descent=steps,random_bad=c['bad'],random_nodes=c['tries'],
                         raw_radius_hit=raw,reference='SAT' if y else 'OPEN',sha256=digest(n,F)))
        keys[str(seed)]=dict(main=keystring(x),random=keystring(u),reference=keystring(y))
        if len(rows)%24==0:print('Repair panel',len(rows),flush=True)
    assert len({r['seed'] for r in rows})==len(rows)
    writecsv(dest/'rescue.csv',rows);pack(dest/'rescue-keys.json.gz',keys)
    for phase in ('prior','fresh','random'):
        w=[r for r in rows if r['phase']==phase]
        print(phase,len(w),{k:sum(r[k]=='SAT' for r in w) for k in ('structural','final','random_start','reference')},flush=True)

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    run(Path(sys.argv[1]))

