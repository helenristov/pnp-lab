"""Check the adjustable copy-length argument on two example hidden formulas.

A companion to page 9. Prints a small table and does not alter the data files.
"""
from gate import build
from repair import bit, load
from census import ROOT, keys, valid


def trial(factor, filename):
    p, H = load(ROOT / "data" / filename)
    D = p + 2 * len(H) + 1
    gate = build(p, H, L=(factor + 1) * D)
    budget = factor * D
    S = set(keys(gate.n, gate.F))
    assert 0 in S and valid(0, gate.F)
    answers = {x for x in range(1 << p) if valid(x, H)}
    assert {gate.extract(x) for x in S if x & 1 and x.bit_count() <= budget} == answers
    assert all(x & gate.G in (0, gate.G) and x & gate.Z in (0, gate.Z) for x in S)
    pinned = [x for x in S if x & gate.G]
    assert len(pinned) == 2
    for x in S:
        f = gate.fallback(x)
        assert f in S and not f & 1 and (x ^ f).bit_count() <= gate.L + 1
        if answers:
            y = gate.short(x, min(answers))
            assert y in S and y & 1 and (x ^ y).bit_count() <= D
            if x & 1:
                assert x == y
    # Check one obstructing input for each competing signed target. A group
    # representative is sufficient since every copy agrees on every key.
    for i in range(1, D + 3):
        q = bit(i)
        for b in (0, 1):
            if i == 1 and b and answers:
                continue
            source = next(x for x in [*pinned, 0] if bool(x & q) != b)
            nearest = min((x ^ source).bit_count() for x in S if bool(x & q) == b)
            assert nearest > budget
            if not answers:
                assert nearest >= gate.L + 1
    kind = 'SAT' if answers else 'UNSAT'
    print(f'{kind:6} {factor:>6} {gate.n:>7} {D:>6} {gate.L:>6} {budget:>9} {len(answers):>12}')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Keep assertions enabled.')
    print('Hidden factor   dials      D      L   allowed   extractions')
    for k in (1, 2, 5, 10):
        for file in ('hidden-yes.cnf', 'hidden-no.cnf'):
            trial(k, file)
