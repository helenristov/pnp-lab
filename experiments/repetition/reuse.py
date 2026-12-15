"""Signed CNF isomorphism proposals with a hard work limit.

Both cache hits and sign choices are checked against the complete clause set.
A miss costs time, never correctness. The local dials are numbered 1..n.
"""
from collections import Counter,defaultdict


def normal(rows):
    return tuple(sorted({tuple(sorted(c)) for c in rows}))


def fingerprint(n,f):
    signs=Counter(t for row in f for t in row)
    return (n,tuple(sorted(len(c) for c in f)),
            tuple(sorted((min(signs[x],signs[-x]),max(signs[x],signs[-x]))
                         for x in range(1,n+1))))


def renamed(f,p):
    return normal(tuple(p[x-1] if x>0 else -p[-x-1] for x in c) for c in f)


def verify_map(n,f,g,p):
    return sorted(map(abs,p))==list(range(1,n+1)) and renamed(f,p)==g


def transfer(key,p):
    if key is None:
        return None
    dest=[0]*len(p)
    for bit,x in zip(key,p,strict=True):
        dest[abs(x)-1]=bit^int(x<0)
    return tuple(dest)


def matching(n,f,g,limit=64):
    if f==g:
        return tuple(range(1,n+1)),0
    dom=tuple(range(1,n+1))
    lits=dom+tuple(-x for x in dom)
    def refine(a,b):
        def step(h,old,palette):
            near=defaultdict(list)
            for row in h:
                c=tuple(sorted(old[x] for x in row))
                for x in row:
                    near[x].append(c)
            d={}
            for x in lits:
                sig=old[x],old[-x],tuple(sorted(near[x]))
                d[x]=palette.setdefault(sig,len(palette))
            return d
        while True:
            palette={}
            u,v=step(f,a,palette),step(g,b,palette)
            if Counter(u.values())!=Counter(v.values()):
                return None
            if len(palette)==len(set(a.values())):
                return u,v
            a,b=u,v

    # A bounded depth-first search. Individualizing both signs is mandatory.
    stack=[(dict.fromkeys(lits,0),dict.fromkeys(lits,0))]
    steps=0
    while stack and steps<limit:
        a,b=stack.pop()
        steps+=1
        state=refine(a,b)
        if state is None:
            continue
        a,b=state
        index=defaultdict(list)
        for y in lits:
            index[b[y],b[-y]].append(y)
        opts={x:index[a[x],a[-x]] for x in dom}
        if any(not v for v in opts.values()):
            continue
        used=set()
        trial=[]
        for x in dom:
            y=next((j for j in opts[x] if abs(j) not in used),None)
            if y is None:
                break
            trial.append(y)
            used.add(abs(y))
        if len(trial)==n and verify_map(n,f,g,trial):
            return tuple(trial),steps
        choices=[x for x in dom if len(opts[x])>1]
        if not choices:
            continue
        x=min(choices,key=lambda t:(len(opts[t]),t))
        d=max(a.values())+1
        for y in reversed(opts[x]):
            stack.append((a|{x:d,-x:d+1},b|{y:d,-y:d+1}))
    return None,steps


def satisfied(f,key):
    return all(any(key[abs(x)-1]==int(x>0) for x in c) for c in f)


def brute(n,f):
    # Direct local enumeration. No oracle is used.
    masks=[(sum(1<<(x-1) for x in c if x>0),
            sum(1<<(-x-1) for x in c if x<0)) for c in f]
    for a in range(1<<n):
        if all(a&pos or (~a)&neg for pos,neg in masks):
            return tuple(a>>i&1 for i in range(n)),a+1
    return None,1<<n


class Reuse:
    def __init__(self,stats,enabled=True,limit=64):
        self.index=defaultdict(list)
        self.stats=stats
        self.enabled=enabled
        self.limit=limit

    def query(self,n,rows):
        f=normal(rows)
        s=self.stats
        if not f:
            s['trivial']+=1
            return (0,)*n,('free',)
        if () in f:
            s['trivial']+=1
            return None,('clash',)
        s['queries']+=1
        pool=self.index[fingerprint(n,f)]
        if self.enabled:
            for tag,example,w in reversed(pool[-12:]):
                p,steps=matching(n,example,f,self.limit)
                s['mapping_nodes']+=steps
                if p is None:
                    s['rejected']+=1
                    continue
                if not verify_map(n,example,f,p):
                    raise ValueError('Invalid certificate')
                key=transfer(w,p)
                if key is not None and not satisfied(f,key):
                    raise ValueError('Rejected mapped key')
                s['hits']+=1
                return key,('reuse',tag,p)
        key,tests=brute(n,f)
        if key is not None and not satisfied(f,key):
            raise ValueError('Invalid local key')
        s['local_trials']+=tests
        s['fresh']+=1
        tag=s['fresh']
        if self.enabled:
            pool.append((tag,f,key))
        return key,('fresh',tag,tests)
