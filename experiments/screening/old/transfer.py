"""Exact cyclic recognition and counting on an unlabeled set of positive NAE triples."""
from itertools import product,combinations,permutations
from collections import defaultdict
from algebra import graph,good,validate

def predicted(order,p):
    k=len(order)//3
    def val(i,j):
        return order[(p[j] if i>=k else j)*k+i%k]
    f=[tuple(sorted(val(i,j) for j in range(3))) for i in range(k)]
    f.extend(tuple(sorted(val(t,j) for t in (i,i+1,i+3))) for j in range(3) for i in range(k))
    return set(f)

def layouts(k,projected):
    if k<=8:
        for t in permutations(range(1,k)):
            yield (0,)+t
        return
    a=graph(k,projected)
    near=[sorted(j for j in e if len(e&a[j])==4) for e in a]
    if any(len(t)!=2 for t in near):return
    for j in near[0]:
        row=[0,j];seen=set(row)
        while len(row)<k:
            v,=[i for i in near[row[-1]] if i!=row[-2]]
            if v in seen:break
            seen.add(v);row.append(v)
        if len(row)==k and 0 in near[row[-1]]:yield row

def recognize(n,F):
    validate(n,F)
    if n%3 or n<21 or len(F)*3!=4*n:return None
    adj=graph(n,F);k=n//3
    if any(len(a)!=8 for a in adj):return None
    actual={tuple(sorted(t)) for t in F}
    vert=sorted(t for t in actual if all(len(adj[i]&adj[j])==1 for i,j in combinations(t,2)))
    if len(vert)!=k:return None
    col={v:i for i,t in enumerate(vert) for v in t}
    if len(col)!=n:return None
    horizontal=actual-set(vert)
    projected={tuple(sorted(col[v] for v in t)) for t in horizontal}
    if len(projected)!=k or any(len(set(t))!=3 for t in projected):return None
    for cyclic in layouts(k,projected):
        if {tuple(sorted([w,cyclic[(j+1)%k],cyclic[(j+3)%k]])) for j,w in enumerate(cyclic)}!=projected:continue
        layers=[vert[0]]
        for j in range(k):
            nextset=set(vert[cyclic[(j+1)%k]])
            nb=[adj[v]&nextset for v in layers[-1]]
            if any(len(s)!=1 for s in nb):break
            new=[next(iter(s)) for s in nb]
            if len(set(new))!=3:break
            layers.append(new)
        if len(layers)!=k+1:continue
        perm=tuple(vert[0].index(i) for i in layers[-1])
        order=[layers[i][j] for j in range(3) for i in range(k)]
        if predicted(order,perm)==actual:return order,perm
    return None

states=list(product(range(1,7),repeat=3))
ix={p:i for i,p in enumerate(states)}
step=[[ix[b,c,d] for d in range(1,7) if (a&b&d)==0 and (a|b|d)==7] for a,b,c in states]
assert sum(map(len,step))==612

def action(p):
    def move(v):return sum(((v>>p[j])&1)<<j for j in range(3))
    return [ix[tuple(map(move,t))] for t in states]

def starts(p):
    # Lane permutations commuting with p, and bit complement, act on marked walks.
    ident=sum(i==j for i,j in enumerate(p))
    return (range(108),2) if ident==1 else (range(36),6)

def count_many(ks,p=(1,2,0)):
    answer={k:0 for k in ks};wrap=action(p)
    starts_,scale=starts(p)
    for start in starts_:
        v=[0]*216;v[start]=1
        for j in range(1,max(ks)+1):
            w=[0]*216
            for u,amt in enumerate(v):
                if amt:
                    for t in step[u]:w[t]+=amt
            if j in answer:answer[j]+=scale*w[wrap[start]]
            v=w
    return answer

def witness(k,p):
    wrap=action(p)
    for start in starts(p)[0]:
        prev=[{wrap[start]}]
        for _ in range(k):prev.append({i for i,arcs in enumerate(step) if any(t in prev[-1] for t in arcs)})
        if start not in prev[k]:continue
        c=[];s=start
        for level in range(k-1,-1,-1):
            c.append(states[s][0])
            s=next(t for t in step[s] if t in prev[level])
        assert s==wrap[start]
        return [(c[i]>>j)&1 for j in range(3) for i in range(k)]
    return None

def transfer(n,F):
    layout=recognize(n,F)
    if layout is None:return 'OPEN',None,None,None
    order,p=layout
    k=n//3
    count=count_many([k],p)[k]
    y=witness(k,p)
    assert bool(count)==(y is not None)
    if y is None:return 'UNSAT',0,None,layout
    x=[0]*n
    for i,v in enumerate(order):x[v]=y[i]
    assert all(good(t,x) for t in F)
    return 'SAT',count,x,layout

