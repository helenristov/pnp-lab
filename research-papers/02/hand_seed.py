"""An explicit 63-point zero-forcing signing. Python 3.10+, standard library.
Point (u,y) is encoded by 8*y+u. Addition is XOR, signs are ordinary OR.
No search for a signing and no SAT solver are used.
"""
from collections import Counter
from itertools import combinations, product
if not __debug__:
    raise RuntimeError("Enable assertions")

def lines(n):
    for i,j in combinations(range(1,n+1),2):
        if j < i^j <= n:
            yield i,j,i^j

FANO = list(lines(7))
SPECIAL = (1,2,3)
ORD = [row for row in FANO if row != SPECIAL]
assert len(FANO)==7
def t(p,y):
    return 0 if p<=3 else y

def build():
    code, counts = {}, Counter()
    def add(family,*clause):
        c = tuple(sorted(clause,key=abs))
        a,b,r = key = tuple(map(abs,c))
        assert 0<a<b<r<=63 and a^b==r
        assert key not in code and min(c)<0
        code[key]=c
        counts[family]+=1
    for p in range(1,8):
        for y in range(1,8):
            v=8*y+t(p,y)
            add('spoke',-p,v,v^p)
    for a,b,c in lines(63):
        if a//8 and a//8!=b//8:
            assert 0<a//8<b//8<c//8
            if (a//8,b//8,c//8)==SPECIAL:
                add('special',-a,-b,c)
            else:
                add('ordinary',-a,-b,-c)
    pairs = {}
    for y in range(1,8):
        rest=[u+8*y for u in range(8) if u not in (0,y)]
        for a,b in zip(rest,rest[1:]+rest[:1]):
            add('cycle',-a,b,a^b)
        a,b=rest[0],rest[2]
        add('chord',-a,-b,a^b)
        for u in (0,y):
            a=u+8*y
            b=next(x for x in rest if tuple(sorted((a,x,a^x))) not in code)
            add('center',-a,b,a^b)
        pairs[y]=[c for c in code.values() if sorted(abs(x)//8 for x in c)==[0,y,y]]
    for row in lines(63):
        if row not in code:
            add('default',*(-x for x in row))
    assert len(code)==651 and set(code)==set(lines(63))
    assert counts==dict(spoke=49,ordinary=384,special=64,cycle=42,chord=7,center=14,default=91)
    return code,pairs

def sat(c,ones):
    return any((abs(lit) in ones)==(lit>0) for lit in c)

def main():
    code,pairs=build()
    assert all(sat(c,set()) for c in code.values())
    # Check the Fano parity inference directly.
    possible=[a for a in product((0,1),repeat=7)
              if all(a[i-1]^a[j-1]^a[k-1] for i,j,k in ORD)]
    assert len(possible)==8 and all(a[0]^a[1]^a[2] for a in possible)
    # For each putative true axis point there are 3^7 nonempty pair patterns.
    # The 28 tested lift lines lie wholly in the seven pairs. Other points
    # cannot affect them. Every putative pattern must fail one of these lines.
    tried=0
    for p in range(1,8):
        def v(y,a):
            return 8*y+(t(p,y)^(a*p))
        tests=[]
        for i,j,k in FANO:
            for a,b in product((0,1),repeat=2):
                row=(v(i,a),v(j,b),v(k,a^b))
                tests.append(code[row])
        assert len(set(tests))==28
        for state in product((1,2,3),repeat=7):
            ones={v(y,a) for y in range(1,8) for a in (0,1) if state[y-1]&(1<<a)}
            assert not all(sat(c,ones) for c in tests)
            tried+=1
    # Once the axis is zero, all 8-point fibers are forced internally.
    for y,clauses in pairs.items():
        assert len(clauses)==16
        hits=[s for s in range(256)
              if all(sat(c,{8*y+i for i in range(8) if s&(1<<i)}) for c in clauses)]
        assert hits==[0]
    # Negative control. With a negative axis literal on the chord,
    # the entire six-cycle in fiber 1 can be true without a violation.
    ones=set(range(10,16))
    failed=[c for c in code.values() if not sat(c,ones)]
    assert len(failed)==1 and failed[0]==(6,-10,-12)
    assert sat((-6,-10,-12),ones)
    assert tried==15309
    print("63-point signing: all 651 lines, no collisions, zero satisfies")
    print("Axis contradictions:",tried,"of",7*3**7,"nonempty pair patterns")
    print("Fiber tests:",7*256,"rows, only the zero row in each fiber")
    return code

if __name__=="__main__":
    main()
