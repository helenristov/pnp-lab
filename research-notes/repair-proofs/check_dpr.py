"""Independent checker for DPR proofs (RUP, RAT and PR steps, with deletion).

    python3 check_dpr.py formula.cnf proof.dpr

Imports nothing from the solvers. A proof is a sequence of lines:

    l1 l2 ... lk 0                 add a clause (accepted if RUP, else RAT on l1)
    l1 l2 ... lk l1 w2 ... wj 0    add a clause with PR witness {l1, w2, ..., wj}
    d l1 ... lk 0                  delete a clause

The witness starts at the second occurrence of the clause's first literal,
as in the DPR format of dpr-trim. A refutation must add the empty clause.

PR condition checked for a clause C with witness w (alpha = not C):
every clause D of the current formula that w touches but does not satisfy
must satisfy: unit propagation on formula + alpha + not(D restricted by w)
reaches a conflict. Clauses w does not touch need no check (each is in the
formula, so the condition holds trivially).
"""
import sys


class Formula:
    def __init__(self):
        self.clauses = []            # list of tuples, None when deleted
        self.occ = {}                # literal -> set of clause ids
        self.index = {}              # sorted clause -> list of live ids
        self.units = set()           # ids of unit clauses, for propagation

    def add(self, clause):
        cid = len(self.clauses)
        self.clauses.append(clause)
        for x in clause:
            self.occ.setdefault(x, set()).add(cid)
        self.index.setdefault(tuple(sorted(clause)), []).append(cid)
        if len(clause) == 1:
            self.units.add(cid)
        return cid

    def delete(self, clause):
        ids = self.index.get(tuple(sorted(clause)))
        if not ids:
            return False             # deleting a missing clause is ignored, as in drat-trim
        cid = ids.pop()
        for x in self.clauses[cid]:
            self.occ[x].discard(cid)
        self.units.discard(cid)
        self.clauses[cid] = None
        return True

    def propagate(self, assumptions, value=None):
        """Unit propagation from the assumptions. True if it reaches a conflict.

        If a dict is passed as value, it is filled with the assignment reached."""
        value = {} if value is None else value
        queue = []

        def assign(x):
            v = value.get(abs(x))
            if v is None:
                value[abs(x)] = x > 0
                queue.append(x)
                return True
            return v == (x > 0)

        for x in assumptions:
            if not assign(x):
                return True
        for cid in self.units:
            c = self.clauses[cid]
            if c is not None and not assign(c[0]):
                return True
        if any(c is not None and len(c) == 0 for c in self.clauses):
            return True
        head = 0
        while head < len(queue):
            x = queue[head]
            head += 1
            for cid in list(self.occ.get(-x, ())):
                c = self.clauses[cid]
                free = None
                satisfied = False
                count = 0
                for y in c:
                    v = value.get(abs(y))
                    if v is None:
                        free = y
                        count += 1
                        if count > 1:
                            break
                    elif v == (y > 0):
                        satisfied = True
                        break
                if satisfied or count > 1:
                    continue
                if count == 0:
                    return True
                if not assign(free):
                    return True
        return False

    def rup(self, clause):
        return self.propagate([-x for x in clause])

    def pr(self, clause, witness):
        w = {abs(x): x > 0 for x in witness}
        if len(w) != len(witness) or not any(w.get(abs(x)) == (x > 0) for x in clause):
            return False             # witness inconsistent or does not satisfy the clause
        alpha = [-x for x in clause]
        touched = set()
        for x in witness:
            touched |= self.occ.get(-x, set())
        for cid in touched:
            d = self.clauses[cid]
            if d is None or any(w.get(abs(y)) == (y > 0) for y in d):
                continue
            rest = [y for y in d if abs(y) not in w]
            if not self.propagate(alpha + [-y for y in rest]):
                return False
        return True


def read_dimacs(text):
    n, rows, row = 0, [], []
    for line in text.splitlines():
        f = line.split()
        if not f or f[0] in ("c", "%"):
            continue
        if f[0] == "p":
            n = int(f[2])
            continue
        for t in f:
            x = int(t)
            if x:
                row.append(x)
            else:
                rows.append(tuple(row))
                row = []
    return n, rows


def is_reason(F, clause):
    """True if, under top-level propagation, the clause has one true literal and the rest false."""
    value = {}
    if F.propagate([], value):
        return False
    vals = [value.get(abs(x)) for x in clause]
    if any(v is None for v in vals):
        return False
    return sum(v == (x > 0) for v, x in zip(vals, clause)) == 1


def check(rows, proof_text, refutation=True, drat_trim=False):
    """Return (ok, message, counts). With refutation=False, only check that every line is valid.

    drat_trim=True follows the conventions of dpr-trim's refutation modes
    (dpr-trim.c, lines 924-979 of commit 2dff405), for comparison only:
    deletions of one-literal clauses and of clauses that are the reason for
    a top-level assignment are ignored, and the proof is accepted as soon
    as top-level propagation reaches a conflict after an added line (dpr-trim
    propagates after any lemma that is unit under the current assignment),
    with or without an explicit empty clause. A clause without a witness
    that fails RAT on its first literal is also tried as RAT on each other
    literal (dpr-trim warns "RAT check on proof pivot failed" and goes on).
    The strict default treats every deletion as given, uses only the first
    literal as RAT pivot, and requires the empty clause."""
    F = Formula()
    for r in rows:
        F.add(tuple(r))
    counts = dict(rup=0, rat=0, pr=0, deleted=0)
    for number, line in enumerate(proof_text.splitlines(), 1):
        f = line.split()
        if not f:
            continue
        deleting = f[0] == "d"
        lits = [int(t) for t in (f[1:] if deleting else f)]
        if not lits or lits[-1] != 0:
            return False, f"line {number}: missing 0 terminator", counts
        lits = lits[:-1]
        if deleting:
            if drat_trim and (len(lits) == 1 or is_reason(F, lits)):
                counts["ignored_deletions"] = counts.get("ignored_deletions", 0) + 1
                continue
            counts["deleted"] += F.delete(tuple(lits))
            continue
        clause, witness = lits, None
        if lits and lits[0] in lits[1:]:
            k = lits.index(lits[0], 1)
            clause, witness = lits[:k], lits[k:]
        if len(set(clause)) != len(clause):
            return False, f"line {number}: repeated literal", counts
        if F.rup(clause):
            counts["rup"] += 1
        elif witness is not None and F.pr(clause, witness):
            counts["pr"] += 1
        elif witness is None and clause and F.pr(clause, [clause[0]]):
            counts["rat"] += 1
        elif drat_trim and witness is None and any(F.pr(clause, [x]) for x in clause[1:]):
            counts["rat_other_pivot"] = counts.get("rat_other_pivot", 0) + 1
        else:
            return False, f"line {number}: clause {clause} is not RUP, RAT or PR", counts
        F.add(tuple(clause))
        if not clause:
            return True, "refutation verified", counts
        if drat_trim and F.rup([]):
            return True, "refutation verified (top-level conflict)", counts
    if not refutation:
        return True, "every line verified", counts
    if drat_trim and F.rup([]):
        return True, "refutation verified (implicit empty clause)", counts
    return False, "proof ends without the empty clause", counts


if __name__ == "__main__":
    n, rows = read_dimacs(open(sys.argv[1]).read())
    ok, msg, counts = check(rows, open(sys.argv[2]).read())
    print(msg, counts)
    sys.exit(0 if ok else 1)
