"""LockLab 16. Checked retraction followed by capped exact variable elimination."""
from collections import defaultdict
from functools import lru_cache
from itertools import combinations
import argparse,json
from pathlib import Path
from cnf import validate,dimacs,read,satisfies
from identify import guess,rename,checked


def schedule(rows,cap):
    g=defaultdict(set)
    for c in rows:
        v=set(map(abs,c))
        for x in v:
            g[x].update(v-{x})
    plan=[]
    first=min(map(len,g.values()),default=0)
    while g:
        x=min(g,key=lambda v:(len(g[v]),v))
        near=g.pop(x)
        if len(near)>cap:
            return first,plan,len(near)
        plan.append((x,near))
        for y in near:
            g[y].remove(x)
            g[y].update(near-{y})
    return first,plan,0


@lru_cache(maxsize=48)
def ones(d):
    return (1<<(1<<d))-1


@lru_cache(maxsize=512)
def off(d,i):
    # Lexicographic truth vector, least significant coordinate numbered 0.
    return ones(d)//((1<<(1<<i))+1)


def expand(t,small,large):
    """Truth table for small in the coordinate system of its ordered superset."""
    d=len(small)
    for i,x in enumerate(large):
        if x in small:continue
        # Duplicate the function along a new free input at position i.
        for k in reversed(range(i,d)):
            t=(t|(t<<(1<<k))) & off(d+1,k)
        t=t|(t<<(1<<i))
        d+=1
    return t


def eliminate(n,rows,plan,log):
    if () in rows:return None
    pos={x:i for i,(x,_) in enumerate(plan)}
    local=defaultdict(list)
    incoming=defaultdict(list)
    for c in rows:
        local[min(map(abs,c),key=pos.get)].append(c)
    restore=[]
    for x,near in plan:
        args=sorted(near,key=pos.get,reverse=True)
        scope=args+[x]
        d=len(scope)
        valid=ones(d)
        for c in local[x]:
            sat=0
            for lit in c:
                zeros=off(d,scope.index(abs(lit)))
                sat|=zeros if lit<0 else ones(d)^zeros
            valid&=sat
        for small,t in incoming.pop(x,[]):
            valid&=expand(t,small,scope)
        low=valid&ones(d-1)
        msg=low|(valid>>(1<<(d-1)))
        if log is not None:
            log.append(dict(dial=x,neighbors=args,table=hex(msg)))
        if not msg:return None
        if args:
            incoming[args[-1]].append((args,msg))
        restore.append((x,args,low))
    a=[0]*(n+1)
    for x,args,low in reversed(restore):
        row=sum(a[v]<<j for j,v in enumerate(args))
        a[x]=1-((low>>row)&1)
    if not satisfies(rows,a):raise RuntimeError('bad reduced key')
    return a


def solve(n,f,cap=None,raw=False,trace=None):
    validate(n,f)
    N=8*len(dimacs(n,f))
    cap=N.bit_length()-1 if cap is None else cap
    if cap<0:raise ValueError('negative width cap')
    orig={tuple(sorted(c)) for c in f}
    if raw:
        rho,route={x:x for x in range(1,n+1)},'raw'
    else:
        rho,route=guess(n,orig)
    if route=='checked' and not checked(n,orig,rho):
        raise RuntimeError('invalid retraction')
    rows={rename(c,rho) for c in orig} if route=='checked' else orig
    first,plan,stop=schedule(rows,cap)
    k=len({abs(x) for c in rows for x in c})
    out=dict(n=n,m=len(f),bits=N,cap=cap,route=route,variables=k,clauses=len(rows),
             first=first,width='' if stop else max((len(a) for _,a in plan),default=0),
             blocked=stop,status='OUTSIDE',key='')
    if stop:return out
    log=None
    if trace is not None:
        trace.update(rho=[rho[i] for i in range(1,n+1)],steps=[])
        log=trace['steps']
    a=eliminate(n,rows,plan,log)
    if a is None:out['status']='UNSAT'
    else:
        key=[0]+[a[abs(rho[i])] ^ int(rho[i]<0) for i in range(1,n+1)]
        if not satisfies(orig,key):raise RuntimeError('bad lifted key')
        out.update(status='SAT',key=''.join(map(str,key[1:])))
    if trace is not None:
        trace.update(status=out['status'],key=out['key'])
    return out


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('path',type=Path)
    p.add_argument('--cap',type=int)
    p.add_argument('--raw',action='store_true')
    p.add_argument('--trace',type=Path)
    a=p.parse_args()
    trace={} if a.trace else None
    ans=solve(*read(a.path),a.cap,a.raw,trace)
    if trace:
        a.trace.write_text(json.dumps(trace,indent=2)+'\n')
    print(json.dumps(ans,indent=2))
