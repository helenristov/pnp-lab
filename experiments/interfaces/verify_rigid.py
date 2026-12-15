"""Second checker for the archive obstruction. Signed sets, no bit-vector propagation."""
import csv,json
from collections import deque
from itertools import permutations
from pathlib import Path
from archive import cases
from bounds import check as check_minor


def verify(n,f,r):
    ids=range(1,n+1)
    literals={b for i in ids for b in (i,-i)}
    adj={v:set() for v in literals}
    assert all(len(c)==len(set(map(abs,c)))==3 for c in f)
    for c in f:
        for x,y in permutations(c,2):
            adj[x].add(y)
    def bar(a):return {-x for x in a}
    dom={}
    for x in ids:
        ban={abs(y) for y in adj[x]|adj[-x]}
        dom[x]=frozenset(y for y in literals if abs(y) not in ban and y!=-x)
        dom[-x]=bar(dom[x])
    def propagate(d,stack):
        stack=deque(stack)
        while stack:
            x=stack.popleft()
            possible=set().union(*(adj[v] for v in d[x]))
            for y in adj[x]:
                a=d[y]&possible
                if not a:return False
                if a!=d[y]:
                    d[y]=a
                    d[-y]=bar(a)
                    stack.extend([y,-y])
        return True
    assert propagate(dom,list(literals))
    for index,mask in json.loads(r['log']):
        x=index+1
        bad={v for v in literals if (int(mask,16)>>(2*abs(v)-2+(v<0)))&1}
        assert bad<=dom[x] and x not in bad
        for a in bad:
            y=abs(a)
            tmp=dom.copy()
            tmp[x],tmp[-x],tmp[y],tmp[-y]={a},{-a},{y},{-y}
            assert not propagate(tmp,[x,-x,y,-y])
        dom[x]=dom[x]-bad
        dom[-x]=bar(dom[x])
        assert propagate(dom,[x,-x])
    free=[x for x in ids if dom[x]!={x}]
    assert all(i in dom[i] for i in ids)
    if free:
        assert free==[int(r['final_variable'])]
        x=free[0]
        src={frozenset(c) for c in f}
        for y in literals-{x,-x}:
            def move(c):return frozenset(y if a==x else -y if a==-x else a for a in c)
            assert any(move(c) not in src for c in src)
    assert int(r['fixed'])==n


def run(out,repo):
    with (out/'rigidity.csv').open() as src:
        proofs={r['case']:r for r in csv.DictReader(src)}
    count=0
    with (out/'widths.csv').open() as src:
        for (name,_,n,f,_),a in zip(cases(repo),csv.DictReader(src),strict=True):
            assert name==a['case']
            if a['verdict']!='proved above cap':continue
            moves=[tuple(map(int,p.split('>'))) for p in a['minor'].split()]
            assert check_minor(f,moves)==int(a['lower'])>int(a['cap'])
            verify(n,f,proofs.pop(name))
            count+=1
    assert not proofs and count==2046
    print('Obstructions checked',count,flush=True)


if __name__=='__main__':
    import argparse
    if not __debug__:raise SystemExit('Enable assertions')
    p=argparse.ArgumentParser()
    p.add_argument('--repo',type=Path,required=True)
    p.add_argument('--out',type=Path,default=Path('data'))
    opts=p.parse_args()
    run(opts.out,opts.repo)
