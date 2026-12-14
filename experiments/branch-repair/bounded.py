"""Small one-sided SAT repairs. This module does not need the earlier solver or any answers.

A literal i > 0 asks for dial i on. -i asks for it off. Each clause is a tuple of
distinct signed variables. Inputs have clauses of length at most three.
"""
from collections import defaultdict
from functools import lru_cache


def restrict(rows, lit):
    return [tuple(x for x in c if x != -lit) for c in rows if lit not in c]


def active(rows):
    return sorted({abs(x) for c in rows for x in c})


def first_move(rows, cap):
    """Find a goal literal and at most cap replacement settings, including the goal.

    Only use the overwrite when the starting solution falsifies the goal.
    Branch on an unproved affected clause. At most two literals remain.
    """
    if cap < 1:
        raise ValueError("The repair must include at least the goal.")
    if not rows or () in rows:
        return None
    watch = defaultdict(list)
    units = []
    for clause in rows:
        if len(clause) == 1:
            units.append(clause[0])
        for lit in clause:
            watch[-lit].append(tuple(x for x in clause if x != lit))

    @lru_cache(maxsize=None)
    def conflict(assumptions):
        """A proof by unit propagation. False means that the test was inconclusive."""
        assigned = set()
        stack = list(assumptions) + units
        while stack:
            x = stack.pop()
            if x in assigned:
                continue
            if -x in assigned:
                return True
            assigned.add(x)
            for tail in watch[x]:
                if not tail:
                    return True
                if len(tail) == 1:
                    stack.append(tail[0])
                else:
                    a, b = tail
                    if -a in assigned:
                        stack.append(b)
                    if -b in assigned:
                        stack.append(a)
        return False

    def visit(goal, overwrite, pending):
        for tail in pending:
            if not overwrite.isdisjoint(tail):
                continue
            residual = [x for x in tail if -x not in overwrite]
            assumptions = tuple(sorted([-goal] + [-x for x in residual]))
            if conflict(assumptions):
                continue
            if len(overwrite) == cap:
                return None
            for lit in residual:
                proposal = visit(goal, overwrite | {lit}, pending + watch[lit])
                if proposal:
                    return proposal
            return None
        return tuple(sorted(overwrite, key=abs))

    for i in active(rows):
        for goal in (i, -i):
            proof = visit(goal, {goal}, watch[goal])
            if proof:
                return goal, proof
    return None


def reduce_by_repairs(rows, cap):
    """Commit just the goal in each step. The other settings are proof witnesses."""
    steps = []
    while rows and () not in rows:
        move = first_move(rows, cap)
        if not move:
            break
        steps.append(move)
        rows = restrict(rows, move[0])
    return steps, rows


# Independent replay uses whole clauses and repeated scans, without the search index.
def refuted(rows, assumptions):
    fixed = set(assumptions)
    while True:
        if any(-x in fixed for x in fixed):
            return True
        more = set()
        for c in rows:
            if not fixed.isdisjoint(c):
                continue
            remaining = [x for x in c if -x not in fixed]
            if len(remaining) == 0:
                return True
            if len(remaining) == 1:
                more.add(remaining[0])
        if not more:
            return False
        fixed.update(more)


def replay(rows, steps, cap):
    """Check every affected clause in every recorded move from scratch."""
    for goal, proposal in steps:
        change = set(proposal)
        assert len(change) == len({abs(x) for x in change}) == len(proposal) <= cap
        assert goal in change and {abs(x) for x in change} <= set(active(rows))
        for clause in rows:
            if not change.isdisjoint(clause):
                continue
            residual = [x for x in clause if -x not in change]
            if len(residual) == len(clause):
                continue
            assert refuted(rows, [-goal] + [-x for x in residual]), (goal, proposal, clause)
        rows = [tuple(x for x in c if x != -goal) for c in rows if goal not in c]
    return rows


def passes(bits, rows):
    return all(any((bits[abs(l)-1] == '1') == (l > 0) for l in c) for c in rows)


def overwrite_bits(bits, proposal):
    after = list(bits)
    for lit in proposal:
        after[abs(lit)-1] = '1' if lit > 0 else '0'
    return ''.join(after)
