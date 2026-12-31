"""Method 10. Keep the single-clause rule, then check a bounded affine projection.

The second path accepts only complete signed ternary parity blocks covering
each variable at least twice, with extra proper triples on those variables.
Never examine even one assignment pattern above the fixed dimension cap.
"""
from collections import Counter, defaultdict
from functools import lru_cache
from parity_one import parity_one

PARITY_PLUS = "parity plus clauses"


def _split(n, clauses):
    """Consume one copy of each row of each complete parity block.

    A full extra block supplies a genuine additional equation. If both
    parities occur on one support, elimination will witness 0 = 1.
    """
    if len(clauses) < 18:
        return None
    groups = defaultdict(Counter)
    for row in clauses:
        if len(row) != 3 or any(type(x) is not int or not 1 <= abs(x) <= n for x in row):
            return None
        row = tuple(sorted(row, key=abs))
        triple = tuple(map(abs, row))
        if len(set(triple)) != 3:
            return None
        groups[triple][row] += 1
    blocks, extras, degree = [], [], Counter()
    for triple, copies in groups.items():
        for rhs in (0, 1):
            sources = tuple(c for c in copies if sum(x < 0 for x in c) % 2 != rhs)
            if len(sources) == 4:
                blocks.append((triple, rhs, sources))
                degree.update(triple)
                copies.subtract(sources)
        extras.extend(copies.elements())
    if len(blocks) < 4 or min(degree.values()) < 2:
        return None
    if any(abs(x) not in degree for c in extras for x in c):
        return None
    if not extras and len(blocks) == len(groups) and all(d == 2 for d in degree.values()):
        # Leave unaugmented graph parity to ordinary affine recognition.
        return None
    return blocks, extras, sorted(degree)


def _affine(blocks, names):
    """Return a base point and full nullspace directions or an XOR conflict."""
    columns = {x: 1 << j for j, x in enumerate(names)}
    pivots = {}
    for j, (triple, rhs, _) in enumerate(blocks):
        row = sum(columns[x] for x in triple)
        provenance = 1 << j
        while row:
            p = row.bit_length() - 1
            if p not in pivots:
                pivots[p] = row, rhs, provenance
                break
            mask, bit, used = pivots[p]
            row ^= mask
            rhs ^= bit
            provenance ^= used
        else:
            if rhs:
                used = [b for i, b in enumerate(blocks) if provenance >> i & 1]
                eqs = [dict(vars=list(t), rhs=r, clauses=list(map(list, src)))
                       for t, r, src in used]
                lemmas = [c for _, _, src in used for c in src]
                return None, ("UNSAT", lemmas, dict(xor=dict(equations=eqs)))

    # Each basis direction is a full, liftable difference of core models.
    order = sorted(pivots)
    def extend(point, homogeneous):
        for p in order:
            mask, rhs, _ = pivots[p]
            bit = ((mask & point).bit_count() & 1) ^ (0 if homogeneous else rhs)
            point |= bit << p
        return point

    base = extend(0, False)
    basis = [extend(1 << i, True) for i in range(len(names)) if i not in pivots]
    return (columns, base, basis), None


def _project(basis, visible):
    """Pick full directions whose restrictions form a basis on visible bits."""
    pivots = {}
    selected = []
    for vector in basis:
        row = vector & visible
        while row:
            p = row.bit_length() - 1
            if p not in pivots:
                pivots[p] = row
                selected.append(vector)
                break
            row ^= pivots[p]
    return selected


@lru_cache(maxsize=18)
def _runs(low):
    # Alternating runs of zeros and ones for the packed low coordinates.
    full = (1 << (1 << low)) - 1
    return full, tuple((full // ((1 << (1 << j)) + 1)) << (1 << j) for j in range(low))


def _first_model(columns, base, directions, extras):
    """Enumerate exactly the bounded projection in packed batches.

    A bit position in a word represents one combination of low directions.
    Gray-code order among batches changes one full lift at each step.
    """
    low = min(17, len(directions))
    full, runs = _runs(low)
    names = sorted({abs(x) for c in extras for x in c})
    table = {}
    for v in names:
        word = 0
        for i, mask in enumerate(directions[:low]):
            if columns[v] & mask:
                word ^= runs[i]
        table[v] = (word, word ^ full)
    clauses = sorted(extras, key=lambda c: sum(table[abs(x)][0] != 0 for x in c))
    for batch in range(1 << (len(directions) - low)):
        if batch:
            base ^= directions[low + (batch & -batch).bit_length() - 1]
        words = {}
        for v in names:
            a, b = table[v]
            words[v], words[-v] = (b, a) if base & columns[v] else (a, b)
        alive = full
        for x, y, z in clauses:
            alive &= words[x] | words[y] | words[z]
            if not alive:
                break
        if alive:
            pattern = (alive & -alive).bit_length() - 1
            for j in range(low):
                if pattern >> j & 1:
                    base ^= directions[j]
            return {x: bool(base & mask) for x, mask in columns.items()}
    return None


def parity_plus(n, clauses):
    """Try the original rule, then the bounded multi-clause extension."""
    one = parity_one(n, clauses)
    if one is not None:
        return one
    parts = _split(n, clauses)
    if parts is None:
        return None
    blocks, extras, names = parts
    space, conflict = _affine(blocks, names)
    if conflict is not None:
        return conflict
    columns, base, basis = space
    visible = sum(columns[x] for x in {abs(v) for c in extras for v in c})
    directions = _project(basis, visible)
    rank = len(directions)
    # N is canonical DIMACS length in bits, charged to this component.
    # The normalized component cannot be larger than the original formula.
    size = len(f"p cnf {n} {len(clauses)}\n")
    size += sum(len(" ".join(map(str, row))) + 3 for row in clauses)
    budget = ((size * 8) ** 2).bit_length() - 1
    if rank > budget:
        return None
    key = _first_model(columns, base, directions, extras)
    if key is not None:
        return "SAT", key
    evidence = dict(blocks=[[*t, r] for t, r, _ in blocks],
                    clauses=list(map(list, extras)), rank=rank, patterns=1 << rank)
    # RUP-justify the residual sources, including those shortened by units.
    return "UNSAT", list(clauses), dict(projection=evidence)
