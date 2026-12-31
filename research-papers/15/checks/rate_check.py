"""Paper 15 numerical checks. Run with Python 3.10+ and no dependencies.

    python3 rate_check.py > rate_check.txt

These arithmetic checks do not prove the graph or proof-system lemmas.
Integers and Fractions carry exact quantities. Decimal.ln and Decimal.exp
are correctly rounded to nearest. Bracket each rational argument and each
function result by neighboring decimals, then return exact rational bounds.
No value of K, Q_h, or 2**T is constructed.
"""
from decimal import Decimal, ROUND_HALF_EVEN, localcontext
from fractions import Fraction as F
from math import floor, isqrt


def decimal(x):
    x = F(x)
    return Decimal(x.numerator) / Decimal(x.denominator)


def bounds(fn, x):
    d = decimal(x)
    return (F(fn(d.next_minus()).next_minus()),
            F(fn(d.next_plus()).next_plus()))


def ln(x):
    return bounds(Decimal.ln, x)


def show(x):
    return format(decimal(x), ".12E")


def radius(q, log2):
    # ln(2*kappa(q)) = 3 ln(2) - ln(3) + 1 + q + (3-q) ln(q).
    l3, u3 = ln(3)
    lq, uq = ln(q)
    lo = 3*log2[0] - u3 + 1 + q + (3-q)*lq
    hi = 3*log2[1] - l3 + 1 + q + (3-q)*uq
    return (bounds(Decimal.exp, -hi/(2-q))[0],
            bounds(Decimal.exp, -lo/(2-q))[1])


def entropy(x, endpoint):
    return -x*ln(x)[endpoint] - (1-x)*ln(1-x)[endpoint]


def floor_scaled(interval, n):
    low, high = (floor(n*x) for x in interval)
    assert low == high, "Increase precision to certify this floor"
    return low


def growing_t(n, log_k, log_n, log2):
    # K >= 2*n**2 implies ln(K+2) <= ln(K) + 1/n**2.
    assert log_k[0] >= log2[1] + 2*log_n[1]
    lower = n*log_k[0]
    upper = n*log_k[1] + F(1, n)
    t = isqrt(floor(lower)) + 1
    assert (t-1)**2 < lower <= upper <= t*t, "Uncertified ceiling"
    return t


def finite(n, w, t, log_k_hi, r, star, log2, label):
    m, h = 4*n//3, w + 11*t
    assert n % 3 == 0 and n >= 20 and min(w, t) >= 1
    assert 10 <= r <= m//2 and 10*t <= n
    assert 45*t+20 <= 4*star and r >= 10*(h+10)
    margin = F(5*t*t, 2*n) - log_k_hi
    assert margin > 0
    # Q = exp((r/10-h-6)**2/(8*n)). Use |F| <= 4m.
    log_q = F((r-10*h-60)**2, 800*n)
    bits_q_low = log_q/log2[1]
    subtraction = 4*m + t + n + h + 2
    assert bits_q_low >= (2*subtraction).bit_length()  # Q - subtraction >= Q/2
    print(f"  {label}")
    print(f"    t/n ~ {show(F(t,n))}   h/n ~ {show(F(h,n))}")
    print(f"    miss log margin (lower) ~ {show(margin)}")
    print(f"    log2(Q)/n (lower) ~ {show(bits_q_low/n)}")
    for B in (ORIGINAL, 20):
        assert (1+48*B)*h <= floor(eta*n)
        assert 60*h+10 <= r and 30*B*h <= r and 3*B*h < b*r
        if B == 20:  # Alternative direct localization needs forcing at h.
            assert 45*h+20 <= 4*star and 5*(h+2)+1 <= r
        T = max(15*h, 48*B*h+2)
        # (n+1)*2**T + t <= (n+1+t)*2**T.
        bits_low = bits_q_low - 1 - T - (n+1+t).bit_length()
        assert bits_low > beta*n
        print(f"    B={B}   log2(finite bound)/n (lower) ~ {show(bits_low/n)}")


ORIGINAL = 59*sum(9**j for j in range(12))
a, beta, b, eta = F(1,10**28), F(1,10**56), F(1,10**6), F(1,100)


def main():
    if not __debug__:
        raise RuntimeError("Run without Python optimization to enable checks")
    log2 = ln(2)
    rho, lam = radius(F(8,5), log2), radius(F(19,10), log2)
    c_low = rho[0]**2 / (800*log2[1])
    assert 0 < rho[0] <= rho[1] < F(5,8) and 0 < lam[0] <= lam[1] < F(10,19)
    # For s rows, j complete blocks satisfy j/n <= p=s/m <= 1/2.
    # Thus H(j/n) <= H(p), and H(p) >= H(3*rho/4).
    cut_hi = 4*entropy(b, 0) - F(5,3)*entropy(3*rho[0]/4, 1)
    detect_hi = F(9,4)*bounds(Decimal.exp, 3)[1]*eta
    assert cut_hi < 0 and detect_hi < 1
    x = 11*a
    assert 10*a < 1 and 45*x < 4*lam[0] and x < rho[0]/10
    assert (1+48*ORIGINAL)*x < eta and 60*x < rho[0]
    assert 30*ORIGINAL*x < rho[0] and 3*ORIGINAL*x < b*rho[0]
    f_low = (rho[0]/10-x)**2/(8*log2[1]) - 48*ORIGINAL*x
    hit_low = 5*a*a/(2*log2[1])
    assert 0 < beta < min(f_low, hit_low)
    print("Paper 15 arithmetic checks. Displayed decimals are rounded.")
    print("a=1e-28   beta=1e-56   b=1e-6   eta=1e-2")
    print(f"rho ~ {show(rho[0])}   lambda ~ {show(lam[0])}   c ~ {show(c_low)}")
    print(f"E2 exponent (upper) ~ {show(cut_hi)}   detection base (upper) ~ {show(detect_hi)}")
    print(f"Original B={ORIGINAL}   f(a) (lower) ~ {show(f_low)}")
    print(f"5*a^2/(2 ln 2) (lower) ~ {show(hit_low)}")
    print("Finite illustrations only. The miss log margin uses natural logs.")
    print("B=20 uses the separate direct localization argument.")
    for power in (7, 30):
        # Tenth powers give exact integral square roots and ninth-tenths powers.
        root = 3*10**power
        n, sq = root**10, root**5
        r, star = floor_scaled(rho, n), floor_scaled(lam, n)
        print(f"n = (3 * 10^{power})^10")
        # First proof, h=11t. Other test cases below concern the length proof.
        t=floor(a*n)
        h=11*t
        assert t>=1 and 10*t<=n and 45*h+20<=4*star
        assert 5*(h+2)+1<=r and 600*h<=r and 60*h<b*r
        assert 961*h<=floor(eta*n)
        assert 10*(963*h+10+h+2)<r
        assert 5*t*t>2*beta*n*n*log2[1]
        print("  Width proof: all finite cutoffs and exponent passed")
        finite(n, 3, floor(a*n), beta*n*log2[1], r, star, log2,
               "w=3, K <= 2^(beta*n)")
        log_n = ln(n)
        log_k = tuple(10*x for x in log_n)
        finite(n, sq, growing_t(n, log_k, log_n, log2), log_k[1], r, star, log2,
               "w=ceil(sqrt(n)), K=n^10")
        if power == 30:
            log_k = tuple(sq*x for x in log2)
            finite(n, root**9, growing_t(n, log_k, log_n, log2), log_k[1],
                   r, star, log2, "w=ceil(n^0.9), K=floor(2^sqrt(n))")
    print("PASS. Arithmetic only. No random graph or proof-system claim is tested.")


if __name__ == "__main__":
    with localcontext() as ctx:
        ctx.prec, ctx.rounding = 500, ROUND_HALF_EVEN
        main()
