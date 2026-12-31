"""Opt-in Frontier backdoor for recognized graph parity plus extra triples.

Pass the original ordered clauses, including repeated rows. The fixed budget
uses their canonical DIMACS bit length. This module is separate from direct
method 10 and never falls back to the adaptive tree.
"""
from collections import defaultdict

from backdoor import solve_with_backdoor
from parity_one import _bridgeless
from parity_plus import _split


def graph_order(n, rows):
    """Return ordered non-tree edges and input bits, or None before branching."""
    if type(n) is not int or n < 6 or n > len(rows) * 3:
        return None
    data = _split(n, rows)
    if data is None:
        return None
    blocks, extras, names = data
    if not extras or names != list(range(1, n + 1)) or len(blocks) * 3 != 2 * n:
        return None

    # Equations are vertices. Each variable must be a single edge.
    triples = sorted(t for t, _, _ in blocks)
    ends = defaultdict(list)
    for u, triple in enumerate(triples):
        for x in triple:
            ends[x].append(u)
    adj = [{} for _ in triples]
    for x, pair in ends.items():
        if len(pair) != 2:
            return None
        u, v = pair
        if v in adj[u]:
            return None
        adj[u][v] = adj[v][u] = x
    if not _bridgeless(adj):  # Also checks connectivity.
        return None

    # Use the same deterministic tree and reverse traversal as the archive.
    visited = {0}
    walk = [0]
    tree = set()
    for u in walk:
        for v, x in sorted(adj[u].items()):
            if v not in visited:
                walk.append(v)
                visited.add(v)
                tree.add(x)
    basis = list(dict.fromkeys(x for u in reversed(walk)
                               for x in triples[u] if x not in tree))
    bits = 8 * (len(f'p cnf {n} {len(rows)}\n')
                + sum(len(' '.join(map(str, c))) + 3 for c in rows))
    if (1 << len(basis)) > bits ** 3:
        return None
    return basis, bits


def run(n, rows):
    """Return the audit record (basis, N_bits, answer) or None on decline."""
    prepared = graph_order(n, rows)
    if prepared is None:
        return None
    order, bits = prepared
    # Fixing the chords leaves a tree. Unit propagation then determines
    # every remaining edge or finds a contradiction.
    result = solve_with_backdoor(n, rows, order, max_leaves=1 << len(order),
                                 order=(), decompose=False, probing=False, autarky=False)
    stats = result['stats']
    assert result['status'] in ('SAT', 'UNSAT')
    assert stats['depth'] <= len(order) and stats['nodes'] < 2 * (1 << len(order))
    assert stats['leaves'] <= 1 << len(order) <= bits ** 3
    return dict(basis=order, N_bits=bits, answer=result)


def solve(n, rows):
    """Return a standard Frontier answer, including UNKNOWN outside the promise."""
    record = run(n, rows)
    if record is None:
        return dict(status='UNKNOWN')
    return record['answer']
