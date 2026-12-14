"""A connected family that separates a final pair trial from a reusable partial move."""
from itertools import combinations, product
from instances import check_key, simplify
from kernel import Kernel
from pair_search import try_pairs
from probe import resume, tails


def make_case(m):
    # Dial 1 is the shared c. Each new pair gets the next two numbers.
    clauses = []
    for j in range(1, m+1):
        triple = (1, 2*j, 2*j+1)
        clauses.extend((triple, tuple(-x for x in triple)))
    return dict(n=2*m+1, rows=clauses, prefix=[])


def easy_pairs(case):
    """Find any pair satisfying all clauses it touches. Repeat on the rest.

    This uses no list of the special pairs. It is sound on normalized CNF and
    can return None. It is a separate control, outside the 41-lock comparison.
    """
    f, w = case['rows'], set()
    while f:
        active = sorted({abs(t) for clause in f for t in clause})
        step = None
        for i, j in combinations(active, 2):
            for a, b in product((-i, i), (-j, j)):
                trial = {a, b}
                if not any(tails(f, trial)):
                    step = trial
                    break
            if step:
                break
        if step is None:
            return None
        w.update(step)
        shorter = simplify(f, step)
        assert len(shorter) < len(f)
        f = shorter
    key = ''.join('1' if k in w else '0' for k in range(1, case['n']+1))
    assert check_key(key, case['rows'])
    return key


def run():
    print('pairs / dials / keys / pair trials / fewest initial guesses for P2 / partial-pair key')
    for m in range(2, 6):
        case = make_case(m)
        n = case['n']
        f = case['rows']
        k = Kernel(f, native=False)
        models = [''.join(a) for a in product('01', repeat=n) if check_key(''.join(a), f)]
        assert len(models) == 2 * 3**m
        for i in k.vs:
            for seed in (i, -i):
                assert k.call((seed,))[1] == {seed}
                assert any(not check_key(a[:i-1] + str(int(seed>0)) + a[i:], f) for a in models)
        assert resume(case, 'repair', 2)['status'] == 'UNKNOWN'
        tried = try_pairs(case)
        assert tried['status'] == 'UNKNOWN' and tried['trials'] == 2*n*(n-1)
        for width in range(m+1):
            for subset in combinations(k.vs, width):
                for a in product(*[(-i, i) for i in subset]):
                    assert k.call(a)[0] != 0
        # c=0 and each first outer bit=0 force the other outer bits on.
        assert k.call((-1,) + tuple(-2*i for i in range(1, m+1)))[0] == 0
        key = easy_pairs(case)
        assert key in models
        print(m, n, len(models), tried['trials'], m+1, key)
    assert easy_pairs(make_case(31)) is not None
    print('The partial-pair rule also checked a key on 63 dials.')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O.')
    run()
