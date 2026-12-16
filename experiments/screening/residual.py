"""Check a signed substitution by solving the remaining not-all-equal constraints."""
from collections import defaultdict,Counter,deque
from itertools import combinations

class Parity:
    def __init__(self,n):
        self.p=list(range(n+1))
    def find(self,i):
        s=1 if i>0 else -1
        i=abs(i)
        path=[]
        while self.p[i]!=i:
            path.append((i,s))
            j=self.p[i]
            if j<0:s=-s
            i=abs(j)
        for j,a in path:self.p[j]=i*a*s
        return i*s
    def oppose(self,a,b):
        a=self.find(a);b=self.find(b)
        if abs(a)==abs(b):return a!=b
        if abs(a)<abs(b):a,b=b,a
        self.p[abs(a)]=-b if a>0 else b
        return True

def bit(u,values):
    return values[abs(u)] ^ int(u<0)

def reduce_rows(F,mapping):
    P=Parity(max(map(abs,mapping)))
    rows=[tuple(mapping[v] for v in t) for t in F];joins=0
    while True:
        todo=set();change=False
        for t in rows:
            a,b,c=(P.find(j) for j in t)
            if a==-b or a==-c or b==-c:continue
            if a==b==c:return P,None,joins
            if a==b or b==c or a==c:
                if not P.oppose(a,c if a!=c else b):raise ValueError("Inconsistent contraction")
                joins+=1;change=True
                continue
            r=sorted((a,b,c),key=abs)
            if r[0]<0:r=[-v for v in r]
            todo.add(tuple(r))
        rows=sorted(todo)
        if not change:return P,rows,joins

def peel(rows):
    inc=defaultdict(set)
    for j,t in enumerate(rows):
        for u in t:inc[abs(u)].add(j)
    queue=deque(sorted(i for i in inc if len(inc[i])==1))
    out=set();steps=[]
    while queue:
        i=queue.popleft()
        if len(inc[i])!=1:continue
        j=next(iter(inc[i]));out.add(j)
        pivot=next(v for v in rows[j] if abs(v)==i)
        other=next(v for v in rows[j] if abs(v)!=i)
        steps.append((pivot,other))
        for v in rows[j]:
            a=abs(v);inc[a].remove(j)
            if len(inc[a])==1:queue.append(a)
    return [t for j,t in enumerate(rows) if j not in out],steps

def simplify(n,F,mapping):
    P,rows,joins=reduce_rows(F,mapping)
    info=dict(merges=joins,left=None,leaves=None,core=None,active=None)
    if rows is None:return P,None,[],info
    core,steps=peel(rows)
    info.update(left=len(rows),leaves=len(steps),core=len(core),active=len({abs(v) for t in core for v in t}))
    return P,core,steps,info

def expand(F,mapping,P,steps,values):
    v=defaultdict(int,values)
    for a,b in reversed(steps):
        v[abs(a)]=bit(b,v)^int(a>0)
    x=[bit(P.find(u),v) for u in mapping]
    if not all(0<x[a]+x[b]+x[c]<3 for a,b,c in F):raise RuntimeError('Invalid expansion')
    return x


def sparse(rows):
    # Alternating paths from free variables after a maximum row-variable matching.
    match={};assigned={}
    for j in range(len(rows)):
        parent={j:None};queue=[j];found=False
        for i in queue:
            for w in rows[i]:
                u=abs(w)
                if u not in match:
                    while i!=None:
                        prev=assigned.get(i)
                        match[u]=i;assigned[i]=u
                        u=prev;i=parent[i]
                    found=True;break
                k=match[u]
                if k not in parent:
                    parent[k]=i;queue.append(k)
            if found:break
    inc=defaultdict(list)
    for j,row in enumerate(rows):
        for v in row:inc[abs(v)].append(j)
    queue=sorted(set(inc)-set(match));out=set();steps=[]
    for i in queue:
        for j in inc[i]:
            if j in out:continue
            out.add(j);v=assigned[j]
            assert v!=i
            a=next(w for w in rows[j] if abs(w)==v)
            b=next(w for w in rows[j] if abs(w)==i)
            steps.append((a,b));queue.append(v)
    return [t for j,t in enumerate(rows) if j not in out],steps[::-1]
def components(rows):
    inc=defaultdict(list)
    for j,t in enumerate(rows):
        for v in t:inc[abs(v)].append(j)
    seen=set()
    for i in range(len(rows)):
        if i in seen:continue
        seen.add(i);ix=[i]
        for j in ix:
            for u in rows[j]:
                for k in inc[abs(u)]:
                    if k not in seen:seen.add(k);ix.append(k)
        yield [rows[j] for j in ix]

def cover(rows):
    # Deterministic maximal-frequency cover of remaining triples.
    from heapq import heapify,heappop,heappush
    inc=defaultdict(set)
    for i,row in enumerate(rows):
        for u in row:inc[abs(u)].add(i)
    todo=[(-len(s),v) for v,s in inc.items()]
    heapify(todo);pick=[]
    while todo:
        w,v=heappop(todo)
        if -w!=len(inc[v]) or w==0:continue
        pick.append(v)
        for i in list(inc[v]):
            for u in rows[i]:
                s=inc[abs(u)];s.remove(i)
                if s:heappush(todo,(-len(s),abs(u)))
    return pick


def binary(clauses):
    # Implication graph on signed IDs. A unit is represented by (u,u).
    out=defaultdict(list);rev=defaultdict(list);vertices=set()
    for a,b in clauses:
        for i,j in ((-a,b),(-b,a)):
            out[i].append(j);rev[j].append(i);vertices.update([i,j])
    order=[];seen=set()
    for root in sorted(vertices):
        if root in seen:continue
        stack=[(root,False)]
        while stack:
            a,pop=stack.pop()
            if pop:order.append(a);continue
            if a in seen:continue
            seen.add(a);stack.append((a,True))
            for b in out[a]:
                if b not in seen:stack.append((b,False))
    idx={}
    for rank,x in enumerate(reversed(order)):
        if x in idx:continue
        idx[x]=rank;stack=[x]
        for i in stack:
            for j in rev[i]:
                if j not in idx:idx[j]=rank;stack.append(j)
    if any(idx[a]==idx[-a] for a in vertices):return None
    return {a:int(idx[a]>idx[-a]) for a in vertices if a>0}

def complete(rows,hit):
    # Global complement symmetry within a signed NAE component halves the trials.
    from itertools import product
    known=set(hit);types=[]
    for row in rows:
        a=tuple(u for u in row if abs(u) in known)
        b=tuple(u for u in row if abs(u) not in known)
        if not a:raise ValueError('Uncovered triple')
        types.append((a,b))
    types.sort(key=lambda p:len(p[1]))
    calls=0
    for count,y in enumerate(product((0,1),repeat=len(hit)-1),1):
        z=dict(zip(hit,(0,)+y));clauses=[]
        for a,b in types:
            t=bit(a[0],z)
            if any(bit(u,z)!=t for u in a[1:]):continue
            if not b:break
            d=1-2*t
            clauses.append((d*b[0],d*b[-1]))
        else:
            calls+=1;other=binary(clauses)
            if other is None:continue
            z.update(other)
            for row in rows:
                for u in row:z.setdefault(abs(u),0)
            assert all(0<sum(bit(u,z) for u in r)<3 for r in rows)
            return z,count,calls
    return None,count,calls

