"""Discover a partial Boolean map from triples, without metadata or generator labels."""
from collections import Counter,defaultdict
from itertools import combinations,product
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent/'old'))
from algebra import validate,graph,labels,eliminate,back

def scores(n,F):
    adj=graph(n,F)
    return [sum(len(adj[u]&adj[v])>=2 for u,v in combinations(row,2)) for row in F]

def partition(n,F,scores,threshold=3,seal=False):
    mask=[s>=threshold for s in scores]
    own,parts=labels(graph(n,[t for i,t in enumerate(F) if mask[i]]))
    by=[[] for _ in parts]
    for i,t in enumerate(F):
        if seal and len({own[v] for v in t})==1:mask[i]=True
        if mask[i]:by[own[t[0]]].append(i)
    return own,parts,by,mask

def colors(nodes,ix,F,cap):
    index={v:i for i,v in enumerate(nodes)}
    rows=[tuple(index[v] for v in F[r]) for r in ix]
    n=len(nodes)
    piv,_,free=eliminate(n,rows)
    d=len(free)-1
    if d>cap:return None,d,0
    for tries,y in enumerate(product(range(3),repeat=d),1):
        z=back(n,piv,free,(0,)+y,True)
        if all(len({z[i] for i in t})==3 for t in rows):
            return dict(zip(nodes,z)),d,tries
    return None,d,tries

def transform(n,F,threshold=2,seal=False,forced=None):
    validate(n,F)
    sc=scores(n,F) if forced is None else forced
    own,parts,by,selected=partition(n,F,sc,threshold,seal)
    col=[None]*n; used=[False]*len(F)
    attempts=0;accepted=0;maxd=0;failed=0;cap=0
    while 3**(cap+1)<=96*len(F):cap+=1
    cap=min(6,cap)
    for j,ix in enumerate(by):
        if not ix:continue
        z,d,t=colors(parts[j],ix,F,cap)
        maxd=max(d,maxd)
        attempts+=t
        if z is None:
            failed+=1;continue
        for v,c in z.items():col[v]=c
        for i in ix:used[i]=True
        accepted+=1
    trip=Counter();uses=Counter();links=Counter()
    for i,t in enumerate(F):
        if used[i]:continue
        sig=tuple(sorted({own[v] for v in t}))
        for v in t:
            if col[v] is not None:
                k=own[v],col[v]
                uses[k]+=1
                if len(sig)==3:
                    trip[sig,k]+=1;links[k]+=1
    repeats=Counter()
    for (sig,k),s in trip.items():repeats[k]+=s*(s-1)//2
    loose=[]
    for b in range(len(parts)):
        def merit(c):
            j=b,c
            return (repeats[j],links[j],uses[j])
        loose.append(max(range(3),key=merit))
    info=dict(selected=sum(selected),retained=sum(used),blocks=accepted,rejected=failed,
              largest=max(map(len,parts)),max_d=maxd,tests=attempts)
    return info,dict(support=sc,selected=selected,used=used,owner=own,colors=col,wild=loose)


def improve(n,F,b):
    """Pick the free class by decreasing the number of unprotected deferred rows."""
    col,own,used,wild=b['colors'],b['owner'],b['used'],b['wild'][:]
    rel=[[] for _ in wild];deg=Counter()
    for i,t in enumerate(F):
        if not used[i]:
            deg.update(t)
            for p in {own[v] for v in t if col[v]!=None}:rel[p].append(i)
    def cost(t):
        fixed={}
        for u in t:
            a=own[u]
            if col[u]==None or col[u]==wild[a]:
                if deg[u]==1:return 0
            elif a in fixed and fixed[a]!=col[u]:
                return 0
            else:fixed[a]=col[u]
        return 1
    moves=0
    while True:
        last=moves
        for comp,ix in enumerate(rel):
            if not ix:continue
            val=wild[comp];best=sum(cost(F[i]) for i in ix)
            start=best
            for alt in (0,1,2):
                wild[comp]=alt
                penalty=sum(cost(F[i]) for i in ix)
                if penalty<best:best=penalty;val=alt
            wild[comp]=val
            moves+=(best<start)
        if moves==last:break
    return wild,moves
