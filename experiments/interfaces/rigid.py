"""Prove rigidity for the literal substitution rule via necessary pair supports.
Each failed root value is a contradiction independent of the SAT answer.
"""
from itertools import permutations
from collections import deque
from functools import lru_cache


def bits(s):
    while s:
        a=s&-s
        yield a.bit_length()-1
        s-=a


def last_options(n,f,i):
    # Exhaust the final variable when pair restrictions alone leave one free.
    rows={tuple(sorted(c)) for c in f}
    touched=[c for c in rows if i in map(abs,c)]
    opts=[]
    for a in range(-n,n+1):
        if a in (0,-i):continue
        if all(tuple(sorted(a if l==i else -a if l==-i else l for l in c)) in rows for c in touched):
            opts.append(a)
    return opts


def proof(n,f,record=False,roots=None):
    # Literal index 2i means +x_{i+1}, 2i+1 its complement.
    pairs=[set() for _ in range(2*n)]
    for c in f:
        for x,y in permutations(c,2):pairs[2*abs(x)-2+(x<0)].add(2*abs(y)-2+(y<0))
    adj=[sum(1<<b for b in t) for t in pairs]
    even=((1<<(2*n))-1)//3
    def neg(d):
        return ((d&even)<<1)|((d>>1)&even)
    # Candidates must fix their image. Adjacent dials cannot merge.
    start=[]
    for i in range(0,2*n,2):
        edge=adj[i]|adj[i+1]
        start.append((even*3)&~(edge|neg(edge)|(2<<i)))
    @lru_cache(maxsize=8192)
    def neighbors(d):
        t=0
        for v in bits(d):t|=adj[v]
        return t
    def ac(dom,roots):
        q=deque(roots)
        while q:
            i=q.popleft()
            for a in (2*i,2*i+1):
                allow=neighbors(dom[i] if a%2==0 else neg(dom[i]))
                inv=neg(allow)
                for b in pairs[a]:
                    j=b//2
                    now=dom[j]&(allow if not b%2 else inv)
                    if not now:return False
                    if now!=dom[j]:
                        dom[j]=now
                        q.append(j)
        return True
    order=sorted(range(n),key=lambda i:(-min(len(pairs[2*i]),len(pairs[2*i+1])),
                                       -len(pairs[2*i])-len(pairs[2*i+1]),i))
    trials=0
    logs=[]
    assert ac(start,order)
    for i in order[:roots]:
        if start[i].bit_count()==1:continue
        rejected=0
        for a in bits(start[i] & ~(1<<(2*i))):
            trials+=1
            d=start.copy()
            d[i]=1<<a
            d[a//2]=1<<(a&~1)
            if not ac(d,[i,a//2]):
                rejected|=1<<a
        start[i]&=~rejected
        if record:logs.append((i,hex(rejected)))
        if rejected:assert ac(start,[i])
    assert all(d&(1<<(2*i)) for i,d in enumerate(start))
    free=[i+1 for i,d in enumerate(start) if d.bit_count()>1]
    last=free[0] if len(free)==1 else 0
    if last and last_options(n,f,last)==[last]:
        free=[]
    return n-len(free),trials,logs,last


def run(out,repo):
    import csv,json
    from archive import cases
    from collections import Counter
    counts=Counter()
    with (out/'widths.csv').open(newline='') as w,(out/'rigidity.csv').open('w',newline='') as dst:
        writer=None
        for (name,fam,n,f,label),info in zip(cases(repo),csv.DictReader(w),strict=True):
            assert info['case']==name
            if info['verdict']!='proved above cap':continue
            fixed,trials,log,last=proof(n,f,True,roots=None if fam=='SATLIB' else 2)
            row=dict(case=name,family=fam,n=n,fixed=fixed,trials=trials,final_variable=last,
                     lower=info['lower'],cap=info['cap'],log=json.dumps(log,separators=(',',':')))
            counts[fam,fixed==n]+=1
            if writer is None:
                writer=csv.DictWriter(dst,fieldnames=row,lineterminator='\n')
                writer.writeheader()
            writer.writerow(row)
    print('rigidity',counts,flush=True)


if __name__=='__main__':
    import argparse
    from pathlib import Path
    if not __debug__:raise SystemExit('Enable assertions')
    p=argparse.ArgumentParser()
    p.add_argument('--repo',type=Path,required=True)
    p.add_argument('--out',type=Path,default=Path('rerun'))
    a=p.parse_args()
    run(a.out,a.repo)
