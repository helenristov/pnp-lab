"""Independent follow-up to the option method. A geometric search around one key."""
from algebra import good
from collections import Counter
from itertools import product
def center(n,trace):
    parts=trace['parts']
    if len(parts)!=len(set(trace['component'])) or not all(u['options'] for u in parts):return None
    # Rank options by how many neighbours admit at least one extension, then
    # by the sum of compatible local choices among those neighbours.
    a=[[0]*len(p['options']) for p in parts]
    b=[[0]*len(p['options']) for p in parts]
    for i,j,grid in trace['pairs']:
        for v,g in ((i,grid),(j,zip(*grid))):
            for w,row in enumerate(g):
                a[v][w]+=int(any(row))
                b[v][w]+=sum(row)
    x=[None]*n
    for j,part in enumerate(parts):
        k=max(range(len(a[j])),key=lambda i:(a[j][i],b[j][i]))
        o=part['options'][k]
        for i,v in zip(part['vertices'],o['base']):x[i]=int(v)
        for i in o['flips']:x[i]^=1
    assert None not in x
    return x

def radius_limit(F):
    r=0
    while 3**(r+1)<=96*len(F):r+=1
    return r

def correct(n,F,center,r=None):
    if center is None:return None,dict(tries=0,bad=None,changes=None)
    if r is None:r=radius_limit(F)
    x=list(center);moves=set();nodes=0
    incidence=[[] for _ in range(n)]
    for i,row in enumerate(F):
        for u in row:incidence[u].append(i)
    start={i for i,row in enumerate(F) if not good(row,x)}
    def branch(bad):
        nonlocal nodes
        nodes+=1
        if not bad:return True
        if len(moves)==r:return False
        # Disjoint bad triples need distinct flips.
        used=set();lb=0
        for i in sorted(bad):
            if used.isdisjoint(F[i]):
                used.update(F[i]);lb+=1
                if lb>r-len(moves):return False
        row=min(bad,key=lambda i:(sum(u not in moves for u in F[i]),i))
        options=[]
        for u in F[row]:
            if u in moves:continue
            x[u]^=1
            future=(bad-set(incidence[u]))|{i for i in incidence[u] if not good(F[i],x)}
            x[u]^=1
            options.append((len(future),u,future))
        for _,u,future in sorted(options):
            moves.add(u);x[u]^=1
            if branch(future):return True
            moves.remove(u);x[u]^=1
        return False
    hit=branch(start)
    if hit:assert all(good(t,x) for t in F)
    return x if hit else None,dict(tries=nodes,bad=len(start),changes=len(moves) if hit else None)


def descent(n,F,x):
    """Strictly reduce the number of monochromatic triples, with deterministic ties."""
    if x is None:return None,0
    from heapq import heapify,heappop,heappush
    z=x[:];occ=[[] for _ in range(n)]
    for a,b,c in F:
        for u,v,w in ((a,b,c),(b,a,c),(c,a,b)):occ[u].append((v,w))
    def gain(u):
        return sum(1 if z[u]==z[v] else -1 for v,w in occ[u] if z[v]==z[w])
    heap=[(-gain(i),i) for i in range(n)];heapify(heap)
    moves=0
    while heap:
        w,i=heappop(heap)
        if w>=0:break
        if gain(i)!=-w:continue
        z[i]^=1;moves+=1
        for v in {j for row in occ[i] for j in row}|{i}:heappush(heap,(-gain(v),v))
    assert moves<=len(F)
    return z,moves

