"""Selector-free graph planning. No signs or SAT decisions are needed once
the projected clauses are supplied. A tentative block is always checked.
"""
from itertools import combinations


def graph(rows):
    g={}
    for row in rows:
        ids=list(map(abs,row))
        for x in ids:
            g.setdefault(x,set()).update(y for y in ids if y!=x)
    return g


def boundary(g,u):
    return set().union(*(g[v] for v in u))-u


def fill(g,u):
    """Torso on the surviving vertices after a connected block."""
    s=boundary(g,u)
    if len(s)>2:
        raise ValueError("Boundary too large")
    for x in s:
        g[x].difference_update(u)
        g[x].update(s-{x})
    for x in u:
        del g[x]
    return tuple(sorted(s))


def components(g,cut):
    seen=set(cut)
    for v in g:
        if v in seen:
            continue
        u={v}
        todo=[v]
        while todo:
            a=todo.pop()
            for x in g[a]:
                if x not in seen and x not in u:
                    todo.append(x)
                    u.add(x)
        seen.update(u)
        yield u


def small_from(g,v,k):
    """Find a connected legal block containing v, or exclude all of them.

    A vertex of internal degree at most k-1 can have at most 2 more
    neighbors. A branch may mark at most two frontier vertices external.
    """
    if k<1 or len(g[v])>k+1:
        return None
    pending=[({v},set(),g[v].copy())]
    while pending:
        u,b,front=pending.pop()
        if len(front)+len(b)<=2:
            return u
        if len(u)==k or len(front)+len(b)>k-len(u)+2:
            continue
        x=max(front,key=lambda t:(len(g[t]),-t))
        rest=front-{x}
        if len(g[x])<=k+1:
            pending.append((u|{x},b,(rest|g[x])-u-b-{x}))
        if len(b)<2:
            pending.append((u,b|{x},rest))
    return None


def available(g,k):
    if k:
        for v in sorted(g,key=lambda x:(len(g[x]),x)):
            u=small_from(g,v,k)
            if u is not None:
                return u
    return None


def plan(rows,k,hubs=()):
    """Return a certified sequence and the still-uncovered wide scopes.

    A max-degree batch is just a speed optimization. Every accepted block
    is legal in the current torso. Complete the search with small_from.
    """
    if k<0:
        raise ValueError("Negative block limit")
    g=graph(rows)
    wide={j:set(map(abs,c)) for j,c in enumerate(rows) if len(c)>2}
    watch={}
    for j,c in wide.items():
        for x in c:
            watch.setdefault(x,[]).append(j)
    seq=[]
    def take(u):
        s=fill(g,u)
        seq.append((tuple(sorted(u)),s))
        for x in u:
            for j in watch.get(x,()):
                wide.pop(j,None)
    if wide and k and hubs:
        batch=list(components(g,hubs))
        for u in batch:
            if not wide:
                break
            if len(u)<=k and len(boundary(g,u))<=2:
                take(u)
    while wide and k:
        u=available(g,k)
        if u is None:
            break
        take(u)
    return seq,len(wide)


def optimum(rows,hubs=()):
    """Exact minimum block limit after the selected preprocessing."""
    lo,hi=-1,len(graph(rows))
    while hi-lo>1:
        k=(lo+hi)//2
        if plan(rows,k,hubs)[1]:
            lo=k
        else:
            hi=k
    return hi
