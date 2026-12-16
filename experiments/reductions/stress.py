"""Additional checks. The baseline swap examples informed both corrections.
The second panel uses other sizes, unconditioned switches and new seeds."""
from itertools import combinations,product
from collections import Counter
from pathlib import Path
from random import Random
from math import prod
import csv,sys
from families import (weave,cycle,regular,randomized,scrambled,digest)
import algebra,near,exceptions,check,method
from storage import ROOT,writecsv,pack
def exchange(F,i,u,j,v):
    h=list(F)
    a,b=list(h[i]),list(h[j])
    a[u],b[v]=b[v],a[u]
    h[i]=tuple(a);h[j]=tuple(b)
    return h

def change(n,F,s,k):
    rng=Random(s)
    G=F;used=set();ops=[]
    for _ in range(k):
        for attempt in range(300):
            i,j=rng.sample(range(len(F)),2)
            if i in used or j in used:continue
            u,v=rng.randrange(3),rng.randrange(3)
            if G[i][u] in G[j] or G[j][v] in G[i]:continue
            Y=exchange(G,i,u,j,v)
            try:regular(n,Y)
            except AssertionError:continue
            G=Y;used.update([i,j]);ops.append([i,u,j,v]);break
        else:raise RuntimeError('failed to exchange')
    return scrambled(n,G,s+17),ops

def observed(dest):
    for t in csv.DictReader((dest/'swap.csv').open()):
        f=cycle(27) if t['family']=='turn' else weave(4,2102004)
        op=[int(t[a]) for a in ('row1','slot1','row2','slot2')]
        n=int(t['n']);seed=int(t['seed'])
        F=scrambled(n,exchange(f,*op),seed+300)
        assert digest(n,F)==t['sha256']
        yield 'development',t['family'],n,seed,F,[op]
    for n in [30,51,93]:
        for j in range(12):
            seed=2160000+100*n+j
            F,ops=change(n,cycle(n//3),seed,1)
            yield 'followup','turn',n,seed,F,ops
    for h in (8,32):
        for changes in (1,2,4,8):
            for j in range(12):
                seed=2190000+10000*h+changes*100+j
                F,ops=change(96*h,weave(h,seed+16),seed,changes)
                yield 'followup','weave',96*h,seed,F,ops

def check_options():
    r=Random(21191919)
    for trial in range(320):
        n=r.randrange(2,8)
        sizes=[r.randrange(1,5) for _ in range(n)]
        tabs=[]
        for i,j in combinations(range(n),2):
            if r.randrange(3):continue
            x=[r.randrange(2) for _ in range(sizes[i])];y=[r.randrange(2) for _ in range(sizes[j])]
            kind=r.randrange(3)
            tab=[[int(a==b) if kind==0 else 1 if kind==1 else r.randrange(2) for b in y] for a in x]
            tabs.append((i,j,tab))
        p=exceptions.option_search(sizes,tabs,10**9)
        count=sum(all(mat[y[i]][y[j]] for i,j,mat in tabs) for y in product(*(range(i) for i in sizes)))
        assert p['count']==count
        u=p['chosen']
        if count:assert u and all(a[u[i]][u[j]] for i,j,a in tabs)
        else:assert not u
    return 320

def go(dest):
    print('Finite-domain tests',check_options(),flush=True)
    controls=[];keys={}
    for info in csv.DictReader((dest/'controls.csv').open()):
        n=int(info['n']);seed=int(info['seed'])
        F,_=randomized(n,seed)
        assert digest(n,F)==info['sha256']
        status,x,proof=method.structural(n,F)
        assert status!='UNSAT'
        controls.append(dict(n=n,seed=seed,answer=status,route=proof['route']))
        if x:keys[f'control-{seed}']=method.keystring(x)
    print('Final controls',Counter(r['answer'] for r in controls),flush=True)
    writecsv(dest/'controls-final.csv',controls)
    rows=[]
    for phase,kind,n,seed,F,ops in observed(dest):
        pre,_,_=method.baseline(n,F)
        status,key,report=method.structural(n,F)
        aux=report.get('exception_check',{})
        if key:assert check.valid(F,key)
        if phase=='development':assert status=='SAT'
        if phase=='followup' and kind=='turn':assert status=='SAT'
        if n==30:
            assert report['count']==check.brute(n,F)
        identifier=f'{phase}-{kind}-{n}-{seed}'
        rec=dict(key=method.keystring(key),ops=ops)
        if 'layout' in report:rec['layout']=report['layout']
        if report['route']=='exceptions':rec['exception_check']=aux
        keys[identifier]=rec
        rows.append(dict(id=identifier,phase=phase,family=kind,n=n,seed=seed,edits=len(ops),
                         baseline=pre,final=status,route=report['route'],screened=report.get('screened'),
                         exact_keys=report['count'],deleted=len(aux['deleted']) if aux else None,
                         guesses=aux.get('space'),tested=aux.get('trials'),option_count=aux.get('count'),
                         sha256=digest(n,F)))
        if len(rows)%24==0:print('Exchange trials',len(rows),flush=True)
    print(Counter((r['phase'],r['family'],r['edits'],r['final']) for r in rows),flush=True)
    writecsv(dest/'exchange.csv',rows)
    pack(dest/'exchange-keys.json.gz',keys)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Use assertions')
    go(Path(sys.argv[1]))

