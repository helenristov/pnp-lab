"""Extended backdoors: decision trees that may branch on defined variables. See EXTENSIONS.md.

    from extension import extend, check_extended, extended_tree, search_definitions
    N, clauses = extend(n, rows, defs)        # defs[i] = (u, v): x_(n+i+1) <-> (u and v)
    answer = extended_tree(n, rows, defs)     # unit propagation decides each leaf
    check_extended(n, rows, defs, answer)     # definitions, then check.py on the extension
    found = search_definitions(n, rows, "nested", seed=0)

A definition introduces a fresh variable x with the clauses (-x or u), (-x or v)
and (x or -u or -v), where u and v are literals over the input variables or
earlier definitions. Every model of the input extends to exactly one model of
the extension, so a refutation of the extension refutes the input, and a model
of the extension restricts to a model of the input. Together with the
definition check, a resolution refutation of the extension is an extended
resolution refutation of the input.

Definitions are "flat" when u and v are input literals, so each defined
variable is a conjunction of two input literals, and "nested" when they may
also be earlier definitions, which builds arbitrary circuits. This module is
experimental and changes nothing in the pipeline, backdoor.py or check.py.
"""
import random
import sys

from check import check
from cnf import Propagator, normalize


def _definition_clauses(n, defs):
    rows = []
    for i, (u, v) in enumerate(defs):
        x = n + i + 1
        rows += [(-x, u), (-x, v), (x, -u, -v)]
    return rows


def extend(n, rows, defs):
    """Return the variable count and normalized clauses of the extended formula."""
    N = n + len(defs)
    for i, d in enumerate(defs):
        assert len(d) == 2 and all(type(u) is int and 1 <= abs(u) <= n + i for u in d), \
            f"definition {i} uses an undefined or later variable"
    return N, normalize(N, list(rows) + _definition_clauses(n, defs))


def check_extended(n, rows, defs, answer):
    """Check that each definition uses only earlier variables, then check the
    answer against the extension with check.py, which shares no code with this
    module's search."""
    assert type(n) is int and n >= 0
    for i, d in enumerate(defs):
        assert isinstance(d, (list, tuple)) and len(d) == 2, f"definition {i} is not a pair"
        assert all(type(u) is int and 1 <= abs(u) <= n + i for u in d), \
            f"definition {i} uses an undefined or later variable"
    N = n + len(defs)
    if answer["status"] == "SAT":
        check(n, rows, dict(status="SAT", key=answer["key"][:n]))
        return
    check(N, [tuple(r) for r in rows] + _definition_clauses(n, defs), answer)


def extended_tree(n, rows, defs=(), *, width=6, max_leaves=None, complete=True):
    """DPLL over the extension, with unit propagation at every node.

    At each node the candidates are the `width` input variables that occur most
    often in shortest unsatisfied clauses, plus every unassigned defined
    variable. Each candidate is propagated both ways. A side that fails at once
    is taken immediately; otherwise the candidate with the largest product of
    (newly assigned variables + 1) over its two sides is chosen.

    Returns a check.py-style answer over the extension. UNSAT proofs list the
    clause -path for every node in post-order, ending in ().
    """
    N, clauses = extend(n, rows, defs)
    stats = dict(leaves=0, nodes=0, depth=0, defined_branches=0, definitions=len(defs))
    P = Propagator(N, clauses)
    if P.initial() is not None:
        stats.update(leaves=1, nodes=1)
        return dict(status="UNSAT", proof=[[]], stats=stats)
    sys.setrecursionlimit(max(1000, 4 * N + 100))
    found = []

    class Stop(Exception):
        pass

    def choose():
        best, short, count = None, {}, {}
        for i, c in enumerate(clauses):
            if P.nsat[i]:
                continue
            free = len(c) - P.nfalse[i]
            if best is None or free < best:
                best, short = free, {}
            if free == best:
                for x in c:
                    if not P.val[abs(x)] and abs(x) <= n:
                        short[abs(x)] = short.get(abs(x), 0) + 1
            for x in c:
                if not P.val[abs(x)]:
                    count[abs(x)] = count.get(abs(x), 0) + 1
        if best is None:
            return None                                  # every clause is satisfied
        pool = sorted(short, key=lambda v: (-short[v], -count[v], v))[:width]
        pool += [v for v in range(n + 1, N + 1) if not P.val[v] and v in count]
        if not pool:                                     # only longer clauses hold input variables
            pool = sorted(count, key=lambda v: (-count[v], v))[:width]
        choice, score = None, -1
        for v in pool:
            sizes = []
            for lit in (v, -v):
                mark = len(P.trail)
                failed = P.assume([lit]) is not None
                sizes.append(None if failed else len(P.trail) - mark)
                P.undo(mark)
            if None in sizes:
                return v if sizes[0] is None else -v     # that side is a leaf at once
            s = (sizes[0] + 1) * (sizes[1] + 1)
            if s > score:
                choice, score = (v if sizes[0] >= sizes[1] else -v), s
        return choice

    proof = []

    def node(path):
        stats["nodes"] += 1
        stats["depth"] = max(stats["depth"], len(path))
        v = choose()
        if v is None:
            found.append(["1" if P.val[i] == 1 else "0" for i in range(1, N + 1)])
            stats["leaves"] += 1
            if not complete:
                raise Stop
            return False
        if abs(v) > n:
            stats["defined_branches"] += 1
        refuted = True
        for lit in (v, -v):
            mark = len(P.trail)
            if P.assume([lit]) is not None:
                stats["leaves"] += 1
                stats["nodes"] += 1
                proof.append([-x for x in path + [lit]])
            elif not node(path + [lit]):
                refuted = False
            P.undo(mark)
            if max_leaves is not None and stats["leaves"] > max_leaves:
                raise Stop
        if refuted:
            proof.append([-x for x in path])
        return refuted

    try:
        refuted = node([])
    except Stop:
        refuted = None
    if found:
        return dict(status="SAT", key="".join(found[0]), stats=stats)
    if refuted:
        return dict(status="UNSAT", proof=proof, stats=stats)
    return dict(status="UNKNOWN", stats=stats)


def _proposal(n, rows, defs, mode, rng):
    """A candidate definition drawn from the formula's own clauses."""
    a, b = rng.sample(list(rng.choice(rows)), 2)
    flat = (-a, -b)                                       # "both literals false"
    if mode == "flat" or not defs or rng.random() < 0.4:
        return flat
    y = n + rng.randrange(len(defs)) + 1
    other = n + rng.randrange(len(defs)) + 1
    return rng.choice([(y, -a), (-y, -a), (y, other), (-y, -other), (-y, other)])


def search_definitions(n, rows, mode, *, seed=0, steps=8, proposals=8, width=6, max_leaves=50_000):
    """Greedy search: add the proposed definition that most reduces the
    complete tree's leaves, until no proposal improves it or `steps` run out."""
    if mode not in ("flat", "nested"):
        raise ValueError("mode must be 'flat' or 'nested'")
    rng = random.Random(seed)
    defs = []
    base = extended_tree(n, rows, defs, width=width, max_leaves=max_leaves)
    best, trace, evaluations = base["stats"]["leaves"], [base["stats"]["leaves"]], 1
    status = base["status"]
    for _ in range(steps):
        tried = []
        for _ in range(proposals):
            d = _proposal(n, rows, defs, mode, rng)
            if d in tried or d in defs or abs(d[0]) == abs(d[1]):
                continue
            tried.append(d)
            t = extended_tree(n, rows, defs + [d], width=width, max_leaves=best)
            evaluations += 1
            if t["status"] == status and t["stats"]["leaves"] < best:
                best, pick = t["stats"]["leaves"], d
        if best == trace[-1]:
            break
        defs.append(pick)
        trace.append(best)
    return dict(status=status, base=trace[0], best=best, defs=defs, trace=trace,
                evaluations=evaluations)
