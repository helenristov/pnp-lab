"""Direct, scalar verifier of a decided trace. No imports from the solver."""
import argparse,json
from itertools import product
from pathlib import Path
from cnf import read,validate


def verify(n,f,t):
    validate(n,f)
    assert len(t['rho'])==n
    img={i:x for i,x in enumerate(t['rho'],1)}
    for y in t['rho']:
        assert 1<=abs(y)<=n and img[abs(y)]==abs(y)
    original={frozenset(c) for c in f}
    small=set()
    for c in original:
        moved=frozenset(img[x] if x>0 else -img[-x] for x in c)
        assert len(moved)==len(c) and moved in original
        small.add(moved)
    if frozenset() in small:
        assert t['status']=='UNSAT' and not t['steps'] and not t['key']
        return
    # Check SAT keys in original order. For UNSAT, replay projections all the
    # way through the first empty message. Free coordinates are not dropped.
    if t['status']=='SAT':
        k=t['key']
        assert len(k)==n and set(k)<={'0','1'}
        assert all(any((x>0)==(k[abs(x)-1]=='1') for x in c) for c in original)
    else:
        assert t['status']=='UNSAT' and not t['key']
    constraints=[(set(map(abs,c)),c,None) for c in small]
    for i,row in enumerate(t['steps']):
        x,nb=row['dial'],row['neighbors']
        local=[c for c in constraints if x in c[0]]
        constraints=[c for c in constraints if x not in c[0]]
        assert local and len(nb)==len(set(nb))
        assert set(nb)==set.union(*(c[0] for c in local))-{x}
        table=0
        for key in product((0,1),repeat=len(nb)):
            a=dict(zip(nb,key))
            for a[x] in (0,1):
                ok=True
                for scope,labels,vector in local:
                    if vector is None:
                        ok=any(a[abs(v)]==int(v>0) for v in labels)
                    else:
                        idx=sum(a[v]<<j for j,v in enumerate(labels))
                        ok=(vector>>idx)&1
                    if not ok:break
                if ok:
                    table|=1<<sum(bit<<j for j,bit in enumerate(key))
                    break
        assert table==int(row['table'],16)
        if not table:
            assert i==len(t['steps'])-1 and t['status']=='UNSAT'
            return
        if nb:constraints.append((set(nb),nb,table))
    assert not constraints and t['status']=='SAT'


if __name__=='__main__':
    if not __debug__:raise SystemExit('enable assertions')
    p=argparse.ArgumentParser()
    p.add_argument('input',type=Path)
    p.add_argument('trace',type=Path)
    a=p.parse_args()
    verify(*read(a.input),json.loads(a.trace.read_text()))
    print('Trace verified')
