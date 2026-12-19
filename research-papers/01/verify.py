"""Exact rational certificate for the disjoint-block residual rank paper.
Python 3.10 or later, standard library only. Execute with assertions enabled.
"""
from fractions import Fraction as R
from math import comb
from itertools import combinations
from functools import lru_cache

if not __debug__:
    raise RuntimeError("Enable assertions, i.e. run Python without -O.")


def partitions(n, largest=10):
    if not n:
        yield ()
    for i in range(1, min(n, largest)+1):
        for rest in partitions(n-i, i):
            yield (i,)+rest


def incidences():
    """Column multiplicities bound the total eligibility over the 45 sets."""
    out = []
    for e in range(11):
        rank = 10-e
        bound = 0
        for zeros in range(11):
            for mult in partitions(10-zeros):
                s = len(mult)
                if not rank <= s < 2**rank:
                    continue
                score = 36*zeros
                for j, n in enumerate(mult):
                    y = mult[:j]+mult[j+1:]
                    p = min((s-1)//2, s-rank)
                    pairs = sum(y[2*i]*y[2*i+1] for i in range(p))
                    score += n*(36-comb(10-n, 2)+pairs)
                bound = max(score, bound)
        out.append(bound)
    assert out == [0,36,72,108,144,180,231,280,324,360,360]
    print("Eligibility upper bounds", out)
    return out


@lru_cache(None)
def peak(c, d, lo, hi):
    """Maximum of the normalized beta monomial on the closed interval."""
    x = min(hi, max(lo, R(c,c+d)))
    return ((x*(c+d)/c)**c if c else 1)*(((1-x)*(c+d)/d)**d if d else 1)


def verify_boxes(m, e, k, i, j, gamma, target):
    """Validate the uniform envelope over one reciprocal-width interval."""
    b = m-k
    h = 10-m
    g = min(h,e-k)
    nu = R(m-7-e, 10)
    hi = R(j,408)
    lo = R(j-1,408)
    mu = 1+nu*hi
    mu_upper = max(mu, 1+nu*lo)
    stack = [(R(0),R(1),R(0),R(1),0)]
    leaves = depth = 0
    while stack:
        l,r,v,w,d = stack.pop()
        # u in [l,r] is the fraction of total mass in the m inside blocks.
        # z in [v,w] is the fraction of inside mass on eligible blocks.
        G = peak(m,h,l,r)*peak(k,b,v,w)
        if b:
            A = 10*mu_upper*r
            # The second product is maximized at a clamped stationary point.
            opt = ((k-1)*(A+(g-i)*hi)-b*i*hi)/((m-1)*A)
            z = max(v,min(w,opt))
            V = ((A*z+i*hi)/k)**(k-1)*((A*(1-z)+(g-i)*hi)/b)**b
        else:
            V = ((10*mu_upper*r+i*hi)/k)**(k-1)
        if (mu**10*G-1)/hi + gamma*R(k,m)*V <= target:
            leaves += 1
            depth = max(d,depth)
            continue
        if d >= 32:
            raise AssertionError((m,e,k,i,j,l,r,v,w,d))
        if not b or r-l >= w-v:
            t = (l+r)/2
            stack.extend(((l,t,v,w,d+1),(t,r,v,w,d+1)))
        else:
            t = (v+w)/2
            stack.extend(((l,r,v,t,d+1),(l,r,t,w,d+1)))
    return leaves,depth


def envelopes():
    inc = incidences()
    for m, gamma, beta in [(8,R(801,100),R(21,20)),(9,R(81,10),R(19,20))]:
        delta = m-7
        alpha = R(2**(m-1),1024)
        small = R(2,51)*R(510+delta+9,9*51)**9
        proj = R(510+delta+m,51*m)**(m-1)
        assert small + gamma/51*proj < 1+gamma/51*alpha
        assert 51*(R(52,51)**delta-1) < gamma*alpha
        roots = total = depth = 0
        for e in range(1,11):
            base = 51*((1+R(delta-e,510))**10-1)
            avg = R(inc[e],45) if m == 8 else min(m,e)
            upper = R(978,1000) if m == 8 else R(1968,1000)
            assert base+beta*avg < upper < gamma*alpha
            for k in range(1,min(m,e)+1):
                g = min(10-m,e-k)
                for i in (range(g+1) if k < m else [g]):
                    for j in range(1,9):
                        n,d = verify_boxes(m,e,k,i,j,gamma,base+beta*k)
                        roots += 1
                        total += n
                        depth = max(depth,d)
        print("m =",m,"initial boxes",roots,"terminal boxes",total,"maximum depth",depth)
    assert 51*(R(52,51)**4-1) < 5
    assert 16*sum(R(comb(6,i),35**i) for i in range(2,7)) < R(204,1000)


def constructions():
    """The upper bounds use only ten-bit words, independently of a."""
    words = range(1024)
    for d, cap in ((5,1),(7,2),(8,3),(9,5)):
        charges = [R(0)]*1024
        groups = [set() for _ in range(10)]
        edges = 0
        for w in words:
            if d == 5:
                pair = sum((w >> s) & 3 for s in range(0,10,2)) % 5
                diff = ((w ^ (w >> 1)) >> (2*pair)) & 1
                groups[2*pair+diff].add(w)
                charges[w] += 1
            elif d == 9:
                start = 5*(w.bit_count() % 2)
                for j in range(start,start+5):
                    groups[j].add(w)
                    charges[w] += 1
            else:
                r = w.bit_count()
                for j in range(10):
                    if w >> j & 1:
                        continue
                    if d == 7:
                        c = 0 if j < 4 else (1 if j < 7 else 2)
                        if r % 3 != c:
                            continue
                        mask = (15,112,896)[c]
                        out = (mask & ~w).bit_count()
                        share = min(R(1), (2-R((r+2)//3,2))/out)
                    else:
                        if r % 2:
                            continue
                        share = R(r+1,11)
                    assert 0 <= share <= 1
                    charges[w] += share
                    charges[w | (1 << j)] += 1-share
                    # The two endpoints have identical projections away from j.
                    groups[j].add(w)
                    edges += 1
        assert max(charges) <= cap
        assert edges == {5:0,7:1706,8:2560,9:0}[d]
        patterns = 0
        for j, group in enumerate(groups):
            for I in combinations([i for i in range(10) if i != j],d):
                mask = sum(1 << i for i in I)
                assert len({w & mask for w in group}) == 2**d
                patterns += 2**d
        print("d =",d,"edges",edges,"max charge",max(charges),"prescriptions",patterns)


if __name__ == "__main__":
    constructions()
    envelopes()
    print("All exact checks passed.")
