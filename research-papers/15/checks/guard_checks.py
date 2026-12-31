"""Exact finite checks for the single-assignment argument. Python 3.10+, no packages."""
from itertools import combinations, product
from fractions import Fraction
from functools import lru_cache
if not __debug__:
    raise RuntimeError('Run without -O')
def choices(n):
    return tuple(frozenset(i*v for i,v in enumerate(a,1) if v)
                 for a in product((-1,0,1), repeat=n))
def flip(c):
    return frozenset(-x for x in c)
def restrict(g,a):
    return tuple(c-flip(a) for c in g if not (c&a))
def conflict(g):
    while not any(not c for c in g):
        unit=next((c for c in g if len(c)==1), None)
        if not unit: return False
        g=restrict(g,unit)
    return True

def check_guards(n,depth):
    values=choices(n)
    clauses=[v for v in values if v]
    ng=steps=total=overrides=proper=0
    for k in range(depth+1):
        for db in combinations(clauses,k):
            ng+=1
            R={a:restrict(db,a) for a in values}
            @lru_cache(None)
            def rup(a,e):
                # Test the target e on the actual restricted database.
                return conflict(restrict(R[a],flip(e)))
            @lru_cache(None)
            def pr(c,t):
                return bool(t&c) and all(rup(flip(c),e) for e in R[t])
            for c in clauses:
                a=flip(c)
                if rup(frozenset(),c):continue  # genuinely non-RUP
                for tau in values:
                    if not pr(c,tau):continue
                    steps+=1
                    u=tau|(a-tau-flip(tau))
                    assert pr(c,u)
                    for pin in values:
                        if pin&c:continue
                        target=c|flip(pin)
                        new=u|(pin-u-flip(u))
                        assert pr(target,new)
                        assert flip(target)==a|pin
                        assert all(not (e & (target|flip(target))) for e in R[new])
                        assert target-flip(pin)<=c
                        overrides+=bool(tau&flip(pin))
                        proper+=(target!=c)
                        total+=1
    print('n, max clauses, databases, non-RUP PR pairs, guards, witness overrides, strict weakenings')
    print(n,depth,ng,steps,total,overrides,proper)
    assert overrides and proper

def example():
    db=(frozenset((-1,2)),)
    c=frozenset((1,))
    t=frozenset((1,2))
    pin=frozenset((-2,))
    assert not restrict(db,t) and t&c and not c&pin
    # With the unit y=0 added to the PR database, x is no longer PR.
    larger=db+(pin,)
    for tau in choices(2):
        if tau&c:
            assert not all(conflict(restrict(restrict(larger,flip(c)),flip(e)))
                           for e in restrict(larger,tau))
    print('Adding units to the active PR database can fail: confirmed')

def hitting():
    # Toy system: disjoint even triples on 12 variables. Every pair
    # determines the third, and both signs are safe on any free variable.
    # Explicitly enumerate the pinning process and the exact survival
    # probabilities for all 4096 signed clauses of width 12, for 3 draws.
    n=12
    rows=[7<<(3*i) for i in range(n//3)]
    dist={(0,0):Fraction(1)}
    targets=range(1<<n)
    for t in range(3):
        nxt={}
        for (used,bits),p in dist.items():
            assert not any(r&used==r and (r&bits).bit_count()%2 for r in rows)
            blocked=used
            for r in rows:
                if (r&used).bit_count()>=2:blocked|=r
            assert 5*blocked.bit_count()<=24*t
            opts=[1<<i for i in range(n) if not blocked>>i&1]
            for x in opts:
                for value in (0,x):
                    z=(used|x,bits|value)
                    nxt[z]=nxt.get(z,0)+p/(2*len(opts))
        assert sum(nxt.values())==1
        dist=nxt
        # A target is encoded by the bit pattern falsifying it.
        probs=[Fraction(0)]*(1<<n)
        for (u,b),p in dist.items():
            s=free=((1<<n)-1)^u
            while True:
                probs[s|b]+=p
                if s==0:break
                s=(s-1)&free
        assert min(probs)==max(probs)==Fraction(1,2**(t+1))
        print('draws, states, width-12 clauses, max miss probability',t+1,len(dist),len(targets),max(probs))

if __name__=='__main__':
    check_guards(2,8)
    check_guards(3,2)
    example()
    hitting()
    print('PASS')
