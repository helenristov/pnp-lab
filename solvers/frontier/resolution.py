"""Explicit resolution refutations from Frontier's RUP certificates. See BACKDOORS.md.

    from resolution import to_resolution, check_resolution
    lines, stats = to_resolution(n, rows, answer["proof"])
    derived = check_resolution(n, rows, lines)

A line is (clause, None, None) for an input clause, or (clause, i, j) for the
resolvent of lines i and j. The last line is the empty clause.

Each RUP lemma C is replaced by a clause C' contained in C. Unit propagation
from the negation of C reaches a falsified clause. Resolving that clause with
the reason of each propagated literal, latest first, removes every propagated
variable. What remains are literals of C. Each lemma therefore costs at most
one resolution step per propagated variable, so at most n steps, and a
certificate with L lemmas becomes a resolution refutation with at most n * L
derived clauses. A stronger clause in the database only strengthens unit
propagation, so every later lemma is still RUP after the replacement.

An XOR certificate is not resolution, so to_resolution rejects proofs that do
not end in the empty clause. check_resolution imports nothing from Frontier.
"""


def _clean(row):
    lits = frozenset(row)
    if any(-x in lits for x in lits):
        return None
    return lits


def to_resolution(n, rows, proof):
    lines, index = [], {}
    occ, units, members = {}, [], set()      # the database: inputs and replaced lemmas

    def add(clause, i=None, j=None):
        if clause not in index:
            index[clause] = len(lines)
            lines.append((clause, i, j))
        return index[clause]

    def store(k):
        if k in members:
            return
        members.add(k)
        clause = lines[k][0]
        if len(clause) == 1:
            units.append(k)
        for x in clause:
            occ.setdefault(x, []).append(k)

    for row in rows:
        c = _clean(row)
        if c is not None:
            store(add(c))
    stats = dict(lemmas=0, skipped=0, steps=0, max_steps=0)
    if frozenset() in index:
        return lines[:index[frozenset()] + 1], stats

    for lemma in proof:
        stats["lemmas"] += 1
        target = _clean(lemma)
        if target is None:
            stats["skipped"] += 1        # a tautology; check.py does not add it
            continue
        val, reason, trail = {}, {}, []
        conflict = None

        def assign(x, why):
            val[abs(x)] = x > 0
            reason[abs(x)] = why
            trail.append(abs(x))

        def false(x):
            return val.get(abs(x)) == (x < 0)

        for x in target:
            assign(-x, None)
        for k in units:                          # unit clauses of the database
            (x,) = lines[k][0]
            if false(x):
                conflict = k
                break
            if abs(x) not in val:
                assign(x, k)
        head = 0
        while conflict is None and head < len(trail):
            v = trail[head]
            head += 1
            falsified = -v if val[v] else v
            for k in occ.get(falsified, ()):
                c = lines[k][0]
                if any(val.get(abs(y)) == (y > 0) for y in c):
                    continue
                free = [y for y in c if abs(y) not in val]
                if not free:
                    conflict = k
                    break
                if len(free) == 1:
                    assign(free[0], k)
        if conflict is None:
            raise ValueError(f"lemma {sorted(lemma)} is not RUP against the resolution database")

        # Trivial resolution: remove propagated literals, latest first.
        current, k, steps = lines[conflict][0], conflict, 0
        for v in reversed(trail):
            why = reason[v]
            if why is None:
                continue
            lit = v if val[v] else -v           # true literal, its negation is in current
            if -lit not in current:
                continue
            current = (current - {-lit}) | (lines[why][0] - {lit})
            k = add(current, k, why)
            steps += 1
        if not current <= target:
            raise AssertionError("trivial resolution left a literal outside the lemma")
        stats["steps"] += steps
        stats["max_steps"] = max(stats["max_steps"], steps)
        if not current:
            return lines[:k + 1], stats
        store(k)
    raise ValueError("the proof does not end in the empty clause (XOR certificates are not resolution)")


def check_resolution(n, rows, lines):
    """Check each line, and return the number of derived (non-input) clauses."""
    inputs = {c for c in (_clean(r) for r in rows) if c is not None}
    derived = 0
    for k, (c, i, j) in enumerate(lines):
        c = frozenset(c)
        assert all(type(x) is int and 1 <= abs(x) <= n for x in c), "bad literal"
        if i is None:
            assert j is None and c in inputs, f"line {k} is not an input clause"
            continue
        assert 0 <= i < k and 0 <= j < k, f"line {k} cites a later line"
        a, b = frozenset(lines[i][0]), frozenset(lines[j][0])
        clash = [x for x in a if -x in b]
        assert len(clash) == 1, f"line {k}: parents clash on {len(clash)} variables"
        x = clash[0]
        assert c == (a - {x}) | (b - {-x}), f"line {k} is not the resolvent of its parents"
        derived += 1
    assert lines and not lines[-1][0], "the last line is not the empty clause"
    return derived
