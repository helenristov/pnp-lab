"""Discover one incidence exchange near a three-lane ring and count the ACTUAL keys.
When a template is recovered, values at both exchanged dials are conditioned on. The
new triples use those values. Every other test remains in place."""
from collections import defaultdict
from itertools import combinations,product
from algebra import graph,good
from transfer import recognize,predicted,action

TARGET=(1,1,2,2,3,3,4,4)

def restore(n,F):
    """Fast filter for three-lane rings with k>=10. Both overlapping and
    disjoint row pairs are eligible. The final equality check is essential."""
    if n%3 or n<30 or len(F)*3!=4*n:return None,0
    adj=graph(n,F)
    if any(len(a)!=8 for a in adj):return None,0
    a=[sum(1<<i for i in s) for s in adj]
    def profile(i):return tuple(sorted((a[i]&a[j]).bit_count() for j in adj[i]))
    bad=[i for i in range(n) if profile(i)!=TARGET]
    if len(bad)>54:return None,0
    # A wrong profile must be changed at the vertex or one of its neighbours.
    fixed=0 if not bad else (1<<bad[0])|a[bad[0]]
    rows=[sum(1<<i for i in t) for t in F];work=0
    for l,r in combinations(range(len(F)),2):
        common=rows[l]&rows[r]
        if fixed and not fixed&(rows[l]|rows[r]):continue
        for i in F[l]:
            if (common>>i)&1:continue
            L=rows[l]^common^(1<<i)
            for j in F[r]:
                if (common>>j)&1:continue
                R=rows[r]^common^(1<<j)
                if (a[j]&L) or (a[i]&R):continue
                work+=1
                change=L|R;p=(1<<i)|(1<<j)
                # i has its changed neighbours replaced. Its profile can be tested first.
                h=a[i]^change
                vals=[(h&(a[z]^change if z==j else a[z])).bit_count() for z in adj[i] if not (L>>z)&1]
                vals.extend((h&(a[z]^p)).bit_count() for z in F[r] if (R>>z)&1)
                if tuple(sorted(vals))!=TARGET:continue
                h=a[j]^change
                vals=[(h&(a[z]^change if z==i else a[z])).bit_count() for z in adj[j] if not (R>>z)&1]
                vals.extend((h&(a[z]^p)).bit_count() for z in F[l] if (L>>z)&1)
                if tuple(sorted(vals))!=TARGET:continue
                G=list(F)
                G[l]=tuple(j if z==i else z for z in F[l])
                G[r]=tuple(i if z==j else z for z in F[r])
                layout=recognize(n,G)
                if layout is not None:return layout,work
    return None,work

def exact_changed(n,F,layout):
    order,perm=layout;k=n//3
    base=predicted(order,perm)
    actual={tuple(sorted(t)) for t in F}
    deleted=base-actual;added=actual-base
    assert len(actual)==len(F) and 0<len(added)==len(deleted)<=2
    assert len(added)==2
    replacements={}
    unused=sorted(added)
    for d in sorted(deleted):
        new=next(a for a in unused if len(set(d)&set(a))==2)
        unused.remove(new)
        x,=set(d)-set(new);y,=set(new)-set(d)
        replacements[d]=(x,y)
    s,t=sorted(x for x,y in replacements.values())
    assert {v for v in replacements.values()}=={(s,t),(t,s)}
    # Shift the traversal to put the first conditioned variable in the first column.
    offset=order.index(s)%k
    def label(i,j):
        return order[(perm[j] if i+offset>=k else j)*k+(i+offset)%k]
    def permute(a):return sum(((a>>perm[j])&1)<<j for j in range(3))
    total=0;key=None
    for b in (0,1): # complement handles s=1
        pin={s:0,t:b}
        available=[];special=defaultdict(list)
        for i in range(k):
            vert=[label(i,j) for j in range(3)]
            xyz=tuple(sorted(vert))
            candidates=[]
            for c in range(8):
                actual={v:(c>>j)&1 for j,v in enumerate(vert)}
                if any(v in pin and pin[v]!=y for v,y in actual.items()):continue
                if xyz in replacements:
                    old,new=replacements[xyz];actual[old]=pin[new]
                if 0<sum(actual.values())<3:candidates.append(c)
            available.append(candidates)
            for j in range(3):
                row=[label(i+d,j) for d in (0,1,3)]
                dr=tuple(sorted(row))
                if dr in replacements:
                    old,new=replacements[dr];special[i].append((j,row.index(old),pin[new]))
        if any(not row for row in available):continue
        # Only two of the original row tests can change. Cache the allowed next masks.
        allowed={}
        for i in range(k):
            table={}
            mods=tuple(special[i])
            for u,v in product(range(8),repeat=2):
                ok=[]
                for w in range(8):
                    ac=[u,v,w]
                    for j,z,bit in mods:ac[z]=(ac[z]&~(1<<j))|(bit<<j)
                    if not ac[0]&ac[1]&ac[2] and ac[0]|ac[1]|ac[2]==7:ok.append(w)
                table[u,v]=set(ok)
            allowed[i]=table
        for start in product(*available[:3]):
            goal=tuple(map(permute,start))
            cur={start:1};parents=[]
            for i in range(k):
                nxt={};links={}
                ds=set(available[i+3]) if i+3<k else {goal[i+3-k]}
                for (u,v,w),amt in cur.items():
                    for d in sorted(ds & allowed[i][u,v]):
                        name=(v,w,d)
                        nxt[name]=nxt.get(name,0)+amt
                        if key is None:links[name]=u
                cur=nxt
                if key is None:parents.append(links)
                if not cur:break
            if goal not in cur:continue
            total+=2*cur[goal]
            if key is None:
                key=[0]*n;state=goal
                for i in range(k-1,-1,-1):
                    u=parents[i][state];state=(u,state[0],state[1])
                    for j in range(3):key[label(i,j)]=(u>>j)&1
                assert state==start and all(good(t,key) for t in F)
    return total,key,2

def solve(n,F):
    layout,work=restore(n,F)
    info=dict(screened=work,count=None,pins=None)
    if layout is None:return 'OPEN',None,info
    count,key,pins=exact_changed(n,F,layout)
    info.update(count=count,pins=pins,layout=layout)
    return 'SAT' if count else 'UNSAT',key,info

