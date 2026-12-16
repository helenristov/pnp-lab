"""A standalone, standard-library check for the finite lemma and sign changes."""
from template import *
from itertools import combinations
from pathlib import Path
from hashlib import sha256
import sys

def enumerate_keys(f):
    def walk(x):
        nonlocal nodes
        nodes+=1
        while True:
            changed=False;freq=Counter()
            for c in f:
                if any(l in x for l in c):continue
                u=[l for l in c if -l not in x]
                if not u:return
                if len(u)==1:
                    x.add(u[0]);changed=True
                else:
                    for l in u:freq[abs(l)]+=10 if len(u)==2 else 1
            if not changed:break
        if len(x)==81:
            assert all(any(l in x for l in c) for c in f)
            keys.add(''.join(str(int(i in x)) for i in range(1,82)))
            return
        a=max((i for i in range(1,82) if i not in x and -i not in x),key=lambda i:freq[i])
        walk(x|{a});walk(x|{-a})
    keys=set();nodes=0
    walk(set())
    return keys,nodes

def lemma(path=None):
    assert __debug__
    v=versions();p=v['free']
    stable={r:s for r,s in p.items() if all(f[r]==s for f in v.values())}
    assert len(stable)==1074
    assert Counter(b for r in p for b in combinations(r,2))==Counter(combinations(range(81),2))
    parity={}
    for r in p:
        u,w,z=r;assert op(u,w)==op(0,z,-1)
        key=min(op(u,w,-1),op(w,u,-1))
        for f in v.values():
            a,b,c=f[r]
            assert parity.setdefault(key,a*b*c)==a*b*c
    assert len(parity)==40
    for name,rows in [('common',stable),*v.items()]:
        clauses=dim(rows)
        if name!='common':
            occ=Counter(i for c in clauses for i in c)
            assert all(occ[t]==20 for t in range(-81,82) if t)
        s=f'p cnf 81 {len(rows)}\n'+''.join(' '.join(map(str,c))+' 0\n' for c in clauses)
        if path is not None:(path/(name+'.cnf')).write_text(s)
        keys,nodes=enumerate_keys(clauses)
        expect={str(a)+str(b)*80 for a in range(2) for b in range(2)
                if name in ('common','free') or name=='equal' and a==b or name=='opposite' and a!=b}
        assert keys==expect
        print(name,len(clauses),'rows,',nodes,'tree nodes,',len(keys),'keys',sorted({(k[0],k[1]) for k in keys}),sha256(s.encode()).hexdigest())
if __name__=='__main__':
    folder=Path(sys.argv[1]) if len(sys.argv)>1 else None
    if folder:folder.mkdir(parents=True,exist_ok=False)
    lemma(folder)
