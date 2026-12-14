"""Independent exhaustive audit of guard-dependent XOR masks.
The SAT solver never receives the model set. Standard library only.
"""
from itertools import combinations, product
from grids import make, bit, true, all_keys, examples, literal_bits
import json

LINKS=[(-1,18,26),(-7,18,-23),(-6,16,-24),(-3,18,-19),(2,-16,-25),
       (5,-13,24),(9,-10,27),(-2,11,-20),(-2,-15,-25)]

def large():
    f=examples()['grid']
    return [tuple(t+(j*9 if t>0 else -9*j) for t in c) for j in range(3) for c in f]+LINKS

def large_keys():
    one=all_keys(examples()['grid'],9)
    assert len(one)==16
    result=set()
    for x,y,z in product(one,repeat=3):
        k=x|(y<<9)|(z<<18)
        if all(any(true(k,t) for t in c) for c in LINKS):result.add(k)
    assert len(result)==1221
    return result

def masks_for(src,dest):
    """A uniform shift must carry the first source to some target."""
    if not src:return 0
    if len(src)>len(dest):return None
    for y in sorted(dest):
        d=src[0]^y
        if all((x^d) in dest for x in src):return d
    return None

def test(keys,t,gs):
    part=sum(bit(v) for v in gs)
    sources={}
    destinations={}
    for x in keys:
        if true(x,t):destinations.setdefault(x&part,set()).add(x)
        else:sources.setdefault(x&part,[]).append(x)
    results={}
    for u,src in sources.items():
        m=masks_for(src,destinations.get(u,set()))
        if m is None:return None
        assert m&bit(t) and not m&part
        results[u]=m
    return results

def audit(keys,n,gcount):
    works=tried=0
    witness=None
    keys=sorted(keys)
    for i in range(1,n+1):
        for t in (-i,i):
            for gs in combinations([z for z in range(1,n+1) if z!=i],gcount):
                tried+=1
                ans=test(keys,t,gs)
                if ans is None:continue
                works+=1
                if witness is None:
                    witness=dict(target=t,guards=list(gs),branches={str(k):literal_bits(v,n) for k,v in ans.items()})
    return dict(guards=gcount,tested=tried,successful=works,example=witness)

def check():
    small=all_keys(make(True),18)
    big=large_keys()
    assert len(small)==92
    sizes={str(t):sum(true(x,t) for x in big) for t in range(-27,28) if t}
    assert min(sizes.values())>0
    result={'92':[audit(small,18,i) for i in range(2)],
            '1221':[audit(big,27,i) for i in range(3)],'branch_sizes':sizes}
    assert result['92'][0]['successful']==0 and result['92'][1]['successful']==54
    assert result['1221'][0]['successful']==result['1221'][1]['successful']==0
    return result

if __name__=='__main__':
    if not __debug__:raise SystemExit('Use assertions.')
    print(json.dumps(check(),sort_keys=True,indent=2))
