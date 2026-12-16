"""Independent checkers. No imports from the algebraic or transfer solvers."""
from itertools import product,combinations
from collections import defaultdict
from random import Random

def valid(F,x):
    return all(1<=x[i]+x[j]+x[k]<=2 for i,j,k in F)

def check_product(n,F,trace,answer):
    """Check all combinations relevant to each clause, never the Cartesian product globally."""
    assert len(answer)==n and all(t in (0,1) for t in answer)
    allvars=set();domains=[];mapping={};parts=trace['parts']
    assert len(parts)==len(trace['allowed'])==len(trace['chosen'])
    for component,part in enumerate(parts):
        ids=part['vertices']
        assert len(ids)==len(set(ids)) and allvars.isdisjoint(ids)
        allvars.update(ids)
        for i in ids:mapping[i]=component
        domain=[]
        for ix in trace['allowed'][component]:
            assert 0<=ix<len(part['options'])
            cand=part['options'][ix];s=cand['base']
            assert set(s)<={'0','1'} and len(s)==len(ids)
            local=dict(zip(ids,map(int,s)))
            for j in cand['flips']:local[j]=1-local[j]
            domain.append(local)
            if ix==trace['chosen'][component]:assert all(answer[i]==b for i,b in local.items())
        assert domain and trace['chosen'][component] in trace['allowed'][component]
        domains.append(domain)
    assert allvars==set(range(n))
    for triple in F:
        parts=sorted(set(mapping[i] for i in triple))
        assert len(parts)<=2
        r={u:j for j,u in enumerate(parts)}
        for sel in product(*(domains[u] for u in parts)):
            assert sum(sel[r[mapping[i]]][i] for i in triple) in (1,2)
    assert valid(F,answer)

def check_wide(n,F,trace):
    """Allow *any* listed repair in each of two single-repair alternatives.
    Check every triple on every assignment of the components it sees."""
    domains=[];owner={};h=n//96
    assert n==96*h and len(trace['parts'])==h
    for j,z in enumerate(trace['parts']):
        ids=z['vertices'];dom=[]
        assert len(ids)==96
        for v in ids:
            assert v not in owner
            owner[v]=j
        for o in z['options']:
            if len(o['flips'])!=1:continue
            assert len(o['possible'])==1 and len(o['possible'][0])==3
            for i in o['possible'][0]:
                x=dict(zip(ids,map(int,o['base'])))
                x[i]=1-x[i];dom.append(x)
        assert len({tuple(y[i] for i in ids) for y in dom})==len(dom)==6
        domains.append(dom)
    assert set(owner)==set(range(n))
    for a,b,c in F:
        parts=sorted(set(owner[i] for i in (a,b,c)))
        assert len(parts)<=2
        r={u:j for j,u in enumerate(parts)}
        for x in product(*(domains[u] for u in parts)):
            assert 0<sum(x[r[owner[v]]][v] for v in (a,b,c))<3
    return 6**h

def brute(n,F):
    """Count keys by direct branching and unit propagation. Intended for small inputs."""
    occ=[[] for _ in range(n)]
    for t in F:
        for i in t:occ[i].append(t)
    def walk(x,todo):
        while todo:
            i,c=todo.pop()
            if i in x:
                if x[i]!=c:return 0
                continue
            x[i]=c
            for t in occ[i]:
                a=[j for j in t if j in x]
                if len(a)==3 and x[a[0]]==x[a[1]]==x[a[2]]:return 0
                if len(a)==2 and x[a[0]]==x[a[1]]:
                    w=next(j for j in t if j not in x);todo.append((w,1-x[a[0]]))
        if len(x)==n:return 1
        u=max((i for i in range(n) if i not in x),key=lambda i:sum(len([j for j in a if j in x]) for a in occ[i]))
        return walk(x.copy(),[(u,1)])+walk(x,[(u,0)])
    return 2*walk({},[(0,0)])

def reference(n,F,limit=200000):
    """Independently find one key, or finish a search tree. Budget exhaustion gives OPEN."""
    occ=[[] for _ in range(n)]
    for t in F:
        for i in t:occ[i].append(t)
    used=0
    def walk(state,pending):
        nonlocal used
        used+=1
        if used>limit:raise TimeoutError()
        while pending:
            i,v=pending.pop()
            if state[i]!=-1:
                if state[i]!=v:return None
                continue
            state[i]=v
            for t in occ[i]:
                u,w=[j for j in t if j!=i]
                if state[u]==state[w]==v:return None
                if state[u]==v:pending.append((w,1-v))
                if state[w]==v:pending.append((u,1-v))
        if -1 not in state:return state
        score=[0]*n;pref=[0]*n
        for a,b,c in F:
            v=state[a]+state[b]+state[c]
            for t,i,j in [(a,b,c),(b,a,c),(c,a,b)]:
                if state[t]!=-1:continue
                if state[i]+state[j]==-2:continue
                score[t]+=1;pref[t]+=1 if v==-2 else -1
        u=max((i for i in range(n) if state[i]<0),key=lambda j:score[j])
        v=int(pref[u]>0)
        return walk(state[:],[(u,v)]) or walk(state,[(u,1-v)])
    try:y=walk([-1]*n,[(0,1)])
    except TimeoutError:return 'OPEN',None,used
    if y:
        assert valid(F,y)
        return 'SAT',y,used
    return 'UNSAT',None,used

def localrank():
    """Dense field check of the 12-column block, separately from integer masks."""
    M=[0,2,3,1]
    rows=[{i,4+j,8+(i^j)} for i in range(4) for j in range(4) if j!=M[i]]
    mat=[[int(i in S) for i in range(12)] for S in rows]
    k=0
    for v in range(12):
        h=next((a for a in range(k,12) if mat[a][v]),None)
        if h is None:continue
        mat[k],mat[h]=mat[h],mat[k]
        if mat[k][v]==2:mat[k]=[(2*t)%3 for t in mat[k]]
        for i in range(12):
            if i==k:continue
            mat[i]=[(t-mat[i][v]*w)%3 for t,w in zip(mat[i],mat[k])]
        k+=1
    assert k==10
    return mat

def check_transfer(maximum,ks):
    """Independent all-start walk count using tuples and direct NAE predicates.
    No lane symmetry, bit masks or transition data from the main counter."""
    colors=[v for v in product((0,1),repeat=3) if 0<sum(v)<3]
    states=list(product(colors,repeat=3))
    index={x:i for i,x in enumerate(states)}
    nexts=[[index[(b,c,d)] for d in colors if all(0<sum(t)<3 for t in zip(a,b,d))] for a,b,c in states]
    values={k:[0,0,0] for k in ks}
    for i,s in enumerate(states):
        end=[index[tuple(tuple(a[j] for j in p) for a in s)] for p in ((0,1,2),(1,0,2),(1,2,0))]
        u=[0]*216;u[i]=1
        for k in range(1,maximum+1):
            v=[0]*216
            for j,w in enumerate(u):
                if w:
                    for z in nexts[j]:v[z]+=w
            if k in values:
                for b in range(3):values[k][b]+=v[end[b]]
            u=v
    return values

