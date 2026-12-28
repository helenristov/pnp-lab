"""Find symmetries (automorphisms) of a CNF formula, with no family-specific code.

A symmetry is a renaming of variables, possibly with sign flips, that maps
the set of clauses onto itself. Every symmetry returned has been checked
clause by clause, so the search heuristics below can miss symmetries but
never return a wrong one.

Method: colour refinement on the literal-clause graph finds variables that
look alike. For each such pair (u, v) the graph is refined again with u and
v marked, and the remaining choices are completed by keeping every variable
where it is when possible. The candidate is then verified. Finally the set
is closed under conjugation by the found symmetries, which turns, for
example, swaps (1 i) into all swaps (i k).

A symmetry is returned as a list `perm` of length n: variable v (0-based)
maps to variable perm[v] >> 1, negated if perm[v] & 1.
"""
import heapq
from collections import Counter
from time import perf_counter


def _graph(n, rows):
    clauses = sorted({frozenset(r) for r in rows}, key=sorted)
    node = lambda lit: 2 * (abs(lit) - 1) + (lit < 0)
    adj = [[] for _ in range(2 * n + len(clauses))]
    for j, c in enumerate(clauses):
        for lit in c:
            adj[node(lit)].append(2 * n + j)
            adj[2 * n + j].append(node(lit))
    init = [0] * (2 * n) + [1 + len(c) for c in clauses]
    return clauses, adj, init


def _refine(adj, n2, ca, cb):
    """Refine two colourings of the same graph together. None if they differ."""
    count = None
    while True:
        def sig(c):
            return [(c[x], c[x ^ 1] if x < n2 else -1, tuple(sorted(c[y] for y in nb)))
                    for x, nb in enumerate(adj)]
        sa, sb = sig(ca), sig(cb)
        if Counter(sa) != Counter(sb):
            return None
        ids = {s: i for i, s in enumerate(sorted(set(sa)))}
        ca, cb = [ids[s] for s in sa], [ids[s] for s in sb]
        if len(ids) == count:
            return ca, cb
        count = len(ids)


def _complete(n, ca, cb):
    """Map literal nodes colour by colour, keeping shared nodes in place."""
    n2 = 2 * n
    groups_a, groups_b = {}, {}
    for x in range(n2):
        groups_a.setdefault(ca[x], []).append(x)
        groups_b.setdefault(cb[x], []).append(x)
    image = [None] * n2
    for k, xs in groups_a.items():
        ys = groups_b[k]
        shared = set(xs) & set(ys)
        for x in shared:
            image[x] = x
        for x, y in zip(sorted(set(xs) - shared), sorted(set(ys) - shared)):
            image[x] = y
    perm = []
    for v in range(n):
        p, q = image[2 * v], image[2 * v + 1]
        if p is None or q != p ^ 1:
            return None
        perm.append(p)        # node 2w+f is exactly the code 2w+f
    return perm


def apply(perm, lit):
    code = perm[abs(lit) - 1] ^ (lit < 0)
    return -(code // 2 + 1) if code & 1 else code // 2 + 1


def is_symmetry(perm, clauses):
    cs = set(clauses)
    return all(frozenset(apply(perm, x) for x in c) in cs for c in cs)


def _conjugate(t, s):
    """t s t^-1 on literal codes."""
    n = len(t)
    inv = [0] * n
    for v, c in enumerate(t):
        inv[c >> 1] = 2 * v + (c & 1)
    out = []
    for w in range(n):
        c = inv[w]                       # t^-1 of positive literal w
        c = s[c >> 1] ^ (c & 1)
        c = t[c >> 1] ^ (c & 1)
        out.append(c)
    return out


def find(n, rows, *, time_limit=60.0, cap=5000):
    """Return (symmetries, stats). Identity is never included."""
    start = perf_counter()
    clauses, adj, init = _graph(n, rows)
    n2 = 2 * n
    base = _refine(adj, n2, init, init)[0]
    used = {abs(x) - 1 for r in rows for x in r}
    gens, seen, tried = [], set(), 0
    identity = tuple(2 * v for v in range(n))
    classes = {}
    for v in sorted(used):
        classes.setdefault(base[2 * v], []).append(2 * v)
        classes.setdefault(base[2 * v + 1], []).append(2 * v + 1)
    for members in classes.values():
        u = members[0]
        if u & 1:
            continue                     # start from a positive literal
        for v in members[1:]:
            if perf_counter() - start > time_limit:
                break
            tried += 1
            ca, cb = list(base), list(base)
            fresh = max(base) + 1
            ca[u] = cb[v] = fresh
            ca[u ^ 1] = cb[v ^ 1] = fresh + 1
            r = _refine(adj, n2, ca, cb)
            if r is None:
                continue
            perm = _complete(n, *r)
            if perm is None or tuple(perm) == identity or tuple(perm) in seen:
                continue
            if is_symmetry(perm, clauses):
                seen.add(tuple(perm))
                gens.append(perm)
    found = len(gens)
    # Explore symmetries that move the fewest variables first, so that the
    # cap keeps the simple swaps a repair is most likely to use.
    moved = lambda p: sum(c != 2 * v for v, c in enumerate(p))
    out = list(gens)
    queue = [(moved(p), i, p) for i, p in enumerate(gens)]
    heapq.heapify(queue)
    order = len(queue)
    while queue and len(out) < cap and perf_counter() - start < time_limit:
        _, _, s = heapq.heappop(queue)
        for t in gens:
            c = _conjugate(t, s)
            if tuple(c) not in seen and tuple(c) != identity:
                seen.add(tuple(c))
                out.append(c)
                order += 1
                heapq.heappush(queue, (moved(c), order, c))
                if len(out) >= cap:
                    break
    out.sort(key=moved)
    assert all(is_symmetry(p, clauses) for p in out)
    return out, dict(candidates=tried, generators=found, symmetries=len(out),
                     seconds=perf_counter() - start)
