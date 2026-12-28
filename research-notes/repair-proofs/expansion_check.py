"""Estimate the large-set expansion (hypothesis E2 of narrow-pr-localization.md).

    python3 expansion_check.py

For random 4-regular 3-XOR systems (configuration model, as in [P]), builds the
equation graph (two equations adjacent once per shared variable; it is 9-regular)
and estimates its second eigenvalue by power iteration orthogonal to the constant
vector. By Cheeger's inequality every set A of at most m/2 equations has at least
(9 - lambda2)/2 * |A| graph edges leaving it, and each variable shared between A
and its complement accounts for at most 4 of them, so E2 holds with
c2 >= (9 - lambda2)/8. Power iteration gives a Rayleigh quotient, a lower estimate
of lambda2, so these are estimates, not certificates.
"""
import random

ITERS = 600


def equations(n, rnd):
    while True:
        s = [v for v in range(n) for _ in range(4)]
        rnd.shuffle(s)
        eqs = [s[i:i + 3] for i in range(0, len(s), 3)]
        if all(len(set(e)) == 3 for e in eqs):
            return eqs


def lambda2(eqs, n, rnd):
    m = len(eqs)
    occ = [[] for _ in range(n)]
    for j, e in enumerate(eqs):
        for v in e:
            occ[v].append(j)
    nbrs = [[k for v in e for k in occ[v] if k != j] for j, e in enumerate(eqs)]
    x = [rnd.gauss(0, 1) for _ in range(m)]
    rq = 0.0
    for _ in range(ITERS):
        mean = sum(x) / m
        x = [a - mean for a in x]
        y = [9 * x[j] + sum(x[k] for k in nbrs[j]) for j in range(m)]   # A + 9I is PSD
        num = sum(a * b for a, b in zip(x, y))
        den = sum(a * a for a in x)
        rq = num / den - 9
        norm = sum(b * b for b in y) ** 0.5
        x = [b / norm for b in y]
    return rq


if __name__ == "__main__":
    rnd = random.Random(2026)
    print("n, m, lambda2 estimate, spectral gap, c2 >= gap/8")
    for n in (300, 1200, 4800):
        for _ in range(3):
            eqs = equations(n, rnd)
            l2 = lambda2(eqs, n, rnd)
            print(f"{n}, {len(eqs)}, {l2:.3f}, {9 - l2:.3f}, {(9 - l2) / 8:.3f}", flush=True)
