"""Frontier pipeline: simplify, split, then try each tractable-family recognizer.

    from pipeline import solve
    result = solve(n, rows)        # status SAT, UNSAT or UNKNOWN

Every stage runs in polynomial time. UNKNOWN means no recognizer accepted
some component; nothing is claimed about that formula. SAT answers carry a
key checked against the original rows. UNSAT answers carry RUP lemmas, with
an optional XOR or bounded projection witness, or separate spectral evidence verified by check.py.

Stages, all satisfiability-preserving:
  1. Unit propagation.
  2. Failed-literal probing: if l propagates to a conflict, learn (-l).
  3. Common consequences: if l and -l both imply u, learn u.
  4. Propagation autarkies: if the closure of l satisfies every clause it
     touches, fix it (LockLab's "safe group"; pure literals are the size-one
     case). This is the model-repair step: any model of the rest extends.
  5. Split into variable-disjoint components, recognize each separately.
"""
from time import perf_counter

from cnf import Propagator, normalize, reduce, components, satisfies, variables
from recognizers import LEGACY_ORDER, NINE_ORDER, METHODS, SPECTRAL, MAJORITY, PARITY_ONE, PARITY_PLUS

_after_affine = NINE_ORDER.index("affine (XOR)") + 1
ONE_CLAUSE_ORDER = NINE_ORDER[:_after_affine] + (PARITY_ONE,) + NINE_ORDER[_after_affine:]
DEFAULT_ORDER = NINE_ORDER[:_after_affine] + (PARITY_PLUS,) + NINE_ORDER[_after_affine:]


def _simplify(n, formula, proof, fixed, stats, probing, autarky):
    """Return the residual formula, or None after appending () on a conflict."""
    P = Propagator(n, formula)
    if P.initial() is not None:
        proof.append(())
        return None
    stats["units"] += len(P.trail)

    changed = True
    sweeps = 0
    while changed and sweeps <= n:
        changed = False
        sweeps += 1
        for v in variables(formula):
            if P.val[v]:
                continue
            implied = {}
            failed = None
            for lit in (v, -v):
                mark = len(P.trail)
                conflict = P.assume([lit])
                if conflict is not None:
                    P.undo(mark)
                    if probing:
                        failed = lit
                        break
                    continue
                if autarky and not P.touched_unsatisfied(mark):
                    # Autarky: keep the assignment, the clauses it touches are done.
                    stats["autarky_literals"] += len(P.trail) - mark
                    stats["autarkies"] += 1
                    changed = True
                    failed = 0
                    break
                implied[lit] = set(P.trail[mark + 1:])
                P.undo(mark)
            if failed == 0:
                continue
            if failed is not None:
                proof.append((-failed,))
                stats["failed_literals"] += 1
                if P.assume([-failed]) is not None:
                    proof.append(())
                    return None
                changed = True
                continue
            if probing and len(implied) == 2:
                for u in sorted(implied[v] & implied[-v], key=abs):
                    if P.value(u):
                        continue
                    proof += [(-v, u), (v, u), (u,)]
                    stats["common_units"] += 1
                    if P.assume([u]) is not None:
                        proof.append(())
                        return None
                    changed = True
    for x in P.trail:
        fixed[abs(x)] = x > 0
    return reduce(formula, P.value)


def solve(n, rows, *, probing=True, autarky=True, decompose=True, order=DEFAULT_ORDER):
    start = perf_counter()
    original = normalize(n, rows)
    order = tuple(order)
    proof, fixed = [], {}
    stats = dict(units=0, failed_literals=0, common_units=0, autarkies=0,
                 autarky_literals=0)

    def finish(status, **extra):
        out = dict(status=status, stats=stats, seconds=perf_counter() - start, **extra)
        if status == "UNSAT":
            out["proof"] = [list(c) for c in proof]
        return out

    if any(not c for c in original):
        proof.append(())
        return finish("UNSAT", method="empty clause")

    if probing or autarky:
        residual = _simplify(n, original, proof, fixed, stats, probing, autarky)
    else:
        P = Propagator(n, original)
        if P.initial() is not None:
            proof.append(())
            residual = None
        else:
            fixed.update({abs(x): x > 0 for x in P.trail})
            residual = reduce(original, P.value)
    if residual is None:
        return finish("UNSAT", method="simplification")

    parts = components(residual) if decompose else ([residual] if residual else [])
    key = dict(fixed)
    used, declined = [], []
    spectral_tried = False
    for part in parts:
        for name in order:
            if name == SPECTRAL:
                # This certificate proves a subformula of the original input.
                # Never claim that a simplified component is an original clause.
                if spectral_tried:
                    continue
                spectral_tried = True
                answer = METHODS[name](n, rows)
            else:
                answer = METHODS[name](n, part)
            if answer is None:
                continue
            if answer[0] == "UNSAT":
                if name == SPECTRAL:
                    proof.clear()  # no RUP dependency, including any simplification prefix
                proof.extend(answer[1])
                extra = answer[2] or {}
                return finish("UNSAT", method=name, **extra)
            key.update(answer[1])
            used.append(name)
            break
        else:
            declined.append(dict(variables=len(variables(part)), clauses=len(part)))
    if declined:
        # A fixed assignment made by preprocessing may differ from a successful
        # vote on the full input. Retain that independent opportunity as well.
        if MAJORITY in order and (fixed or len(parts) > 1 or original != residual):
            vote = METHODS[MAJORITY](n, original)
            if vote is not None:
                bits = "".join("1" if vote[1].get(v, False) else "0" for v in range(1, n + 1))
                return finish("SAT", key=bits, methods=[MAJORITY], method=MAJORITY)
        return finish("UNKNOWN", methods=used, declined=declined,
                      residual_variables=len(variables(residual)))
    if not satisfies(key, original):
        raise RuntimeError("Frontier assignment failed the original formula")
    bits = "".join("1" if key.get(v, False) else "0" for v in range(1, n + 1))
    return finish("SAT", key=bits, methods=used,
                  method="simplification" if not parts else None)
