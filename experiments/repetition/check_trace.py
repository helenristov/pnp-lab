"""Independent small-trace verifier. Use with the default contraction.

Uses literal resolution instead of the clause graph, truth tables instead of
the local integer masks, and direct reachability instead of the SCC solver.
No calls to the planner, matcher, or solver. Keep assertions enabled.
"""
from collections import Counter,defaultdict
from itertools import product
from pathlib import Path
import json,sys
from cnf import read,validate


def normalized(rows):
    return {tuple(sorted(r)) for r in rows}


def resolution(f):
    counts=Counter(x for row in f for x in row)
    marked=sorted(x for x in counts if x>0 and counts[x]==counts[-x]==1)
    active={j:set(row) for j,row in enumerate(f)}
    occ=defaultdict(set)
    for j,c in active.items():
        for t in c:occ[t].add(j)
    newest=len(f)
    for x in marked:
        left,right=occ[x].copy(),occ[-x].copy()
        assert len(left)<=1 and len(right)<=1
        merged=set()
        for j in left|right:
            c=active.pop(j)
            merged.update(c)
            for t in c:occ[t].discard(j)
        if left and right:
            merged.difference_update((x,-x))
            if any(-t in merged for t in merged):
                continue
            active[newest]=merged
            for t in merged:occ[t].add(newest)
            newest+=1
    return normalized(active.values())


def holds(rows,x):
    return all(any(x[abs(t)-1]==int(t>0) for t in row) for row in rows)


def contradiction(rows):
    edge=defaultdict(set)
    for c in rows:
        if not c:return True
        assert len(c)<=2
        edge[-c[0]].add(c[-1])
        edge[-c[-1]].add(c[0])
    def path(x):
        seen={x}
        todo=[x]
        while todo:
            for y in edge.get(todo.pop(),()):
                if y not in seen:
                    seen.add(y)
                    todo.append(y)
        return -x in seen
    return any(path(i) and path(-i) for i in {abs(x) for x in edge})


def check(n,f,report):
    validate(n,f)
    result=report['result']
    assert result['status'] in ('SAT','UNSAT')
    live=resolution(f)
    known={}
    gone=set()
    steps=report['steps']
    for item in steps[:-1]:
        u=item['private']
        s=item['boundary']
        assert len(set(u+s))==len(u)+len(s) and len(s)<=2 and 0<len(u)<=result['cap']
        assert all(1<=i<=n and i not in gone for i in u+s)
        gone.update(u)
        private=set(u)
        region={r for r in live if any(abs(x) in private for x in r)}
        assert region==normalized(item['clauses'])
        assert all(abs(x) in private or abs(x) in s for row in region for x in row)
        live-=region
        tables=item['table']
        assert len(tables)==2**len(s)
        for state,line in zip(product((0,1),repeat=len(s)),tables,strict=True):
            assert state==tuple(line['boundary_values'])
            fix=dict(zip(s,state))
            names={i:j+1 for j,i in enumerate(u)}
            rows=normalized(tuple((1 if x>0 else -1)*names[abs(x)] for x in row if abs(x) in private)
                  for row in region if not any(abs(x) in fix and fix[abs(x)]==int(x>0) for x in row))
            assert rows==normalized(line['local_clauses'])
            event=line['action']
            key=line['local_key']
            if key is not None:
                assert len(key)==len(u) and set(key)<={0,1} and holds(rows,key)
            if event[0]=='fresh':
                assert event[1] not in known
                if key is None:
                    assert not any(holds(rows,x) for x in product((0,1),repeat=len(u)))
                known[event[1]]=len(u),rows,key is not None
            elif event[0]=='reuse':
                k,original,possible=known[event[1]]
                perm=event[2]
                assert k==len(u) and sorted(map(abs,perm))==list(range(1,k+1))
                assert possible==(key is not None)
                assert rows==normalized([(perm[x-1] if x>0 else -perm[-x-1]) for x in c] for c in original)
            elif event[0]=='free':
                assert not rows and key is not None
            elif event[0]=='clash':
                assert () in rows and key is None
            else:
                raise AssertionError('Unknown action')
            if key is None:
                live.add(tuple(sorted(-x if b else x for x,b in zip(s,state))))
    assert live==normalized(steps[-1]['residual']) and all(len(c)<=2 for c in live)
    if result['status']=='UNSAT':
        assert contradiction(live)
    else:
        w=result['key']
        assert len(w)==n and set(w)<={'0','1'} and holds(f,tuple(map(int,w)))
        assert not contradiction(live)
    return result['status']


if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions')
    if len(sys.argv)!=3:raise SystemExit('python check_trace.py formula.cnf log.json')
    print('Verified',check(*read(sys.argv[1]),json.loads(Path(sys.argv[2]).read_text())))
