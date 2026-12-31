"""Check exhaustion of a logarithmically bounded affine projection.

This verifier depends only on the signed database established by the RUP
checker. It reconstructs the affine constraints and the projected patterns
without trusting a graph, an elimination order, or any solver masks.
"""
from collections import Counter
from itertools import product


def _visible_forms(blocks, visible):
    # Factor the system with all hidden columns before any visible column.
    # A hidden pivot can always be filled in later, so only equations with
    # visible pivots restrict the projection. Keep the rows as sets.
    pivots = {}
    for a, b, c, rhs in blocks:
        row = {a, b, c}
        while row:
            x = min(row - visible or row)
            if x not in pivots:
                pivots[x] = row, rhs
                break
            prev, bit = pivots[x]
            row ^= prev
            rhs ^= bit
        else:
            assert rhs == 0, "inconsistent equations require an XOR proof"

    # Back-substitute to get (coefficients over free visible bits, constant).
    # Every free bit occurs as a coordinate, hence the patterns are distinct.
    forms = {}
    rank = 0
    for x in sorted(visible, reverse=True):
        if x not in pivots:
            forms[x] = 1 << rank, 0
            rank += 1
        else:
            row, rhs = pivots[x]
            mask = 0
            for y in row - {x}:
                vec, offset = forms[y]
                mask ^= vec
                rhs ^= offset
            forms[x] = mask, rhs
    return rank, forms


def _exhaust(rank, forms, clauses):
    # For each fixed high prefix, bit j of a packed column represents low
    # assignment j. Keep at most 65,536 assignments per column in memory.
    low = min(16, rank)
    width = 1 << low
    full = (1 << width) - 1
    bits = []
    for i in range(low):
        step = 1 << i
        column = ((1 << step) - 1) << step
        while 2 * step < width:
            step *= 2
            column |= column << step
        bits.append(column)

    columns = {}
    for x, (mask, offset) in forms.items():
        word = full if offset else 0
        for i, bit in enumerate(bits):
            if mask & (1 << i):
                word ^= bit
        columns[x] = (mask >> low, (word, full ^ word))

    # Check clauses constant across a chunk first. Flipping a variable's
    # high-prefix contribution swaps its positive and negative columns.
    def varies(lit):
        return bool(forms[abs(lit)][0] & ((1 << low) - 1))

    ordered = sorted(clauses, key=lambda c: sum(map(varies, c)))
    for prefix in range(1 << (rank - low)):
        signed = {}
        for x, (high, words) in columns.items():
            flip = (prefix & high).bit_count() & 1
            signed[x], signed[-x] = words[flip], words[1 - flip]
        remaining = full
        for x, y, z in ordered:
            remaining &= signed[x] | signed[y] | signed[z]
            if not remaining:
                break
        assert not remaining, "an attainable pattern satisfies every added clause"


def check_projection(n, rows, members, payload):
    """Verify a projected UNSAT witness using original rows and post-RUP members."""
    if not __debug__:
        raise RuntimeError("certificate checking requires assertions")
    assert type(payload) is dict and set(payload) == {"blocks", "clauses", "rank", "patterns"}, \
        "invalid projection schema"
    blocks, clauses = payload["blocks"], payload["clauses"]
    assert type(blocks) is list and len(blocks) >= 4, "missing parity blocks"
    assert type(clauses) is list and clauses, "missing additional clauses"
    counts = Counter()
    seen = set()
    for block in blocks:
        assert type(block) in (list, tuple) and len(block) == 4, "invalid block"
        assert all(type(x) is int for x in block), "noninteger block"
        a, b, c, rhs = block
        assert 1 <= a < b < c <= n and rhs in (0, 1), "invalid parity equation"
        triple = a, b, c
        assert triple not in seen, "duplicate block"
        seen.add(triple)
        counts.update(triple)
        for bits in product((0, 1), repeat=3):
            if sum(bits) % 2 != rhs:
                forbidden = frozenset(-x if v else x for x, v in zip(triple, bits))
                assert forbidden in members, "missing signed parity source"
    assert min(counts.values()) >= 2, "incomplete parity core"

    visible = set()
    for row in clauses:
        assert type(row) in (list, tuple) and len(row) == 3, "invalid extra clause"
        assert all(type(x) is int and abs(x) in counts for x in row), "invalid extra variable"
        support = set(map(abs, row))
        assert len(support) == 3, "repeated extra variable"
        assert frozenset(row) in members, "missing signed extra clause"
        visible.update(support)

    # Canonical DIMACS, using only the original input to charge the budget.
    size = len(f"p cnf {n} {len(rows)}\n")
    size += sum(2 + sum(len(str(x)) + 1 for x in row) for row in rows)
    cap = ((8 * size) ** 2).bit_length() - 1
    rank, forms = _visible_forms(blocks, visible)
    assert rank <= cap, "projection exceeds verification budget"
    assert type(payload["rank"]) is int and payload["rank"] == rank, "wrong projection rank"
    assert type(payload["patterns"]) is int and payload["patterns"] == 1 << rank, \
        "wrong projection size"
    _exhaust(rank, forms, clauses)
