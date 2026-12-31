"""Independent checker for frontier answers. Imports nothing from the pipeline.

    check(n, rows, answer) -> None, or raises AssertionError

SAT: the key satisfies every original row.
UNSAT: standalone spectral evidence is rebuilt from the input triples.
Otherwise each lemma is RUP (unit propagation on the original rows plus earlier
lemmas, with the lemma's literals set false, reaches a conflict). The proof
ends either in the empty clause, or in an XOR certificate whose equations are
each implied by clauses already in the database and sum to 0 = 1.
A projection certificate instead exhausts the bounded affine patterns.
"""
from itertools import product

if __package__:
    from .projection_check import check_projection
    from .spectral_check import check_spectral
else:
    from projection_check import check_projection
    from spectral_check import check_spectral


def _clean(row):
    lits = set(row)
    if any(-x in lits for x in lits):
        return None
    return frozenset(lits)


class _DB:
    def __init__(self, rows):
        self.clauses, self.occ, self.members = [], {}, set()
        for r in rows:
            self.add(r)

    def add(self, row):
        c = _clean(row)
        if c is None or c in self.members:
            return
        self.members.add(c)
        i = len(self.clauses)
        self.clauses.append(tuple(c))
        for x in c:
            self.occ.setdefault(x, []).append(i)

    def conflicts(self, assumptions):
        """Unit propagation from the assumptions over every clause."""
        val = {}
        queue = []
        for x in assumptions:
            if val.get(abs(x)) == (x < 0):
                return True
            val[abs(x)] = x > 0
            queue.append(x)
        for c in self.clauses:            # units and empty clauses of the database
            if not c:
                return True
            if len(c) == 1:
                x = c[0]
                if abs(x) in val:
                    if val[abs(x)] != (x > 0):
                        return True
                else:
                    val[abs(x)] = x > 0
                    queue.append(x)
        i = 0
        while i < len(queue):
            x = queue[i]
            i += 1
            for j in self.occ.get(-x, ()):
                free = None
                count = 0
                sat = False
                for y in self.clauses[j]:
                    v = val.get(abs(y))
                    if v is None:
                        free, count = y, count + 1
                    elif v == (y > 0):
                        sat = True
                        break
                if sat:
                    continue
                if count == 0:
                    return True
                if count == 1:
                    val[abs(free)] = free > 0
                    queue.append(free)
        return False


def check(n, rows, answer):
    if not __debug__:
        raise RuntimeError("certificate checking requires assertions (remove -O/-OO)")
    assert type(n) is int and n >= 0, "bad variable count"
    rows = [tuple(row) for row in rows]
    for row in rows:
        assert all(type(x) is int and 1 <= abs(x) <= n for x in row), "bad literal"
    status = answer["status"]
    if "projection" in answer:
        assert status == "UNSAT" and not ({"key", "xor", "spectral"} & answer.keys()), \
            "mixed projection certificate"
    if "spectral" in answer:
        assert status == "UNSAT" and answer.get("proof") == [], "spectral proofs stand alone"
        assert "xor" not in answer and "key" not in answer, "mixed certificates"
        check_spectral(rows, answer["spectral"])
        return
    if status == "SAT":
        key = answer["key"]
        assert type(key) is str and len(key) == n and set(key) <= {"0", "1"}, "bad SAT key"
        for row in rows:
            assert any((key[abs(x) - 1] == "1") == (x > 0) for x in row), f"unsatisfied {row}"
        return
    assert status == "UNSAT", "only SAT and UNSAT answers can be checked"
    db = _DB(rows)
    proof = answer["proof"]
    assert isinstance(proof, (tuple, list))
    for lemma in proof:
        assert isinstance(lemma, (tuple, list))
        assert all(type(x) is int and 1 <= abs(x) <= n for x in lemma)
        assert db.conflicts([-x for x in lemma]), f"lemma {lemma} is not RUP"
        db.add(lemma)
    if "projection" in answer:
        assert not any(not row for row in proof), "unexpected terminal RUP clause"
        check_projection(n, rows, db.members, answer["projection"])
        return
    if proof and not proof[-1]:
        return
    xor = answer.get("xor")
    assert xor, "proof does not end in the empty clause and has no XOR certificate"
    total_vars, total_rhs = set(), 0
    for eq in xor["equations"]:
        vs, rhs = eq["vars"], eq["rhs"]
        assert isinstance(vs, (list, tuple)), "bad XOR variable list"
        assert all(type(v) is int and 1 <= v <= n for v in vs), "bad XOR variable"
        assert len(set(vs)) == len(vs), "repeated XOR variable"
        assert type(rhs) is int and rhs in (0, 1), "bad XOR right-hand side"
        raw = [tuple(c) for c in eq["clauses"]]
        assert all(type(v) is int and 1 <= abs(v) <= n for c in raw for v in c)
        sources = [frozenset(c) for c in raw]
        assert all(c in db.members for c in sources), "XOR source clause not derived"
        scope = sorted(set(vs) | {abs(x) for c in sources for x in c})
        assert len(scope) <= 8, "equation scope too wide to check exhaustively"
        idx = {v: i for i, v in enumerate(scope)}
        for bits in product((0, 1), repeat=len(scope)):
            if all(any(bits[idx[abs(x)]] == (x > 0) for x in c) for c in sources):
                assert sum(bits[idx[v]] for v in vs) % 2 == rhs, \
                    "equation not implied by its clauses"
        total_vars ^= set(vs)
        total_rhs ^= rhs
    assert not total_vars and total_rhs == 1, "equations do not sum to 0 = 1"
