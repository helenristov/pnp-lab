"""Check the placement and edit accounting of the 7m upper bound.
The seed clauses are unchanged. Check the induced clauses after fixing inactive
points to zero. No general Boolean satisfiability procedure is used.
"""
from collections import defaultdict, Counter
from itertools import product, combinations, permutations
from random import Random
if not __debug__:
    raise RuntimeError("Enable assertions")

def plan(F,where):
    # Edges are labeled by the twice-occurring variable. Read off a spanning
    # tree of each connected component, coloring its edges with three colors.
    graph=defaultdict(list)
    for x,seq in where.items():
        if len(seq)==2:
            i,j=seq
            graph[i].append((j,x))
            graph[j].append((i,x))
    merge={}
    invert=set()
    seen=set()
    for root in list(graph):
        if root in seen: continue
        tree=[[],[],[]]
        seen.add(root)
        comp=[root]
        incoming={root:-1}
        for v in comp:
            colors=iter(c for c in range(3) if c!=incoming[v])
            for w,x in graph[v]:
                if w not in seen:
                    seen.add(w)
                    comp.append(w)
                    incoming[w]=next(colors)
                    tree[incoming[w]].append(x)
        e=sum(len(graph[v]) for v in comp)//2
        if len(comp)==2 and e==3:
            # Indexed duplicate clauses were removed in prepare().
            v,x=next((v,-l) for v in comp for l in F[v] if l<0)
            merge[x]=0
            invert.update((v,l) for l in F[v] if l>0)
            continue
        if len(comp)==4 and e==6:
            labels={(v,w):x for v in comp for w,x in graph[v]}
            order=next(o for o in permutations(comp) if all((a,b) in labels for a,b in zip(o,o[1:])))
            selected=[[labels[order[0],order[1]],labels[order[2],order[3]]],
                      [labels[order[1],order[2]]]]
        else:
            selected=sorted(tree,key=len,reverse=True)[:2]
        assert 5*sum(map(len,selected))>=2*e
        for color,xs in enumerate(selected):
            for x in xs:merge[x]=color
    return merge,invert

def prepare(raw):
    normalized=[]
    for c in raw:
        assert len(c)<=3 and 0 not in c
        if any(-x in c for x in c): continue
        c=tuple(sorted(set(c),key=abs))
        if c not in normalized:normalized.append(c)
    return normalized

def evaluate(F,values):
    return all(any(values[abs(x)]==(x>0) for x in c) for c in F)

def check(raw,rigid=False):
    universe=sorted(set(abs(x) for c in raw for x in c))
    F=list(raw) if rigid else prepare(raw)
    where=defaultdict(list)
    for i,c in enumerate(F):
        assert len(set(map(abs,c)))==len(c)
        for x in c:where[abs(x)].append(i)
    unused=set(universe)-set(where)
    merge,inv=({},set()) if rigid else plan(F,where)
    rows=[]
    index=[{},{}]
    for i,c in enumerate(F):
        pair=[None]*3
        for x in c:
            if abs(x) in merge:
                j=merge[abs(x)]
                assert pair[j] is None
                pair[j]=x
        for x in c:
            if abs(x) not in merge:
                pair[pair.index(None)]=x
        ij=[]
        for j in (0,1):
            key=('pair',abs(pair[j])) if pair[j] and abs(pair[j]) in merge else ('slot',i)
            ij.append(index[j].setdefault(key,len(index[j])))
        rows.append((ij,pair))
    s=sum(len(seq)==2 for seq in where.values())
    # All raw formulas with the same m use the same geometry.
    slots=(5*len(raw)+1)//2
    k=max(3,(max(1,slots)-1).bit_length())
    assert len(F)+s+len(unused)<=slots<=1<<k
    d=1<<(2*k+2)
    A=lambda i:(1<<(2*k))+(i<<k)
    B=lambda j:(2<<(2*k))+j
    # signed coordinate p means its logical bit is X_p or its complement
    active={}
    clauses={}
    def put(c):
        a,b,z=line=tuple(sorted(map(abs,c)))
        assert 0<a<b<z<2*d and a^b==z and line not in clauses
        clauses[line]=tuple(c)
    for i,((a,b),row) in enumerate(rows):
        c=[]
        for l,h in zip(row,(A(a),B(b),A(a)^B(b))):
            if l is None:
                c.append(h)
                continue
            x=abs(l)
            signed=-x if (i,x) in inv else x
            assert active.setdefault(h,signed)==signed
            c.append(h if signed==l else -h)
        put(c)
    nxt=len(index[0])
    for x in sorted(unused|{x for x,v in where.items() if len(v)==2 and x not in merge}):
        assert nxt<1<<k and A(nxt) not in active
        active[A(nxt)]=x
        nxt+=1
    assert all(16<=h<d for h in active)
    assert all(x in active.values() for x in universe)
    for h,z in combinations(active,2):
        if h^z in active:assert tuple(sorted((h,z,h^z))) in clauses
    copies=defaultdict(list)
    for h,v in active.items():
        copies[abs(v)].append(h if v>0 else -h)
    for cycle in copies.values():
        if len(cycle)==1:continue
        assert len(cycle)>=3
        for p,q in zip(cycle,cycle[1:]+cycle[:1]):
            w=abs(p)^abs(q)
            assert w not in active
            put((-p,q,w))
    # All non-release changes have marker zero throughout. Each release
    # removes a distinct force involving two marker-one points.
    assert all(max(line)<d for line in clauses)
    count=len(active)+sum(any(x>0 for x in c) for c in clauses.values())
    if rigid:
        u=sum(len(seq)==1 for seq in where.values())
        assert count==7*len(F)+2*s-u-sum(all(x<0 for x in c) for c in F)
    else:
        assert count<=7*len(F)+len(unused)<=7*len(raw)
    if len(universe)<=9:
        for bits in product((False,True),repeat=len(universe)):
            vals=dict(zip(universe,bits))
            encoded=defaultdict(bool,{p:vals[abs(v)]==(v>0) for p,v in active.items()})
            assert evaluate(raw,vals)==evaluate(clauses.values(),encoded)
    return count

def witness(m):
    if m==1:return [(1,2,3)]
    if m==2:return [(-1,2,3),(1,-2,3)]
    if m==3:return [(1,2,3),(1,2,4),(3,4,5)]
    n=m-(m%2)
    edges=[(i,(i+1)%n) for i in range(n)]+[(i,i+n//2) for i in range(n//2)]
    if n!=m:
        a,b=edges.pop()
        edges.extend([(a,n),(n,b),(n,)])
    return [tuple(i for i,edge in enumerate(edges,1) if v in edge) for v in range(m)]

if __name__=="__main__":
    for m in range(1,33):
        w=witness(m)
        t=check(w,True)
        assert t==(4 if m==1 else 10*m-2*(m%2))
        z=check(w)
        if m<=6:print("m =",m,"rigid witness",t,"shared layout",z)
    for m in range(4,33):
        F=[tuple(1+(i+j)%m for j in range(3)) for i in range(m)]
        assert check(F,True)==7*m
    print("Rigid witnesses m=1..32 and degree-three examples m=4..32 passed")
    triples=list(product(*[(x,-x) for x in (1,2,3)]))
    for f in product(triples,repeat=2):check(f)
    for f in product(triples,repeat=4):check(f)
    print("All 64 ordered sign pairs and 4096 ordered four-clause lists on one support passed")
    rng=Random(90210)
    for i in range(600):
        n=rng.choice([3,4,6,8,10,20])
        F=[tuple(x*rng.choice([-1,1]) for x in rng.sample(range(1,n+1),3))
           for _ in range(rng.randrange(1,25))]
        check(F)
    for F in [[],[()],[(-1,1,2)],[(1,),(-1,2),(1,2,2)],[(1,-1,3),(-3,),(-2,1),(2,3)]]:
        check(F)
    print("600 fixed-seed cases and five boundary examples passed")
    print("PASS")
