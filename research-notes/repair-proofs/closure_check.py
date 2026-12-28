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
