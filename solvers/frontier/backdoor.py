"""Backdoors into Frontier's tractable classes. See BACKDOORS.md.

    from backdoor import deletion_backdoor, backdoor_tree, solve_with_backdoor

    deletion_backdoor(n, rows, "Horn")   -> dict(lower, upper, variables)
    exact_backdoor(n, rows, "Horn")      -> smallest deletion backdoor, if found in budget
    solve_by_backdoor(n, rows, "Horn")   -> find it, then decide by branching on it
    backdoor_tree(n, rows)               -> Frontier answer plus tree statistics
    backdoor_tree(n, rows, rule="shortest", max_leaves=None)
                                         -> same, with a proven worst-case leaf bound
    solve_with_backdoor(n, rows, B)      -> branch on the variables of B only

Answers pass through check.py. SAT carries a key. UNSAT carries RUP lemmas
ending in (), or an XOR or spectral refutation at the root only.
"""
import sys
from collections import Counter
from time import perf_counter

from cnf import Propagator, normalize, satisfies
from pipeline import DEFAULT_ORDER, PARITY_ONE, PARITY_PLUS, SPECTRAL, solve

CLASSES = ("2-CNF", "Horn", "dual Horn")


# --- Deletion backdoors: exact intervals for 2-CNF, Horn and dual Horn ----------

def _relevant(clauses, kind):
    """For each clause, the variables that count against the class, and how
    many of them may remain: 2 for 2-CNF, 1 for Horn and dual Horn."""
    if kind == "2-CNF":
        return [({abs(x) for x in c}, 2) for c in clauses]
    positive = kind == "Horn"
    return [({abs(x) for x in c if (x > 0) == positive}, 1) for c in clauses]


def _cover_interval(clauses, kind):
    """Greedy deletion set (upper bound) and a lower bound.

    A clause with s relevant variables, of which a may remain, needs s - a of
    them deleted. Greedy deletes the variable in most clauses that still need
    one. Lower bound: clauses with pairwise disjoint relevant variables need
    their deletions separately, and for Horn so do the edges of a matching.
    """
    req = [(frozenset(s), len(s) - a) for s, a in _relevant(clauses, kind) if len(s) > a]
    need = [k for _, k in req]
    occ = {}
    for i, (s, _) in enumerate(req):
        for v in s:
            occ.setdefault(v, []).append(i)
    chosen = set()
    while any(need):
        v = min((u for u in occ if u not in chosen),
                key=lambda u: (-sum(need[i] > 0 for i in occ[u]), u))
        chosen.add(v)
        for i in occ[v]:
            if need[i]:
                need[i] -= 1
    used, packed = set(), 0
    for s, k in sorted(req, key=lambda r: (len(r[0]), sorted(r[0]))):
        if not s & used:
            used |= s
            packed += k
    lower = packed
    if kind != "2-CNF":
        used, matched = set(), 0
        for s, _ in req:
            vs = sorted(s)
            for i, a in enumerate(vs):
                for b in vs[i + 1:]:
                    if a not in used and b not in used:
                        used |= {a, b}
                        matched += 1
        lower = max(lower, matched)
    return lower, chosen


def in_class(clauses, kind):
    if kind == "2-CNF":
        return all(len(c) <= 2 for c in clauses)
    sign = 1 if kind == "Horn" else -1
    return all(sum((x > 0) == (sign > 0) for x in c) <= 1 for c in clauses)


def deletion_backdoor(n, rows, kind):
    """Interval [lower, upper] for the smallest deletion backdoor into `kind`.

    `variables` is a backdoor of size `upper`. Deleting its variables from every
    clause leaves a formula in the class, so every assignment to it does too.
    """
    if kind not in CLASSES:
        raise ValueError(f"unknown class {kind!r}")
    clauses = normalize(n, rows)
    lower, chosen = _cover_interval(clauses, kind)
    rest = [tuple(x for x in c if abs(x) not in chosen) for c in clauses]
    if not in_class(rest, kind):
        raise RuntimeError("deletion backdoor check failed")
    return dict(lower=lower, upper=len(chosen), variables=sorted(chosen))


# --- Exact minimum deletion backdoors (fixed-parameter search) ------------------

class _Budget(Exception):
    pass


def _vc_lower(adj):
    """Size of a greedy maximal matching: every cover needs one end of each edge."""
    used, size = set(), 0
    for v in sorted(adj, key=lambda u: len(adj[u])):
        if v in used:
            continue
        for u in adj[v]:
            if u not in used:
                used |= {u, v}
                size += 1
                break
    return size


def _vertex_cover(adj, k, counter, max_nodes):
    """A vertex cover of size <= k, or None. adj: dict v -> set of neighbours.

    Standard bounded search tree: isolated vertices are dropped, a vertex of
    degree one gives way to its neighbour, a vertex of degree > k must be in
    the cover, otherwise branch on a maximum-degree vertex v: either v, or all
    of its (at least two) neighbours. Pruned by the matching lower bound.
    """
    counter[0] += 1
    if counter[0] > max_nodes:
        raise _Budget
    adj = {v: set(ns) for v, ns in adj.items() if ns}
    taken = []

    def take(v):
        for u in adj.pop(v):
            adj[u].discard(v)
            if not adj[u]:
                del adj[u]
        taken.append(v)

    changed = True
    while changed and adj:
        changed = False
        for v in list(adj):
            if v not in adj:
                continue
            if len(adj[v]) > k - len(taken):
                take(v)
                changed = True
            elif len(adj[v]) == 1:
                take(next(iter(adj[v])))
                changed = True
            if len(taken) > k:
                return None
    if not adj:
        return taken
    budget = k - len(taken)
    if budget <= 0 or _vc_lower(adj) > budget:
        return None
    v = max(adj, key=lambda u: (len(adj[u]), -u))
    for branch in ([v], sorted(adj[v])):
        if len(branch) > budget:
            continue
        sub = {u: set(ns) for u, ns in adj.items()}
        for x in branch:
            for u in sub.pop(x, ()):
                sub[u].discard(x)
        found = _vertex_cover(sub, budget - len(branch), counter, max_nodes)
        if found is not None:
            return taken + branch + found
    return None


def _pack_lower(req):
    used, packed = set(), 0
    for s, a in sorted(req, key=lambda r: (len(r[0]), sorted(r[0]))):
        if not s & used:
            used |= s
            packed += len(s) - a
    return packed


def _hitting(req, k, counter, max_nodes):
    """Delete <= k variables so that each set keeps at most `a` of its members.

    Some a + 1 remaining members of an unmet set must lose one, so branch on
    each of them (three ways for 2-CNF). Pruned by the disjoint-packing bound.
    """
    counter[0] += 1
    if counter[0] > max_nodes:
        raise _Budget
    req = [(s, a) for s, a in req if len(s) > a]
    if not req:
        return []
    if k <= 0 or _pack_lower(req) > k:
        return None
    occ = Counter(v for s, _ in req for v in s)
    s, a = min(req, key=lambda r: (len(r[0]) - r[1], -sum(occ[v] for v in r[0])))
    for v in sorted(s, key=lambda u: (-occ[u], u))[:a + 1]:
        found = _hitting([(t - {v}, b) for t, b in req], k - 1, counter, max_nodes)
        if found is not None:
            return [v] + found
    return None


def exact_backdoor(n, rows, kind, max_nodes=200_000):
    """Smallest deletion backdoor into `kind`, by iterative deepening.

    Horn and dual Horn reduce to vertex cover, searched in O(1.47^k)-style
    branching; 2-CNF to hitting sets, searched in O(3^k). Both run in
    2^O(k) * poly(n) time for a backdoor of size k (Nishimura, Ragde and
    Szeider 2004). Returns dict(size, variables, exact, lower, upper, nodes):
    exact=False means the node budget ran out, and [lower, upper] then bounds
    the minimum, with `variables` a backdoor of size `upper`.
    """
    clauses = normalize(n, rows)
    greedy = deletion_backdoor(n, rows, kind)
    lower, best = greedy["lower"], greedy["variables"]
    counter = [0]
    req = [(frozenset(s), a) for s, a in _relevant(clauses, kind) if len(s) > a]
    adj = {}
    if kind != "2-CNF":
        for s, _ in req:
            for v in s:
                adj.setdefault(v, set()).update(s - {v})
    exact = True
    try:
        for k in range(lower, len(best)):
            found = (_vertex_cover(adj, k, counter, max_nodes) if kind != "2-CNF"
                     else _hitting(req, k, counter, max_nodes))
            if found is not None:
                best = sorted(found)
                break
            lower = k + 1                       # no backdoor of size k exists
        else:
            lower = len(best)
    except _Budget:
        exact = False
    rest = [tuple(x for x in c if abs(x) not in set(best)) for c in clauses]
    if not in_class(rest, kind):
        raise RuntimeError("exact backdoor check failed")
    return dict(size=len(best) if exact else None, variables=best, exact=exact,
                lower=len(best) if exact else lower, upper=len(best), nodes=counter[0])


def solve_by_backdoor(n, rows, kind, max_nodes=200_000):
    """Find a smallest deletion backdoor into `kind`, then decide the formula by
    branching on it with only that class's recognizer: 2^O(k) * poly(n) time."""
    d = exact_backdoor(n, rows, kind, max_nodes=max_nodes)
    answer = solve_with_backdoor(n, rows, d["variables"], probing=False, autarky=False,
                                 order=("2-SAT" if kind == "2-CNF" else kind,))
    answer["backdoor"] = d
    return answer


# --- Backdoor trees over the full Frontier pipeline -----------------------------

def _pick(clauses, P):
    """Unassigned variable occurring most often in unsatisfied wide clauses."""
    wide, any_free = Counter(), Counter()
    for c in clauses:
        if any(P.value(x) == 1 for x in c):
            continue
        free = [abs(x) for x in c if P.value(x) == 0]
        any_free.update(free)
        if len(free) >= 3:
            wide.update(free)
    count = wide or any_free
    if not count:
        return None
    return min(count, key=lambda v: (-count[v], v))


def worst_case_leaves(m, width=3):
    """Most leaves the shortest-clause rule can produce when m variables occur in
    unsatisfied clauses and no such clause has more than `width` free literals:
    B(0) = 1 and B(m) = B(m-1) + ... + B(m-min(width, m)). For width 3 this is the
    tribonacci sequence 1, 1, 2, 4, 7, 13, ..., which grows like 1.8393^m."""
    if width < 2:
        return 1
    b = [1]
    for i in range(1, m + 1):
        b.append(sum(b[max(0, i - width):i]))
    return b[m]


def _shortest_bound(n, clauses):
    """The measure and width after root propagation, and the resulting leaf bound."""
    P = Propagator(n, clauses)
    if P.initial() is not None:
        return dict(bound_variables=0, bound_width=0, bound_leaves=1)
    free, width = set(), 0
    for c in clauses:
        if any(P.value(x) == 1 for x in c):
            continue
        lits = [abs(x) for x in c if P.value(x) == 0]
        free.update(lits)
        width = max(width, len(lits))
    return dict(bound_variables=len(free), bound_width=width,
                bound_leaves=worst_case_leaves(len(free), width))


def _pick_shortest(clauses, P):
    """A literal from a shortest unsatisfied clause.

    Its variable occurs most often in shortest clauses, then in all unsatisfied
    clauses, then has the lowest index. Its sign is the one those shortest clauses
    use more often, so the first branch satisfies them. Branching only on such
    literals bounds the tree by worst_case_leaves; see BACKDOORS.md for the proof."""
    best, short, every = None, Counter(), Counter()
    for c in clauses:
        if any(P.value(x) == 1 for x in c):
            continue
        free = [x for x in c if P.value(x) == 0]
        if not free:
            continue
        every.update(abs(x) for x in free)
        if best is None or len(free) < best:
            best, short = len(free), Counter()
        if len(free) == best:
            short.update(free)
    if not short:
        return None
    var = Counter()
    for x, k in short.items():
        var[abs(x)] += k
    v = min(var, key=lambda u: (-var[u], -every[u], u))
    return v if short[v] >= short[-v] else -v


def _weaken(lemma, path):
    lits = set(lemma) | {-x for x in path}
    if any(-x in lits for x in lits):
        return None
    return tuple(sorted(lits, key=lambda x: (abs(x), x)))


def backdoor_tree(n, rows, *, branch_order=None, max_leaves=4096, max_seconds=None, complete=False,
                  rule="frequency", **options):
    """Branch until the Frontier pipeline decides every leaf.

    branch_order: if given, branch only on these variables, in this order. The tree is
           then a strong backdoor test: UNKNOWN if some full branch is undecided.
    complete: keep exploring after a SAT leaf, so `leaves` measures the whole
              tree rather than the path to the first solution.
    rule: how to choose a branching variable when branch_order is not given.
          "frequency" (the default): the variable occurring most often in
          unsatisfied clauses with three or more free literals. No bound below 2^n.
          "shortest": a literal from a shortest unsatisfied clause. The tree then
          has at most stats["bound_leaves"] leaves, about 1.8393^m for 3-CNF with
          m relevant variables, whatever the pipeline decides at each node.
    max_leaves, max_seconds: give up (UNKNOWN, capped) beyond these limits.
          max_leaves=None removes the leaf limit.
    options: passed to pipeline.solve.
    Returns pipeline-style answer with stats leaves, nodes, depth, leaf_methods,
    plus bound_variables, bound_width and bound_leaves under the shortest rule.
    """
    if rule not in ("frequency", "shortest"):
        raise ValueError("rule must be 'frequency' or 'shortest'")
    clauses = normalize(n, rows)
    # Spectral evidence is global. A parity or projection proof also cannot
    # be weakened under assumptions. Keep the prior child order so that
    # a parity-only answer never displaces an available RUP refutation.
    if "order" in options:
        options["order"] = tuple(options["order"])
    child_options = dict(options, order=tuple(
        name for name in options.get("order", DEFAULT_ORDER) if name not in (SPECTRAL, PARITY_ONE, PARITY_PLUS)))
    order = list(branch_order) if branch_order is not None else None
    pick = _pick if rule == "frequency" else _pick_shortest
    stats = dict(leaves=0, nodes=0, depth=0, leaf_methods=Counter())
    if rule == "shortest" and order is None:
        stats.update(_shortest_bound(n, clauses))
    key_found = None
    root_xor = root_spectral = root_projection = None
    start = perf_counter()
    sys.setrecursionlimit(max(1000, 4 * n + 100))

    class Abort(Exception):
        pass

    def node(path):
        """Return a list of lemmas whose last is the clause -path, or None if a
        SAT leaf lies below (when not building a refutation)."""
        nonlocal key_found, root_xor, root_spectral, root_projection
        stats["nodes"] += 1
        if max_seconds is not None and perf_counter() - start > max_seconds:
            stats["timed_out"] = True
            raise Abort
        stats["depth"] = max(stats["depth"], len(path))
        answer = (solve(n, clauses + [(x,) for x in path], **child_options)
                  if path else solve(n, rows, **options))
        status = answer["status"]
        proof = answer.get("proof")
        # A parity (XOR) certificate cannot be weakened by a branch, but at the
        # root no weakening is needed.
        root_parity = status == "UNSAT" and not path and answer.get("xor")
        projected = status == "UNSAT" and not path and answer.get("projection")
        global_refutation = status == "UNSAT" and not path and answer.get("spectral")
        if (status == "SAT" or (status == "UNSAT" and proof and not proof[-1])
                or root_parity or projected or global_refutation):
            stats["leaves"] += 1
            stats["leaf_methods"][answer.get("method") or "+".join(sorted(set(answer.get("methods") or []))) or "simplification"] += 1
            if max_leaves is not None and stats["leaves"] > max_leaves:
                raise Abort
            if status == "SAT":
                if key_found is None:
                    key_found = answer["key"]
                if not complete:
                    raise Abort
                return None
            if global_refutation:
                root_spectral = answer["spectral"]
                return []
            if projected:
                root_projection = projected
                return list(proof)
            if root_parity:
                root_xor = answer["xor"]
                return list(proof)
            out = [w for w in (_weaken(c, path) for c in proof) if w is not None]
            return out
        P = Propagator(n, clauses)
        P.initial()
        P.assume(list(path))
        if order is None:
            v = pick(clauses, P)                # a literal; its true branch comes first
        else:
            v = next((u for u in order if not P.value(u)), None)
        if v is None:
            raise Abort                         # undecided with nothing to branch on
        left = node(path + [v])
        right = node(path + [-v])
        if left is None or right is None:
            return None
        return left + right + [_weaken((), path)]

    try:
        proof = node([])
        aborted = False
    except Abort:
        proof, aborted = None, True
    stats["leaf_methods"] = dict(stats["leaf_methods"])
    if key_found is not None:
        if not satisfies({v: key_found[v - 1] == "1" for v in range(1, n + 1)}, clauses):
            raise RuntimeError("backdoor tree assignment failed the original formula")
        return dict(status="SAT", key=key_found, stats=stats, complete=not aborted)
    if aborted or proof is None:
        capped = max_leaves is not None and stats["leaves"] > max_leaves
        return dict(status="UNKNOWN", stats=stats, capped=capped or bool(stats.get("timed_out")))
    out = dict(status="UNSAT", proof=[list(c) for c in proof], stats=stats)
    if root_projection is not None:
        out["projection"] = root_projection
    if root_xor is not None:
        out["xor"] = root_xor
    if root_spectral is not None:
        out["spectral"] = root_spectral
    return out


def solve_with_backdoor(n, rows, B, **kwargs):
    """Decide the formula by branching on the variables of B only."""
    return backdoor_tree(n, rows, branch_order=B, **kwargs)


if __name__ == "__main__":
    from check import check
    import families as fam
    for label, (n, rows) in (("pigeonhole 5->4", fam.pigeonhole(4)),
                             ("random 3-SAT n=40 ratio 4.26", fam.random_3sat(40, 4.26, 7)),
                             ("random 3-SAT n=40 ratio 5", fam.random_3sat(40, 5.0, 3))):
        print(label, f"({n} variables, {len(rows)} clauses)")
        for kind in CLASSES:
            d = deletion_backdoor(n, rows, kind)
            print(f"  {kind:9} deletion backdoor between {d['lower']} and {d['upper']}")
        t = backdoor_tree(n, rows, complete=True)
        if t["status"] != "UNKNOWN":
            check(n, rows, t)
        s = t["stats"]
        print(f"  Frontier tree: {t['status']}, {s['leaves']} leaves, depth {s['depth']}, "
              f"leaf methods {s['leaf_methods']}")
