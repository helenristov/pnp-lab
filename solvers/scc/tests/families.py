"""Reconstruct the previous counterexample inputs in the order of each CSV."""
import random

def build_case(w, k, connected):
    # In canonical order, variables 1 to 3 are the contradictory core.
    f = [(1, 2), (1, -2), (-1, 3), (-1, -3)]
    for j in range(k):
        group = list(range(4+w*j, 4+w*(j+1)))
        # All other members for w=4. Forward offsets 1, 2, 3 for w=7.
        f += [(-x, group[(i+q) % w]) for i, x in enumerate(group) for q in (1, 2, 3)]
    n = 3+w*k
    if connected:
        s,t,u = n+1, n+2, n+3
        f += [(-s,t), (-t,u), (-u,s), (s,1)]
        f += [row for x in range(4,n+1) for row in ((s,x),(t,-x))]
        n += 3
    return n, f


def rename(n, f, seed):
    if seed == 0:
        return f
    rng = random.Random(20261219 + seed)
    idx = list(range(1, n+1))
    rng.shuffle(idx)
    flip = {j: rng.choice((1,-1)) * idx[j-1] for j in range(1,n+1)}
    lit = lambda x: flip[abs(x)] if x>0 else -flip[-x]
    rows = [(lit(x),lit(y)) for x,y in f]
    rng.shuffle(rows)
    return [row if rng.getrandbits(1) else row[::-1] for row in rows]
