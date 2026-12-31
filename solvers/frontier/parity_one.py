"""One extra proper clause on a connected, simple, bridgeless cubic parity graph.

Variables are edges. Each vertex is encoded by all four clauses excluding
one parity of its three edges. No graph labels or positions are supplied.
The result uses the existing SAT key or RUP-prefix XOR certificate format.
"""

from collections import defaultdict

PARITY_ONE = "parity plus one"


def _block(rows):
    # Sorting within each clause has already aligned the three variables.
    # The sign bits of a clause are its unique forbidden assignment.
    forbidden = {sum(x < 0 for x in row) % 2 for row in rows}
    if len(forbidden) == 1 and len(set(rows)) == 4:
        return 1 - forbidden.pop()
    return None


def _split(n, clauses):
    groups = defaultdict(list)
    for row in clauses:
        if len(row) != 3 or any(type(x) is not int or not 1 <= abs(x) <= n for x in row):
            return None
        row = tuple(sorted(row, key=abs))
        support = tuple(map(abs, row))
        if len(set(support)) != 3:
            return None
        groups[support].append(row)

    # A fresh support gives a singleton. Otherwise the extra occurrence
    # shares a support with a block, possibly duplicating one of its rows.
    exceptions = [vs for vs, group in groups.items() if len(group) != 4]
    if len(exceptions) != 1:
        return None
    vs = exceptions[0]
    unusual = groups.pop(vs)
    if len(unusual) == 1:
        extra = unusual[0]
    elif len(unusual) == 5:
        for j, extra in enumerate(unusual):
            rest = unusual[:j] + unusual[j + 1:]
            if _block(rest) is not None:
                groups[vs] = rest
                break
        else:
            return None
    else:
        return None

    ends = defaultdict(list)
    charges = []
    for u, (vs, group) in enumerate(groups.items()):
        bit = _block(group)
        if bit is None:
            return None
        charges.append(bit)
        for x in vs:
            ends[x].append(u)
    if any(abs(x) not in ends for x in extra):
        return None
    adj = [dict() for _ in charges]
    for x, pair in ends.items():
        if len(pair) != 2:
            return None
        a, b = pair
        if b in adj[a]:  # Parallel edges are outside this family.
            return None
        adj[a][b] = adj[b][a] = x
    return groups, charges, ends, adj, extra


def _bridgeless(adj):
    """Iterative low-link traversal, with no dependence on recursion limits."""
    seen = {0: 0}
    low = [0] * len(adj)
    stack = [(0, None, iter(adj[0]))]
    while stack:
        u, p, children = stack[-1]
        v = next(children, None)
        if v is None:
            stack.pop()
            if p is not None:
                if low[u] > seen[p]:
                    return False
                low[p] = min(low[p], low[u])
        elif v not in seen:
            low[v] = seen[v] = len(seen)
            stack.append((v, u, iter(adj[v])))
        elif v != p:
            low[u] = min(low[u], seen[v])
    return len(seen) == len(adj)


def parity_one(n, clauses):
    """Decide exactly the parity-plus-one component class, declining other inputs."""
    # A simple cubic graph has at least four vertices and an even vertex count.
    if len(clauses) < 17 or len(clauses) % 8 != 1:
        return None
    parts = _split(n, clauses)
    if parts is None:
        return None
    groups, charge, ends, adj, extra = parts
    if not _bridgeless(adj):
        return None

    if sum(charge) % 2:
        # Each variable cancels in the sum. Emit the actual source rows as
        # RUP lemmas too, since preprocessing can shorten original clauses.
        eqs = []
        lemmas = []
        for (vs, group), bit in zip(groups.items(), charge):
            eqs.append(dict(vars=list(vs), rhs=bit, clauses=[list(c) for c in group]))
            lemmas.extend(group)
        return "UNSAT", lemmas, dict(xor=dict(equations=eqs))

    # Avoid one selected edge in a spanning tree. Since it is not a bridge,
    # we can freely set it to satisfy its literal before solving the tree.
    # Changing this choice toggles precisely its fundamental cycle.
    chosen = abs(extra[0])
    key = dict.fromkeys(ends, False)
    key[chosen] = extra[0] > 0
    for u in ends[chosen]:
        charge[u] ^= key[chosen]
    parent = {0: None}
    order = [0]
    for u in order:
        for v, x in adj[u].items():
            if x != chosen and v not in parent:
                parent[v] = u
                order.append(v)
    for u in reversed(order[1:]):
        p = parent[u]
        key[adj[u][p]] = bool(charge[u])
        charge[p] ^= charge[u]
    if len(order) != len(adj) or charge[0]:
        raise RuntimeError("Parity graph spanning-tree invariant failed")
    return "SAT", key
