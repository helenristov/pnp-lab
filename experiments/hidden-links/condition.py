"""Bounded case splits. Keep only relationships proved in every non-refuted case."""
import json
import argparse
from collections import Counter,defaultdict
from links import solve,read,verified

def signature(n,result):
    """Index i is a signed class ID for dial i. The extra ID n+1 denotes true."""
    signs=list(range(n+1))
    for x in result['fixed']:
        signs[abs(x)]=(n+1)*(1 if x>0 else -1)
    for g in result['groups']:
        for x in g:
            signs[abs(x)]=abs(g[0])*(1 if x>0 else -1)
    return signs

def combine(n,results):
    """Do not discard UNKNOWN children. Their unproved relations stay unavailable."""
    live=[signature(n,a) for a in results if a['status']!='UNSAT']
    if not live:
        return dict(fixed=None,groups=None,forced=None,links=None,pairs=None,free=None)
    fixed=[]
    classes=defaultdict(list)
    for i in range(1,n+1):
        column=tuple(t[i] for t in live)
        sign=1 if column[0]>0 else -1
        if all(x==sign*(n+1) for x in column):
            fixed.append(sign*i)
        else:
            classes[tuple(x*sign for x in column)].append(sign*i)
    groups=[g for g in classes.values() if len(g)>1]
    return dict(fixed=fixed,groups=groups,forced=len(fixed),free=len(classes),
                links=sum(len(g)-1 for g in groups),
                pairs=sum(len(g)*(len(g)-1)//2 for g in groups))

def split(n,f,depth=1,prior=None,fast=True,proof=False):
    if depth<0:
        raise ValueError('Split depth must be nonnegative.')
    # Learned rows always use live original indices, even after substitution.
    base=prior if prior is not None else solve(n,f,fast=fast,proof=True)
    answer={k:v for k,v in base.items() if k!='history'}
    answer['history']=base['history'] if proof else [
        {k:v for k,v in h.items() if k!='facts'} for h in base['history']]
    if depth==0 or base['status']!='UNKNOWN':
        return answer
    fixed={abs(x) for x in base['fixed']}
    counts=Counter(abs(x) for c in f for x in c if abs(x) not in fixed)
    pivot=min(counts,key=lambda v:(-counts[v],v))
    fresh=[tuple(c) for r in base['history'] for c in r['facts']]
    cases=[split(n,list(f)+fresh+[(s*pivot,)],depth-1,fast=fast,proof=proof) for s in (-1,1)]
    key=next((a['key'] for a in cases if a['key'] is not None),None)
    if key is not None and not verified(f,key):
        raise AssertionError('Invalid witness after case split.')
    status='SAT' if key is not None else 'UNSAT' if all(
        c['status']=='UNSAT' for c in cases) else 'UNKNOWN'
    return dict(status=status,key=key,pivot=pivot,zero=cases[0],one=cases[1],
                before=answer,tests=base['tests']+sum(c['tests'] for c in cases),
                **combine(n,cases))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('file')
    p.add_argument('--depth',type=int,default=1)
    p.add_argument('--python',action='store_true')
    p.add_argument('--proof',action='store_true')
    a=p.parse_args()
    print(json.dumps(split(*read(a.file),a.depth,fast=not a.python,proof=a.proof),indent=2))
