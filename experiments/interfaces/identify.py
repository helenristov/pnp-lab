"""Propose a simultaneous signed retraction. Only the final clause check licenses deletion."""
from collections import Counter,defaultdict
from itertools import combinations, permutations, product


def rename(row,rho):
    return tuple(sorted(rho[x] if x>0 else -rho[-x] for x in row))


def checked(n,f,rho):
    if set(rho)!=set(range(1,n+1)):
        return False
    if not all(1<=abs(y)<=n and rho[abs(y)]==abs(y) for y in rho.values()):
        return False
    # All images have to be real clauses with distinct dials. No simplification.
    return all(rename(row,rho) in f for row in f)


def parts(items,pairs):
    parent={x:x for x in items}
    def root(x):
        while parent[x]!=x:
            parent[x]=parent[parent[x]]
            x=parent[x]
        return x
    for a,b in pairs:
        u,v=root(a),root(b)
        parent[max(u,v)]=min(u,v)
    out=defaultdict(list)
    for v in items:
        out[root(v)].append(v)
    return {v:tuple(sorted(q)) for v,q in sorted(out.items())}


def cycle(order,groups,outgoing):
    # Fix a start, propagate all reachable cells one layer at a time, close the last edge.
    for start in groups[order[0]]:
        levels=[{start:None}]
        for i in range(1,len(order)):
            pred={}
            for x in sorted(levels[-1]):
                for y in sorted(outgoing[x]):
                    pred.setdefault(y,x)
            levels.append(pred)
        for y in sorted(levels[-1]):
            if start in outgoing[y]:
                path=[y]
                for i in reversed(range(1,len(order))):
                    path.append(levels[i][path[-1]])
                return dict(zip(order,reversed(path),strict=True))
    return None


def guess(n,f):
    """Heuristic recognition followed by a necessary, exact certificate test.
    f is a set of sorted signed clauses. Return identity on every failure.
    """
    identity={x:x for x in range(1,n+1)}
    def skip(reason):
        return identity,reason
    if n<9 or n%3 or any(len(c)!=3 for c in f):return skip('shape')
    supports={tuple(sorted(map(abs,c))) for c in f}
    weight=Counter(p for c in supports for p in combinations(c,2))
    cells=parts(range(1,n+1),(p for p,v in weight.items() if v>2))
    if any(len(g)!=3 for g in cells.values()):return skip('cells')
    owner={x:u for u,g in cells.items() for x in g}
    arcs=defaultdict(set)
    into=defaultdict(set)
    out=defaultdict(set)
    for c in sorted(f):
        o=Counter(owner[abs(x)] for x in c)
        if len(o)!=2:return skip('edge shape')
        u,v=sorted(o,key=o.get)
        arcs[u,v].add(c)
        out[u].add(v)
        into[v].add(u)
    if any(not out[x] or not into[x] for x in cells):return skip('degree')
    # Source cells with a common target propose one layer.
    groups=parts(cells,((min(row),u) for row in into.values() for u in row))
    pos={x:p for p,t in groups.items() for x in t}
    if len(groups)==len(cells):return skip('no repetition')
    dest=defaultdict(set)
    for a,b in arcs:dest[pos[a]].add(pos[b])
    if any(len(dest[x])!=1 for x in groups):return skip('multiple destinations')
    order=[]
    seen=set()
    x=min(groups)
    while x not in seen:
        seen.add(x)
        order.append(x)
        x=next(iter(dest[x]))
    if x!=order[0] or len(order)!=len(groups) or len(order)<3:
        return skip('no layer cycle')
    reps=cycle(order,groups,out)
    if not reps:return skip('no representative cycle')
    rho=identity.copy()
    for u in cells:
        v=reps[pos[u]]
        if u==v:continue
        both=out[u]&out[v]
        if not both:return skip('no common neighbor')
        w=min(both)
        # This is a local comparison only. A defect elsewhere can invalidate it.
        align={i:i for i in cells[w]}
        found=False
        for labels in permutations(cells[v]):
            for s in product((1,-1),repeat=3):
                align.update({i:j*b for i,j,b in zip(cells[u],labels,s)})
                if all(rename(row,align) in arcs[v,w] for row in sorted(arcs[u,w])):
                    rho.update({i:align[i] for i in cells[u]})
                    found=True
                    break
            if found:break
        if not found:return skip('alignment')
    if not checked(n,f,rho):return skip('image rejected')
    return rho,'checked'
