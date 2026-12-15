"""Check all accepted substitutions with scalar unit propagation and explicit case splits."""
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
import argparse,json
from engine import schedule,eliminate
from cnf import read,validate,satisfies,dimacs
from check_table import verify as verify_table


def canon(f):
    return sorted({tuple(sorted(c)) for c in f})


def changed(c,x,y,top):
    d=set()
    for a in c:
        v=(y if a>0 else -y) if abs(a)==x else a
        if v==top or -v in d:return None
        if v!=-top:d.add(v)
    return tuple(sorted(d))


def live(f):
    return {abs(v) for c in f for v in c}


class Check:
    def __init__(self,f):
        self.watch=defaultdict(list)
        self.units=[]
        self.failed=False
        for c in f:
            if not c:self.failed=True
            if len(c)==1:self.units.append(c[0])
            for v in c:self.watch[-v].append(c)

    def close(self,assume):
        if self.failed:return None
        trail=self.units+list(assume)
        true=set()
        while trail:
            t=trail.pop()
            if -t in true:return None
            if t in true:continue
            true.add(t)
            for c in self.watch[t]:
                last=None
                for a in c:
                    if a in true:break
                    if -a not in true:
                        if last is not None:break
                        last=a
                else:
                    if last is None:return None
                    trail.append(last)
        return true

    def prove(self,d,depth,tree):
        def branch(context,level):
            v=next(tree) if depth else 0
            if v==0:
                assert self.close(context) is None,'missing leaf contradiction'
                return
            assert level>0 and v>0
            branch(context+[v],level-1)
            branch(context+[-v],level-1)
        branch([-v for v in d],depth)


def replay(n,f,rec,check=True):
    validate(n,f)
    g=canon(f)
    counts=[0,0,0]
    constants=folds=last=0
    for x,y,depth,before,clauses,witness in rec['steps']:
        vars=live(g)
        assert x in vars and abs(y)!=x and (abs(y) in vars or abs(y)==n+1)
        assert len(vars)==before and len(g)==clauses and 0<=depth<=2
        assert depth<=1 or abs(y)==n+1
        counts[depth]+=1
        if abs(y)==n+1:constants+=1
        else:folds+=1
        tree=iter(witness)
        proof=Check(g) if check else None
        out=set()
        for c in g:
            if x not in c and -x not in c:
                out.add(c)
                continue
            d=changed(c,x,y,n+1)
            if d is not None:
                if check:proof.prove(d,depth,tree)
                out.add(d)
        if check:assert next(tree,None) is None
        g=sorted(out)
        assert x not in live(g)
        last=before
    r=len(live(g))
    assert r==rec['left'] and len(g)==rec['clauses']
    status='SAT' if not g else ('UNSAT' if Check(g).close([]) is None else 'OPEN')
    assert rec['status']==status
    return g,dict(constants=constants,folds=folds,depth0=counts[0],depth1=counts[1],depth2=counts[2])


def lift(n,f,key,steps):
    a=key.copy()+[1]
    for x,y,*_ in reversed(steps):
        a[x]=a[abs(y)]^int(y<0)
    assert satisfies(f,a)
    return ''.join(map(str,a[1:n+1]))


def finish(n,f,rec,check=True,scalar=False):
    g,counts=replay(n,f,rec,check)
    cap=(len(dimacs(n,f))*8).bit_length()-1
    status=rec['status']
    width=''
    first=blocked=0
    key=''
    if status=='SAT':key=lift(n,f,[0]*(n+1),rec['steps'])
    if status=='OPEN':
        first,plan,blocked=schedule(g,cap)
        if not blocked:
            width=max((len(s) for x,s in plan),default=0)
            steps=[]
            a=eliminate(n,g,plan,steps)
            status='SAT' if a is not None else 'UNSAT'
            if scalar:
                verify_table(n,g,dict(rho=list(range(1,n+1)),steps=steps,
                    status=status,key=''.join(map(str,a[1:])) if a else ''))
            if a is not None:key=lift(n,f,a,rec['steps'])
    return dict(n=n,m=len(f),cap=cap,steps=len(rec['steps']),**counts,
                left=rec['left'],remaining=len(g),rewrite=rec['status'],
                first=first,blocked=blocked,width=width,answer=status,key=key,
                attempts=rec['attempts'],checks=rec['checks'],propagations=rec['propagations'],
                pivots=rec['pivots'])


if __name__=='__main__':
    if not __debug__:raise SystemExit('enable assertions')
    p=argparse.ArgumentParser()
    p.add_argument('formula',type=Path)
    p.add_argument('proof',type=Path)
    a=p.parse_args()
    print(json.dumps(finish(*read(a.formula),json.loads(a.proof.read_text()),scalar=True),indent=2))
