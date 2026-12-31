"""Finite check of closing trees and their translation to binary resolution.

Run with Python 3.10+ and assertions enabled. No external dependencies.
The fixture has six variables of degree four and eight distinct XOR triples.
The first four equations sum to 0 = 1. All 32 input clauses remain active.
We also add a redundant one-literal enlargement of each input by RUP.
The resolution derivation stores just the smaller input for each enlargement.

We enumerate all nonempty targets and completed witnesses on this fixture.
For each non-RUP pair satisfying PR we build a tree querying all unset
variables, and also the difference-set tree when the detection bound holds.
For every pair admitting a one-variable guard outside the target that
disagrees with the witness and keeps the padded target non-RUP, we test
the first such guard. Only the resolution derivation receives the unit.
The final proof checker replays every binary resolution including guard
removal and checks the resulting subclause of the original target.

These are finite tests of proof translation. They do not test a random graph
limit, a local consistency condition on guards, or an asymptotic lower bound.
"""

from collections import Counter
from itertools import combinations, product

if not __debug__:
    raise RuntimeError("This test requires assertions. Run without -O.")

# A signed integer is a true literal in an assignment or a disjunct in a clause.
V = tuple(range(1, 7))
ROWS = (
    ((1, 2, 3), 1), ((1, 4, 5), 0), ((2, 4, 6), 0), ((3, 5, 6), 0),
    ((4, 5, 6), 0), ((2, 3, 6), 0), ((1, 3, 5), 0), ((1, 2, 4), 0),
)
EMPTY = frozenset()
stats = Counter()


def neg(a):
    return frozenset(-x for x in a)


def dom(a):
    return frozenset(map(abs, a))


def restrict(G, a):
    false = neg(a)
    return tuple(D - false for D in G if not D & a)


F = tuple(neg(b) for row, bit in ROWS
          for b in product(*[(x, -x) for x in row])
          if sum(x > 0 for x in b) % 2 != bit)
index = {D: i for i, D in enumerate(F)}
bigger = tuple(D | {min(set(V) - dom(D))} for D in F)
# Prefer the enlarged clauses as propagation reasons to exercise subsumption.
GAMMA = bigger + F
rep = tuple(range(len(F))) * 2
assignments = tuple(frozenset(x for x in a if x)
                    for a in product(*[(0, -v, v) for v in V]))


def up(G, a):
    """Return the propagation reasons ending in conflict, or None."""
    true = set(a)
    trail = []
    while True:
        for i, D in enumerate(G):
            if D & true:
                continue
            rest = [l for l in D if -l not in true]
            if not rest:
                return trail + [(i, 0)]
            if len(rest) == 1:
                true.add(rest[0])
                trail.append((i, rest[0]))
                break
        else:
            return None


def check_pr(alpha, tau):
    """Recheck directly on restricted databases, including enlarged inputs."""
    assert dom(alpha) <= dom(tau) and tau & neg(alpha)
    assert up(GAMMA, alpha) is None
    left = restrict(GAMMA, alpha)
    for E in restrict(GAMMA, tau):
        assert up(left, neg(E)) is not None
        stats["PR residuals checked"] += 1


def odd_row(L):
    return next((row for row, _ in ROWS if len(L.intersection(row)) % 2), None)


def detected(k):
    return all(odd_row(set(L)) for j in range(1, k + 1)
               for L in combinations(V, j))


class Resolution:
    def __init__(self, guard):
        self.inputs = F + tuple(frozenset({l}) for l in sorted(guard))
        self.lines = list(self.inputs)
        self.steps = []

    def resolve(self, i, j, pivot, kind):
        A, B = self.lines[i], self.lines[j]
        assert pivot in A and -pivot in B
        self.steps.append((i, j, pivot))
        self.lines.append((A - {pivot}) | (B - {-pivot}))
        stats[kind] += 1
        return len(self.lines) - 1

    def lift_up(self, E):
        """Derive a subclause of E by lifting propagated literals over E."""
        trail = up(GAMMA, neg(E))
        assert trail is not None
        lifted = {}
        for k, q in trail:
            i = rep[k]
            reason = self.lines[i]
            assert reason <= GAMMA[k]
            stats["strictly subsuming reasons"] += int(reason < GAMMA[k])
            for l in sorted(reason):
                if l != q and l not in E:
                    i = self.resolve(i, lifted[-l], l, "UP resolutions")
                    assert self.lines[i] <= reason | E
            if self.lines[i] <= E:
                return i
            assert q and self.lines[i] <= E | {q}
            lifted[q] = i
        raise AssertionError("A conflict must yield a subclause of the target")

    def verify(self, root, C):
        """Check each line anew from the two parent indices and signed pivot."""
        checked = list(self.inputs)
        for i, j, p in self.steps:
            assert 0 <= i < len(checked) and 0 <= j < len(checked)
            A, B = checked[i], checked[j]
            assert A & neg(B) == {p}
            D = self.lines[len(checked)]
            assert D == (A | B) - {p, -p}
            assert len(D) == len(dom(D))
            checked.append(D)
        assert len(checked) == len(self.lines) and 0 <= root < len(checked)
        assert checked[root] <= C
        stats["strict final subclauses"] += int(checked[root] < C)
        stats["verified resolution inferences"] += len(self.steps)
        stats["verified derivations"] += 1
        stats["maximum line width"] = max(stats["maximum line width"], *map(len, checked))


def simulate(alpha, tau, method, guard=EMPTY):
    # The original target is C. The current tree targets T.
    C = neg(alpha)
    alpha = alpha | guard
    T = neg(alpha)
    X, S = dom(alpha), dom(tau)
    proof = Resolution(guard)
    stats[method + " trees"] += 1
    leaves = 0

    def close(b, row=None):
        nonlocal leaves
        leaves += 1
        assert dom(b).isdisjoint(X)
        a = alpha | b
        b_out = frozenset(l for l in b if abs(l) not in S)
        w = tau | b_out
        assert len(dom(a)) == len(a) and len(dom(w)) == len(w)
        if row is None:
            # Querying every unset variable makes w total.
            assert dom(w) == set(V)
            D = next(D for D in F if D <= neg(w))
        else:
            # The two assignments differ in odd parity on the chosen row.
            A, B = (neg(l for l in assignment if abs(l) in row)
                    for assignment in (a, w))
            assert len(A) == len(B) == 3 and (A in index) != (B in index)
            D = A if A in index else B
        if D <= neg(a):
            stats["direct input leaves"] += 1
            i = index[D]
        else:
            assert D <= neg(w) and not D & tau and D in index
            stats["witness leaves"] += 1
            stats["witness leaves with no direct closure"] += int(
                not any(parent <= neg(a) for parent in F))
            residual = D - neg(tau)
            assert residual <= neg(b_out) and dom(residual).isdisjoint(X)
            i = proof.lift_up(T | residual)
        assert proof.lines[i] <= T | neg(b)
        return i

    def query(variables, b, finish):
        if not variables:
            return finish(b)
        y, *rest = variables
        assert y not in X and y not in dom(b)
        i = query(rest, b | {-y}, finish)
        j = query(rest, b | {y}, finish)
        if y not in proof.lines[i] or -y not in proof.lines[j]:
            stats["splits retaining a child"] += 1
            result = i if y not in proof.lines[i] else j
        else:
            result = proof.resolve(i, j, y, "split resolutions")
        assert proof.lines[result] <= T | neg(b)
        return result

    def difference_stage(b):
        L = dom((alpha | b) - tau)
        assert L & X and dom(alpha | b) == S
        row = odd_row(L)
        assert row is not None
        fresh = sorted(set(row) - S)
        assert len(fresh) <= 2
        return query(fresh, b, lambda answer: close(answer, row))

    if method == "difference":
        root = query(sorted(S - X), EMPTY, difference_stage)
        assert leaves <= 2 ** (len(S - X) + 2)
    else:
        root = query(sorted(set(V) - S), EMPTY, close)
        assert leaves == 2 ** (len(V) - len(S))

    assert proof.lines[root] <= T
    if guard:
        assert len(guard) == 1 and guard <= neg(tau) and C < T
        for l in sorted(proof.lines[root] - C):
            root = proof.resolve(root, len(F), l, "guard resolutions")
    proof.verify(root, C)


def main():
    assert len(index) == 32
    assert all(sum(x in r for r, _ in ROWS) == 4 for x in V)
    assert all(up(F, neg(D)) is not None for D in bigger)
    assert all(any(D <= neg(a) for D in F) for a in assignments if len(a) == len(V))
    assert all(F[rep[k]] <= D for k, D in enumerate(GAMMA))
    can_detect = [detected(k) for k in range(7)]
    conflict = {a: up(GAMMA, a) is not None for a in assignments}
    tests = {t: tuple(neg(D) for D in restrict(GAMMA, t)) for t in assignments}
    for alpha in assignments:
        if not alpha or conflict[alpha]:
            continue
        X, C = dom(alpha), neg(alpha)
        for tau in assignments:
            if not tau & C or not X <= dom(tau):
                continue
            # Residual domains miss X because tau is complete on X.
            if not all(conflict[alpha | r] for r in tests[tau]):
                continue
            check_pr(alpha, tau)
            stats["original non-RUP PR pairs"] += 1
            simulate(alpha, tau, "unset")
            if can_detect[len(tau)]:
                simulate(alpha, tau, "difference")
            for l in sorted(tau, key=abs):
                guard = frozenset({-l})
                if abs(l) in X or conflict[alpha | guard]:
                    continue
                check_pr(alpha | guard, tau)
                stats["guarded pairs with witness disagreement"] += 1
                simulate(alpha, tau, "guarded unset", guard)
                break
    s = stats
    leaves = s["direct input leaves"] + s["witness leaves"]
    assert leaves == s["split resolutions"] + s["splits retaining a child"] + s["verified derivations"]
    assert s["verified resolution inferences"] == sum(
        s[k] for k in ("UP resolutions", "split resolutions", "guard resolutions"))
    assert min(s[k] for k in (
        "witness leaves with no direct closure", "direct input leaves",
        "guard resolutions", "UP resolutions", "split resolutions",
        "strictly subsuming reasons", "strict final subclauses")) > 0
    print("PASS   Six-variable XOR proof translation")
    for key in sorted(stats):
        print(f"{stats[key]:8d}   {key}")


if __name__ == "__main__":
    main()
