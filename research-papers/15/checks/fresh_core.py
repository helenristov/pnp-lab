"""Exhaustive finite check of PR weakening on three variables.

Run with Python 3.10 or later. All counts are cumulative, up to k clauses.
Each database is a set of nonempty, non-tautological clauses. We test all
non-RUP targets C and all valid witnesses tau for each database, including
witnesses omitting some variables of C. Each test uses one partial assignment
sigma that has no true literal in C. The check recomputes the residual
database and runs unit propagation for the weakened target and new witness.

PRtuples counts triples (database, C, tau) before iterating sigma.
strict counts tests in which weakening adds at least one literal.
disagree counts any tests with a disagreement between tau and sigma.
completion_required counts tests where tau omits a variable of C.
right_nonempty counts strict tests with a nonempty witness residual database.
nonvacuous counts such tests where the weakened target also fails RUP.

This tests one finite instance of the weakening lemma. It does not check the
asymptotic lower bound, the random graph estimates, or the width argument.
"""

import itertools

n = 3
# Two bits per variable. The two nonzero choices are opposite literals.
# A mask can encode a clause or the true literals of a partial assignment.
assignments = [
    sum(v << (2 * i) for i, v in enumerate(bits))
    for bits in itertools.product(range(3), repeat=n)
]


def flip(C):
    return ((C & 0b010101) << 1) | ((C & 0b101010) >> 1)


opposites = {a: flip(a) for a in assignments}


def restrict(G, a):
    return tuple(C & ~opposites[a] for C in G if not C & a)


def up(G, a):
    """Does unit propagation conflict in G starting from a?"""
    while True:
        for C in G:
            if C & a:
                continue
            residue = C & ~opposites[a]
            if not residue:
                return True
            if residue.bit_count() == 1:
                a |= residue
                break
        else:
            return False


def completion(t, a):
    """Fill only variables missing from t, preserving all its old values."""
    return t | (a & ~(t | opposites[t]))


ss = {C: [s for s in assignments if not s & C] for C in assignments}
ts = {C: [t for t in assignments if t & C] for C in assignments}
total = alltests = strict = disagree = completion_required = 0
prcount = right_nonempty = nonvacuous = 0

for k in range(5):
    for G in itertools.combinations(assignments[1:], k):
        total += 1
        by_a = {a: restrict(G, a) for a in assignments}
        for C in assignments[1:]:
            A = opposites[C]
            if up(G, A):
                continue
            for t in ts[C]:
                if not all(up(by_a[A], opposites[E]) for E in by_a[t]):
                    continue
                prcount += 1
                extended = completion(t, A)
                for s in ss[C]:
                    Aplus = A | s
                    Tplus = completion(extended, s)
                    if not Tplus & opposites[Aplus]:
                        raise AssertionError(("witness fails target", G, C, t, s, Tplus))
                    if not all(up(by_a[Aplus], opposites[E]) for E in by_a[Tplus]):
                        raise AssertionError(("PR failure", G, C, t, s, Tplus))
                    alltests += 1
                    if s & opposites[t]:
                        disagree += 1
                    if t != extended:
                        completion_required += 1
                    if Aplus != A:
                        strict += 1
                        if by_a[Tplus]:
                            right_nonempty += 1
                        if by_a[Tplus] and not up(G, Aplus):
                            nonvacuous += 1
    print(k, dict(databases=total, PRtuples=prcount, tests=alltests,
                  strict=strict, disagree=disagree,
                  completion_required=completion_required,
                  right_nonempty=right_nonempty, nonvacuous=nonvacuous))
