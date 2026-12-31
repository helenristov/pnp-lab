"""Independent finite stress tests for the width proof. No external libraries."""
from fractions import Fraction as Q
from itertools import product,combinations
if not __debug__: raise SystemExit("Enable assertions")

def check_constants():
    # Rational inequalities used in the report, with 2.6 < e < 2.8, ln(2) < 1.
    B=59*sum(9**i for i in range(12))
    rho,lam,b,eta,a,beta=(Q(1,10**i) for i in (5,21,6,2,28,56))
    e0=Q(28,10)
    for q, bound in ((Q(8,5),50),(Q(19,10),60)):
        assert 4*e0/3*(e0/q)**2*q**3<bound
    assert 120**10<10**21 and 9*e0**3*eta/4 < 1
    p=3*rho/4
    assert e0**10 < 1/p and Q(26,10)**15 > 1/b
    assert 5*10*p/3>4*16*b
    h=11*a
    assert 45*h/4 < lam and 10*a < 1 and 60*h < rho
    assert (rho/10-h)**2/8-48*B*h>Q(1,10**14)
    assert beta < 5*a*a/2
    for z in (20,B):
        assert 30*z*h<rho and 3*z*h<b*rho and (1+48*z)*h<eta
    assert 963*h < rho/10-h
    print("rational cutoff and margin checks passed, B =",B)

def row_toggle():
    # Exhaust structural cases with up to four selected rows on six
    # variables. J is the sum certificate, e the partly assigned row.
    triples=[sum(1<<i for i in e) for e in combinations(range(6),3)]
    counts=[0,0,0]
    for k in range(1,5):
        for rows in combinations(triples,k):
            support=0
            for row in rows: support^=row
            for e in triples:
                for Z in range(64):
                    if e&Z: continue
                    outside=support&~Z
                    if not outside or outside&~e or outside.bit_count()>2:continue
                    if outside.bit_count()==1:
                        counts[0]+=1
                        assert outside&e==outside
                        continue
                    new=set(rows)^{e}
                    toggled=0
                    for row in new: toggled^=row
                    assert len(new)<=k+1 and (toggled&~Z)==(e^outside)
                    assert (toggled&~Z).bit_count()==1
                    counts[1+int(e in rows)]+=1
    print("singleton, two outside with e added, two outside with e removed:",counts)
    assert all(counts)

def neg(c):return frozenset(-x for x in c)
def up(g,E):
    # Simultaneous unit rounds on full clauses from the falsifying assignment.
    bits=neg(E)
    while True:
        unsat=[c-neg(bits) for c in g if not c&bits]
        if any(not c for c in unsat):return True
        units=frozenset(x for c in unsat if len(c)==1 for x in c)
        if not units: return False
        if neg(units)&units:return True
        bits=bits|units

def lift(g,E):
    # Construct forward unit resolutions in the actual unrestricted clauses.
    # A dictionary maps each propagated literal y to a subclause of E or y.
    reason={}
    lines=[]
    while True:
        for p in g:
            if p&neg(E) or any(x in reason for x in p):continue
            free=[x for x in p-E if -x not in reason]
            if len(free)>1:continue
            cur=p
            for x in sorted(p-E):
                if -x in reason:
                    other=reason[-x]
                    new=(cur-{x})|(other-{-x})
                    lines.append((cur,other,x,new))
                    cur=new
            if not free:return cur,lines
            y=free[0]
            assert y in cur and cur-{y}<=E
            reason[y]=cur
            break
        else:return None,lines

def check_lifts():
    pool=[frozenset(i*s for i,s in enumerate(z,1) if s) for z in product((0,1,-1),repeat=3)]
    db=tests=conflicts=steps=0
    for k in range(5):
        for g in combinations(pool[1:],k):
            db+=1
            w=max(map(len,g),default=0)
            for E in pool:
                tests+=1
                c,ls=lift(g,E)
                assert (c is not None)==up(g,E)
                if c is None:continue
                known=set(g)
                for u,v,x,r in ls:
                    assert u in known and v in known and x in u and -x in v
                    assert r==(u|v)-{x,-x}
                    assert not r&neg(r) and len(r)<=w+len(E)
                    known.add(r)
                    steps+=1
                assert c in known and c<=E
                conflicts+=1
    print("databases, targets, verified conflicts, checked binary resolutions:",db,tests,conflicts,steps)
if __name__=='__main__':
    check_constants()
    row_toggle()
    check_lifts()
    print('PASS')
