"""Polynomial-time recognizers for known tractable CNF families.

Each recognizer takes (n, clauses) for one variable-disjoint component of a
residual formula with no unit or empty clauses, and returns one of

    None                                   not in this family (declined)
    ("SAT", {var: bool})                   a model of the component
    ("UNSAT", lemmas, extra)               RUP lemmas ending in (), or extra
                                           carrying XOR, projection or spectral evidence

Lemmas are clauses that unit propagation derives from the original formula
plus earlier lemmas, so check.py can verify them without trusting this code.

The spectral recognizer receives the complete original input. It can use a
proper-triple subformula, preserving clause multiplicities. Voting normally
runs on normalized components. See README.md for references.
"""
from itertools import combinations, product
import sys
from pathlib import Path

from cnf import Propagator, satisfies, variables
from parity_one import PARITY_ONE, parity_one
from parity_plus import PARITY_PLUS, parity_plus
from spectral import SPECTRAL, spectral_refutation

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scc"))
from two_sat import solve_if_2cnf  # noqa: E402
from _binary_coverage import solve_certified  # noqa: E402


def _key_from_bits(bits, vs):
    return {v: bits[v - 1] == "1" for v in vs}


# --- 2-SAT ------------------------------------------------------------------

def two_sat(n, clauses):
    if any(len(c) > 2 for c in clauses):
        return None
    answer = solve_if_2cnf(n, clauses)
    if answer["status"] == "SAT":
        return "SAT", _key_from_bits(answer["key"], variables(clauses))
    cert = answer["two_sat"]["certificate"]
    if "empty_clause" in cert:
        return "UNSAT", [()], None
    x = cert["variable"]
    # x reaches -x through binary clauses, so (-x) is RUP; then -x reaches x.
    return "UNSAT", [(-x,), ()], None


# --- Horn, dual Horn and renamable Horn --------------------------------------

def _horn_with_renaming(n, clauses, flip):
    """flip[v] True means v is renamed. Unit propagation, then the minimal model."""
    P = Propagator(n, clauses)
    if P.initial() is not None:
        return "UNSAT", [()], None
    key = {}
    for v in variables(clauses):
        val = P.val[v]
        # A renamed Horn formula defaults each renamed variable to false.
        key[v] = (val == 1) if val else flip.get(v, False)
    return "SAT", key


def horn(n, clauses):
    if any(sum(x > 0 for x in c) > 1 for c in clauses):
        return None
    return _horn_with_renaming(n, clauses, {})


def dual_horn(n, clauses):
    if any(sum(x < 0 for x in c) > 1 for c in clauses):
        return None
    return _horn_with_renaming(n, clauses, {v: True for v in variables(clauses)})


def renamable_horn(n, clauses):
    """Lewis (1978): a renaming exists iff the 2-CNF of all literal pairs is SAT.

    With r_v meaning "flip v", literal l stays positive unless renamed, and the
    condition "not both a and b positive after renaming" is the clause (a or b)
    over the r variables, with the same signs.
    """
    pairs = [p for c in clauses for p in combinations(c, 2)]
    if not pairs:
        return _horn_with_renaming(n, clauses, {})
    answer = solve_if_2cnf(n, pairs)
    if answer["status"] != "SAT":
        return None
    flip = {v: answer["key"][v - 1] == "1" for v in variables(clauses)}
    return _horn_with_renaming(n, clauses, flip)


# --- LockLab binary coverage (Paper 06) ----------------------------------------

def binary_coverage(n, clauses):
    if any(len(c) > 3 for c in clauses):
        return None
    if all(len(c) <= 2 for c in clauses):
        return two_sat(n, clauses)
    answer = solve_certified(n, clauses)
    if answer is None:
        return None
    if answer["status"] == "SAT":
        return "SAT", _key_from_bits(answer["key"], variables(clauses))
    # Derived binary clauses are resolvents of two input triples, hence RUP.
    lemmas = [tuple(c) for c in answer["coverage"]["clauses"] if len(c) == 2]
    cert = answer["two_sat"]["certificate"]
    if "variable" in cert:
        x = cert["variable"]
        lemmas += [(-x,), ()]
    else:
        lemmas.append(())
    return "UNSAT", lemmas, None


# --- Affine (XOR-SAT) ---------------------------------------------------------

AFFINE_MAX_ARITY = 6


def _group_relation(vs, group):
    """All assignments to vs (tuple of bits) satisfying every clause in group."""
    index = {v: i for i, v in enumerate(vs)}
    rel = []
    for bits in product((0, 1), repeat=len(vs)):
        if all(any(bits[index[abs(x)]] == (x > 0) for x in c) for c in group):
            rel.append(bits)
    return rel


def _affine_equations(vs, rel):
    """Return linear equations (subset of vs, rhs) cutting out rel, or None."""
    if not rel:
        return None
    k = len(vs)
    as_int = [sum(b << i for i, b in enumerate(bits)) for bits in rel]
    a0 = as_int[0]
    span = {x ^ a0 for x in as_int}
    # rel = a0 + span is affine iff span is closed under XOR (a subspace).
    if any((x ^ y) not in span for x in span for y in span):
        return None
    equations = []
    for w in range(1, 1 << k):
        if all(bin(w & d).count("1") % 2 == 0 for d in span):
            rhs = bin(w & a0).count("1") % 2
            equations.append((tuple(vs[i] for i in range(k) if w >> i & 1), rhs))
    return equations


def affine(n, clauses):
    groups = {}
    for c in clauses:
        groups.setdefault(tuple(sorted({abs(x) for x in c})), []).append(c)
    if any(len(vs) > AFFINE_MAX_ARITY for vs in groups):
        return None
    eqs = []                      # (vars, rhs, source clauses)
    for vs, group in groups.items():
        found = _affine_equations(vs, _group_relation(vs, group))
        if found is None:
            return None
        eqs += [(e_vs, rhs, group) for e_vs, rhs in found]

    vs_all = variables(clauses)
    bit = {v: i for i, v in enumerate(vs_all)}
    pivots = {}                   # pivot bit -> (mask, rhs, combo)
    for j, (e_vs, rhs, _) in enumerate(eqs):
        mask = sum(1 << bit[v] for v in e_vs)
        combo = 1 << j
        while mask:
            p = mask.bit_length() - 1
            if p not in pivots:
                pivots[p] = (mask, rhs, combo)
                break
            pm, pr, pc = pivots[p]
            mask, rhs, combo = mask ^ pm, rhs ^ pr, combo ^ pc
        else:
            if rhs:
                used = [eqs[i] for i in range(len(eqs)) if combo >> i & 1]
                cert = dict(equations=[dict(vars=list(e_vs), rhs=r,
                                            clauses=[list(c) for c in src])
                                       for e_vs, r, src in used])
                lemmas = sorted({tuple(c) for _, _, src in used for c in src})
                return "UNSAT", lemmas, dict(xor=cert)
    value = [0] * len(vs_all)
    for p in sorted(pivots):
        mask, rhs, _ = pivots[p]
        rest = mask & ~(1 << p)
        s = rhs
        while rest:
            q = rest.bit_length() - 1
            s ^= value[q]
            rest &= ~(1 << q)
        value[p] = s
    return "SAT", {v: bool(value[bit[v]]) for v in vs_all}


# --- Matched formulas ---------------------------------------------------------

def matched(n, clauses):
    """Franco and Van Gelder (2003): a matching that saturates the clauses,
    each clause matched to a distinct variable it contains, makes the formula
    satisfiable. Kuhn's augmenting paths, O(m * total literals)."""
    vs = variables(clauses)
    if len(clauses) > len(vs):
        return None
    owner = {}

    def augment(i, seen):
        for x in clauses[i]:
            v = abs(x)
            if v in seen:
                continue
            seen.add(v)
            if v not in owner or augment(owner[v], seen):
                owner[v] = i
                return True
        return False

    sys.setrecursionlimit(max(10_000, 4 * len(clauses) + 100))
    for i in range(len(clauses)):
        if not augment(i, set()):
            return None
    key = {v: False for v in vs}
    for v, i in owner.items():
        key[v] = next(x for x in clauses[i] if abs(x) == v) > 0
    return "SAT", key


# --- Bounded-width Davis-Putnam elimination -------------------------------------

ELIM_WIDTH = 10
ELIM_GROWTH = 3          # clause budget = GROWTH * m + 500
ELIM_WORK = 400_000      # total resolution attempts


def elimination(n, clauses, width=None, growth=None, work=None):
    """Resolve variables away in greedy min-product order (Davis-Putnam 1960).

    Declines once a resolvent is wider than `width`, the clause set exceeds
    its budget, or the work cap is reached, so the running time is polynomial.
    This is a sufficient test for small elimination width under the greedy
    order, which contains formulas of bounded treewidth with a good order.
    """
    width = ELIM_WIDTH if width is None else width
    growth = ELIM_GROWTH if growth is None else growth
    work = ELIM_WORK if work is None else work
    budget = growth * len(clauses) + 500
    db = set(frozenset(c) for c in clauses)
    occ = {}
    for c in db:
        for x in c:
            occ.setdefault(x, set()).add(c)
    parents = {}
    eliminated = []
    live = set(variables(clauses))
    attempts = 0

    def trace(empty):
        out, seen, stack = [], set(), [(empty, False)]
        while stack:
            c, done = stack.pop()
            if done:
                out.append(tuple(sorted(c, key=lambda x: (abs(x), x))))
                continue
            if c in seen or c not in parents:
                continue
            seen.add(c)
            stack.append((c, True))
            stack.extend((p, False) for p in parents[c])
        return out

    def cost(u):
        # Min-degree in the primal graph, then the resolvent count.
        P, N = occ.get(u, ()), occ.get(-u, ())
        near = {abs(x) for c in P for x in c} | {abs(x) for c in N for x in c}
        return len(near), len(P) * len(N), u

    def subsumed(r):
        x = min(r, key=lambda y: len(occ.get(y, ())))
        return any(c <= r for c in occ.get(x, ()))

    while live:
        v = min(live, key=cost)
        P, N = list(occ.get(v, ())), list(occ.get(-v, ()))
        attempts += len(P) * len(N)
        if attempts > work:
            return None
        new = []
        for p in P:
            for q in N:
                r = (p | q) - {v, -v}
                if any(-x in r for x in r):
                    continue
                if len(r) > width:
                    return None
                r = frozenset(r)
                if r not in db and r not in parents:
                    parents[r] = (p, q)
                    if not r:
                        return "UNSAT", trace(r), None
                    new.append(r)
        for c in P + N:
            db.discard(c)
            for x in c:
                occ[x].discard(c)
        eliminated.append((v, P + N))
        live.discard(v)
        for r in new:
            if r in db or subsumed(r):
                continue
            # Drop clauses that the new resolvent subsumes.
            x = min(r, key=lambda y: len(occ.get(y, ())))
            for c in [c for c in occ.get(x, ()) if r < c]:
                db.discard(c)
                for y in c:
                    occ[y].discard(c)
            db.add(r)
            for y in r:
                occ.setdefault(y, set()).add(r)
        if len(db) > budget:
            return None

    key = {}
    for v, cls in reversed(eliminated):
        key[v] = False
        for c in cls:
            if not any(key.get(abs(x), False) == (x > 0) for x in c if abs(x) != v):
                if v in c:
                    key[v] = True
                    break
    return "SAT", key


MAJORITY = "majority vote"


def majority_vote(n, clauses):
    """Classical occurrence majority, with ties set to false. SAT or decline."""
    votes = {}
    for clause in clauses:
        for lit in clause:
            var = abs(lit)
            votes[var] = votes.get(var, 0) + (1 if lit > 0 else -1)
    key = {v: count > 0 for v, count in votes.items()}
    return ("SAT", key) if satisfies(key, clauses) else None


METHODS = {
    "2-SAT": two_sat,
    "Horn": horn,
    "dual Horn": dual_horn,
    "renamable Horn": renamable_horn,
    "LockLab binary coverage": binary_coverage,
    "affine (XOR)": affine,
    "matched": matched,
    "bounded elimination": elimination,
}
LEGACY_ORDER = tuple(METHODS)
METHODS.update({MAJORITY: majority_vote, SPECTRAL: spectral_refutation})
NINE_ORDER = tuple(METHODS)
# Keep the older orders reproducible. Try the specialized test before elimination.
METHODS[PARITY_ONE] = parity_one
METHODS[PARITY_PLUS] = parity_plus
