"""Local marker facts and arithmetic for the linear overhead.
Python 3.10 or newer, standard library only. Keep assertions enabled.
"""
from collections import defaultdict
from math import ceil
from fractions import Fraction as F
from functools import reduce
from operator import and_, or_
from check_blocks import all_feasible_cores, MIXED, LOW

if not __debug__:
    raise RuntimeError("Enable assertions.")

def main():
    cores = all_feasible_cores()
    assert len(cores)==51 and sum(map(len,cores.values()))==92
    # For each row, record the positions whose marker pair is at its
    # forbidden value, without yet checking the shared coordinate.
    possible = [sum(1 << j for j,(mask,ban) in enumerate(MIXED)
                    if (row & (mask>>15))==(ban>>15)) for row in range(65536)]
    excluded=[]
    maxima=[0,0,0]
    count=0
    for ell, rows in sorted(cores.items()):
        assert all((y&z) in rows for y in rows for z in rows)
        A=reduce(and_,rows)
        assert A in rows
        opt=reduce(or_,rows)^A
        if not A and opt:
            excluded.append(ell)
            continue
        assert A.bit_count()<=10 and opt.bit_count()<=2
        for i in range(16):
            if opt>>i&1:
                least=reduce(and_,(y for y in rows if y>>i&1))
                assert least in rows and least&(1<<i)
        active=sum(1 << j for j,(mask,ban) in enumerate(MIXED)
                   if (ell&mask)==(ban&LOW))
        by_violation=defaultdict(set)
        for row,v in enumerate(possible):
            hit=active&v
            if hit.bit_count()<=1:
                by_violation[hit].add(row)
        assert by_violation[0]==rows
        for j in range(120):
            # Dropping a changed constraint contains every possible re-signing.
            enlarged=rows|by_violation[1<<j]
            variation=reduce(or_,enlarged)^reduce(and_,enlarged)
            assert variation.bit_count()<=4
            count+=1
            bounds=[A.bit_count(),opt.bit_count(),variation.bit_count()]
            maxima=[max(a,b) for a,b in zip(maxima,bounds)]
    assert excluded==[2,64,66,1026,1088,1090]
    assert maxima==[10,2,4] and count==5400
    print("Empty least row with optional offsets:",excluded)
    print("Masks retained:",len(cores)-len(excluded),"single deletions:",count)
    print("Max mandatory, optional, variable after one deletion:",maxima)

    # Coefficients in the fresh-group estimate. For m>=20, both 1/m and
    # 1/m^2 are bounded above by their values at m=20.
    rate=F(11,10)
    lower=F(25,16)-(rate+F(1,20))*(rate+F(2,20))/2-3*(rate+1)/20
    assert lower>=F(1,2)
    assert F(1,4)/(rate+F(1,20))>F(1,5)
    # The same lower bound applies even after accounting for group zero.
    print("Fresh group fraction of m^2 at least",lower)
    for q in range(1,121):
        w=4 if q==1 else 16
        for a in range(11):
            for o in range(3):
                # The last term for d=0 counts possible markers outside A.
                for eta in (0,1):
                    charge=w+o+(16 if eta else a+o+min(w,16-a))
                    assert charge<=22*q
    assert 3**60>2**60*3**22  # log_3(3/2) > 22/60
    assert 3**3 < 2**6        # alpha < 2/3, hence beta < 1.1
    print("Charge and strict 5-percent inequality passed")
    # Prove each upward rounding and the displayed coefficient using rational
    # limits for ln(x). For 1 <= x <= 3, write z=(x-1)/(x+1) and use
    # ln(x)=2*sum_{j>=0} z^(2j+1)/(2j+1). Bound the omitted terms by
    # replacing all denominators by the first omitted denominator.
    def ln_interval(x, terms=40):
        z=(F(x)-1)/(F(x)+1)
        assert 0<=z<=F(1,2)
        s=sum(2*z**(2*j+1)/(2*j+1) for j in range(terms))
        return s,s+2*z**(2*terms+1)/((2*terms+1)*(1-z*z))
    l2,u2=ln_interval(2)
    l3,u3=ln_interval(3)
    a_lo,a_hi=1-u2/l3,1-l2/u3
    b_lo,b_hi=1+3*a_lo/22,1+3*a_hi/22
    beta=F("1.050327760877")
    assert beta-F(1,2*10**12)<b_lo<=b_hi<beta+F(1,2*10**12)
    print("Asymptotic coefficient 1.050327760877")
    for m,expected in [(10000,10117),(100000,104575),(1000000,1049775)]:
        k=max(3,(((5*m+1)//2)-1).bit_length())
        B=1<<(2*k-2)
        K=102*(16*B)**18
        # Scale K by a power of 2 before applying the short series.
        h=K.bit_length()-1
        low,high=ln_interval(F(K,1<<h))
        log_lo=(low+h*l2)/u3
        log_hi=(high+h*u2)/l3
        assert 0<log_lo<=log_hi<m
        lower=b_lo*(m-log_hi)-20*a_hi/22
        upper=b_hi*(m-log_lo)-20*a_lo/22
        assert lower<=upper
        assert ceil(lower)==ceil(upper)==expected
        print("m",m,"lower bound",expected)
    print("PASS")

if __name__=="__main__":
    main()
