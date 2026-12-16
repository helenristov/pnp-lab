"""Finite check for the sharp 30-star bound. Only the generator supplies the rows."""
from itertools import product
from collections import Counter
from functools import lru_cache
from pathlib import Path
from data import weave
import sys

def check():
    base=weave(1,0)
    inner=base[:12]
    assert all([(u-12*i,v-12*i,w-12*i) for u,v,w in base[15*i:15*i+12]]==inner for i in range(8))
    # Delete every potentially inter-ring row, including fixed points.
    omitted=(14,29,44,59)
    rows=[row for i,row in enumerate(base) if (i>=120 or i%15>=12) and i not in omitted]
    assert len(rows)==28
    good=lambda x,t:0 in (x[t[0]],x[t[1]],x[t[2]]) and 1 in (x[t[0]],x[t[1]],x[t[2]])
    states=sorted([x for x in product((0,1,2),repeat=12) if all(good(x,t) for t in inner)],key=lambda x:-x.count(2))
    counts=Counter(x.count(2) for x in states)
    assert counts=={0:120,1:240,2:168,3:48,4:6}
    R=[[] for _ in range(8)]
    for t in rows:R[max(v//12 for v in t)].append(tuple(divmod(v,12) for v in t))
    visits=Counter();hits=[]
    @lru_cache(None)
    def options(budget,conditions):
        return [(x,4-x.count(2)) for x in states if 4-x.count(2)<=budget and
                all(all(w in {x[i] for i in idx} for w in need) for idx,need in conditions)]
    def rec(path,budget):
        d=len(path);visits[d]+=1
        if d==8:
            x=sum(path,())
            assert all(good(x,t) for j,t in enumerate(base) if j not in omitted)
            hits.append(x);return
        # For a completed triple require both fixed values. Future rows are unconstrained.
        cond=[]
        for row in R[d]:
            prev={path[v][k] for v,k in row if v<d}
            need=tuple(sorted({0,1}-prev))
            here=tuple(k for v,k in row if v==d)
            if len(need)>len(here):return
            if need:cond.append((here,need))
        for x,cost in options(budget,tuple(cond)):rec(path+[x],budget-cost)
    rec([],2)
    assert len(set(hits))==len(hits)==8 and all(x.count(2)==30 for x in hits)
    # In each possible cross-ring row the local A and C are always fixed opposite.
    for x in hits:
        for index in omitted:
            a,b,c=base[index];assert {x[a],x[c]}=={0,1}
    summary=['One twelve-variable block, counts by stars 0 through 4',str([counts[i] for i in range(5)]),
        'Surviving prefixes at depths 0 through 8 with total loss at most two',str([visits[i] for i in range(9)]),
        'All eight relaxed maxima have 30 stars and satisfy every possible cross-ring wiring.']
    summary+=[''.join('01*'[v] for v in x) for x in hits]
    return '\n'.join(summary)+'\n'
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    s=check()
    if len(sys.argv)>1:(Path(sys.argv[1])/'upper.txt').write_text(s)
    print(s)

