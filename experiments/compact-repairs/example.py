"""Read a four-dial repair as a table. Find its certificate before enumeration."""
from census import dimacs, valid
from repair import Planner, verify, apply


def show(key, n):
    return format(key, f"0{n}b")[::-1]


def demo():
    n, rows = dimacs('core.cnf')
    proof = Planner(n, rows).find(2)
    if not proof or not verify(n, rows, proof):
        raise RuntimeError('Expected a verified repair')
    print('Certified signed target', proof['target'], 'with budget', proof['radius'])
    print('Input     Output     Changes')
    for k in sorted(range(1 << n), key=lambda x: show(x, n)):
        if valid(k, rows):
            out = apply(proof, rows, k)
            if not valid(out, rows) or out & 1 or (k ^ out).bit_count() > 2:
                raise RuntimeError('Repair failed')
            print(show(k, n), '    ', show(out, n), '     ', (k ^ out).bit_count())


if __name__ == '__main__':
    demo()
