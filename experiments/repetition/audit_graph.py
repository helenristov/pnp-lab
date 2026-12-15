"""Independent bit-mask search over all small labeled graphs.

For every cap and starting vertex compare the fast finder with a scan of
all connected subsets. For every pair of legal moves check the diamond.
Exhaust every possible move order for n <= 5, merging identical states.
"""
from itertools import combinations
from functools import lru_cache
from pathlib import Path
import argparse,csv
from blocks import small_from


def vertices(x):
    while x:
        z=x&-x
        yield z.bit_length()-1
        x^=z


def legal(g,live):
    ans={}
    u=live
    while u:
        found=u&-u
        rest=found
        near=0
        while rest:
            z=rest&-rest
            rest^=z
            adj=g[z.bit_length()-1]
            near|=adj
            rest|=adj&u&~found
            found|=rest
        outside=near&~u
        if found==u and outside.bit_count()<=2:
            ans[u]=outside
        u=(u-1)&live
    return ans


def erase(g,u,s):
    return tuple(0 if u>>i&1 else ((a&~u)|(s&~(1<<i) if s>>i&1 else 0))
                 for i,a in enumerate(g))


@lru_cache(None)
def finish(g,live,k):
    leaves=set()
    for u,s in legal(g,live).items():
        if u.bit_count()<=k:
            leaves.add(finish(erase(g,u,s),live^u,k))
    assert len(leaves)<=1
    return leaves.pop() if leaves else (g,live)


def audit(n):
    edges=list(combinations(range(n),2))
    full=(1<<n)-1
    pairs=tests=subsets=plans=0
    for code in range(1<<len(edges)):
        g=[0]*n
        for bit in vertices(code):
            x,y=edges[bit]
            g[x]|=1<<y
            g[y]|=1<<x
        g=tuple(g)
        base=legal(g,full)
        subs={u:erase(g,u,s) for u,s in base.items()}
        moves={u:legal(subs[u],full^u) for u in base}
        subsets+=len(base)
        for a,b in combinations(base,2):
            x,y=b&~a,a&~b
            p,q=subs[a],subs[b]
            if x:
                assert x in moves[a]
                p=erase(p,x,moves[a][x])
            if y:
                assert y in moves[b]
                q=erase(q,y,moves[b][y])
            assert p==q
            pairs+=1
        adj={i:set(vertices(x)) for i,x in enumerate(g)}
        for i in range(n):
            smallest=min(u.bit_count() for u in base if u>>i&1)
            for k in range(1,n+1):
                ans=small_from(adj,i,k)
                assert (ans is not None)==(smallest<=k)
                if ans is not None:
                    assert i in ans and len(ans)<=k and sum(1<<j for j in ans) in base
                tests+=1
        if n<=5:
            for k in range(1,n+1):
                finish(g,full,k)
                plans+=1
    finish.cache_clear()
    return dict(n=n,graphs=1<<len(edges),moves=subsets,pairs=pairs,seed_tests=tests,
                all_orders=plans)


if __name__=='__main__':
    if not __debug__:raise SystemExit('Use assertions')
    cli=argparse.ArgumentParser()
    cli.add_argument('--out',type=Path,default=Path('rerun'))
    a=cli.parse_args()
    a.out.mkdir(exist_ok=True,parents=True)
    with (a.out/'graphs.csv').open('w',newline='') as out:
        for i in range(1,7):
            row=audit(i)
            if i==1:
                tab=csv.DictWriter(out,fieldnames=list(row),lineterminator='\n')
                tab.writeheader()
            tab.writerow(row)
            print(row,flush=True)
