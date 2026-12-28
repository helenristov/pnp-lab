"""Clause normalization and unit propagation shared by the frontier pipeline.

Literals are nonzero integers in DIMACS style. A clause is a tuple of distinct
literals. The independent checker in check.py deliberately does not import
this module.
"""


def normalize(n, rows):
    """Validate rows, merge repeated literals and drop tautologies."""
    if type(n) is not int or n < 0:
        raise ValueError("Variable count must be a nonnegative integer")
    if not isinstance(rows, (list, tuple)):
        raise ValueError("Expected a list or tuple of clauses")
    out = []
    for row in rows:
        if not isinstance(row, (list, tuple)):
            raise ValueError("Expected a list or tuple for each clause")
        lits = set()
        for x in row:
            if type(x) is not int or not 1 <= abs(x) <= n:
                raise ValueError("Invalid literal")
            lits.add(x)
        if any(-x in lits for x in lits):
            continue
        out.append(tuple(sorted(lits, key=lambda x: (abs(x), x))))
    return out


def variables(clauses):
    return sorted({abs(x) for c in clauses for x in c})


def satisfies(key, clauses):
    """key maps variable -> bool."""
    return all(any(key.get(abs(x), False) == (x > 0) for x in c) for c in clauses)


class Propagator:
    """Counter-based unit propagation with an undo trail."""

    def __init__(self, n, clauses):
        self.n = n
        self.clauses = clauses
        occ = [[] for _ in range(2 * n + 1)]
        for i, c in enumerate(clauses):
            for x in c:
                occ[x + n].append(i)
        self.occ = occ
        self.val = [0] * (n + 1)
        self.nfalse = [0] * len(clauses)
        self.nsat = [0] * len(clauses)
        self.trail = []

    def value(self, x):
        v = self.val[abs(x)]
        return v if x > 0 else -v

    def _set(self, x):
        self.val[abs(x)] = 1 if x > 0 else -1
        self.trail.append(x)
        n = self.n
        for c in self.occ[x + n]:
            self.nsat[c] += 1
        for c in self.occ[n - x]:
            self.nfalse[c] += 1

    def undo(self, mark):
        n = self.n
        while len(self.trail) > mark:
            x = self.trail.pop()
            self.val[abs(x)] = 0
            for c in self.occ[x + n]:
                self.nsat[c] -= 1
            for c in self.occ[n - x]:
                self.nfalse[c] -= 1

    def _run(self, queue):
        """Propagate queued literals. Return a conflicting clause index or None."""
        n, clauses = self.n, self.clauses
        i = 0
        while i < len(queue):
            x = queue[i]
            i += 1
            for c in self.occ[n - x]:
                if self.nsat[c]:
                    continue
                size, f = len(clauses[c]), self.nfalse[c]
                if f == size:
                    return c
                if f == size - 1:
                    for y in clauses[c]:
                        if self.val[abs(y)] == 0:
                            break
                    self._set(y)
                    queue.append(y)
        return None

    def initial(self):
        """Propagate the formula's own empty and unit clauses."""
        queue = []
        for i, c in enumerate(self.clauses):
            if not c:
                return i
            if len(c) == 1 and not self.nsat[i]:
                v = self.value(c[0])
                if v == -1:
                    return i
                if v == 0:
                    self._set(c[0])
                    queue.append(c[0])
        return self._run(queue)

    def assume(self, lits):
        """Assign lits and propagate. The caller undoes to its own mark."""
        queue = []
        for x in lits:
            v = self.value(x)
            if v == -1:
                return -1
            if v == 0:
                self._set(x)
                queue.append(x)
        return self._run(queue)

    def touched_unsatisfied(self, mark):
        """True if a literal assigned after mark falsifies an unsatisfied clause."""
        n = self.n
        for x in self.trail[mark:]:
            for c in self.occ[n - x]:
                if not self.nsat[c]:
                    return True
        return False


def reduce(clauses, value):
    """Drop satisfied clauses and false literals under value(lit) in {1,-1,0}."""
    out = []
    for c in clauses:
        rest = []
        for x in c:
            v = value(x)
            if v == 1:
                break
            if v == 0:
                rest.append(x)
        else:
            out.append(tuple(rest))
    return out


def components(clauses):
    """Split clauses into variable-disjoint groups, in first-appearance order."""
    parent = {}

    def find(v):
        while parent[v] != v:
            parent[v] = parent[parent[v]]
            v = parent[v]
        return v

    for c in clauses:
        for x in c:
            parent.setdefault(abs(x), abs(x))
        for x in c[1:]:
            a, b = find(abs(c[0])), find(abs(x))
            if a != b:
                parent[a] = b
    groups, order = {}, []
    for c in clauses:
        root = find(abs(c[0]))
        if root not in groups:
            groups[root] = []
            order.append(root)
        groups[root].append(c)
    return [groups[r] for r in order]
