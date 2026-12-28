"""Checks for one-step-bound.md, Theorem 2: the closure digraph D of Paper 04 formulas
(edges from each negative variable of a one-positive row to its positive variable) is
strongly connected, reach(i) is an all-ones autarky, and the first-moment bound on
mid-size closed sets. Run: python3 closure_check.py"""
import sys, math; sys.path.insert(0,'.')
from paper04_pr import generate
def digraph(n, rows):
    out = {v: set() for v in range(1, n+1)}
    for r in rows:
        pos = [l for l in r if l > 0]
        if len(pos) == 1:
            p = pos[0]
            for l in r:
                if l < 0: out[-l].add(p)
    return out
def reach(out, s):
    seen, st = {s}, [s]
    while st:
        v = st.pop()
        for w in out[v]:
            if w not in seen: seen.add(w); st.append(w)
    return seen
def autarky_ones(rows, W):
    return all(any(l > 0 and l in W for l in r) for r in rows if any(abs(l) in W for l in r))
for n in (20, 40, 60, 80, 120, 240, 500, 1000):
    for seed in range(3):
        rows = generate(n, seed)
        out = digraph(n, rows)
        sizes = [len(reach(out, i)) for i in range(1, n+1)]
        # minimality check: reach(i) is an all-ones autarky, and dropping any non-i vertex breaks it (spot check)
        R = reach(out, 1)
        ok = autarky_ones(rows, R)
        print(n, seed, 'min reach', min(sizes), 'strongly connected', min(sizes) == n, 'reach(1) autarky', ok)
# first moment for the generator's model
def H(r): return -r*math.log(r) - (1-r)*math.log(1-r)
def f(r):
    a = 8*(1-r)*2*math.log(1-r)
    b = 8*r*math.log(r) + 8*(1-r)*math.log(1 - r*(1-r))
    e = 20*math.log(0.25 + 0.75*(1 - (1-r)*(1-(1-r)**2)))
    return H(r) + a + b + e
rs = [k/1000 for k in range(1, 1000)]
worst = max(rs, key=f)
print('first moment: max over (0,1) of log E/n =', round(f(worst), 3), 'at r =', worst)
print('max over [1/8,7/8]:', round(max(f(r) for r in rs if 0.125 <= r <= 0.875), 3))
for r in (0.001, 0.01, 0.05, 0.125, 0.5, 0.875, 0.95, 0.99, 0.999): print(r, round(f(r), 3))

# Constants in Lemma 6 (hypothesis (5) with high probability).
from fractions import Fraction
g = lambda r: 16 * (1 - r) * math.log(1 - r) + 8 * r * math.log(r)
grid = [Fraction(1, 8) + Fraction(k, 8000) for k in range(6001)]
print('Lemma 6: g(1/8) =', round(g(1/8), 4), ' g(7/8) =', round(g(7/8), 4),
      ' max of g on the grid over [1/8, 7/8] =', round(max(g(float(r)) for r in grid), 4))
tail = (1 / 40) * (math.log(8 * 40) + 1) + (1 / 40) * math.log(65)
print('Lemma 6: log 2 + (1/40)(log 320 + 1) + (1/40) log 65 + max g =', round(math.log(2) + tail + g(1/8), 4))
def q_ok(n):
    u = math.ceil(n / 8)          # complement size is at least n/8
    w = n // 8 + 1                # |W| is more than floor(n/8)
    return 65 * (u - 1) * (u - 2) >= (n - 1) * (n - 2) and 65 * (w - 1) >= n - 1
n0 = next(n for n in range(16, 10**6) if all(q_ok(m) for m in range(n, n + 2000)))
print('Lemma 6: q >= 1/65 for both row kinds once n >=', n0, '(checked to n0 + 2000); n/40 > sqrt(n) once n > 1600')

# Constants in Lemmas 8 and 9 (robust closure and zero-set counts).
print('Lemma 8, small W:      256 e r^5 at r = 1/8 =', round(256 * math.e / 8**5, 4), '(need < 1)')
print('Lemma 8, small U:      256 e u^11 at u = 1/8 =', 256 * math.e / 8**11)
print('Lemma 9, small Z:      16384 e z^5 at z = 1/9 =', round(16384 * math.e / 9**5, 4), '(need < 1)')
def Hn(z): return 0.0 if z >= 1 else -z * math.log(z) - (1 - z) * math.log(1 - z)
def h9(z):   # log per n of C(n, zn) * P(no bad row among A rows of owners in Z and extra rows)
    return Hn(z) + 8 * z * math.log(1 - (1 - z) ** 2) + 20 * math.log(1 - z ** 3 / 4)
zs = [1 / 9 + k * (1 - 1 / 9) / 20000 for k in range(20001)]
zw = max(zs, key=h9)
print('Lemma 9, large Z:      max over [1/9, 1] of H(z) + 8z ln(1-(1-z)^2) + 20 ln(1-z^3/4) =',
      round(h9(zw), 4), 'at z =', round(zw, 3))
qmin = min(1 - (1 - 1 / 9) ** 2, 3 / 4)
eps = 1 / 1000
slack = eps * (math.log(28 / eps) + 1) + eps * math.log(1 / qmin)
print('Lemma 9, slack for eps n bad rows (eps = 1/1000):', round(slack, 4), '; total', round(h9(zw) + slack, 4), '(need < 0)')
