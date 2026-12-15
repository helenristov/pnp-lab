"""Locks where a long parity chain and two short links must agree."""
from itertools import product
from random import Random
from pathlib import Path


def xor3(v, charge):
    return [tuple(-x if b else x for x, b in zip(v, bits))
            for bits in product((0, 1), repeat=3) if sum(bits) % 2 != charge]


def wire(a, b, pad, charge):
    """Encode a XOR b = charge with two binary clauses disguised as triples."""
    signed_b = b if charge else -b
    return [(s*a, s*signed_b, t*pad) for s, t in product((1, -1), repeat=2)]


def little(disagree):
    # First two rows imply x3 XOR x4 = 1.
    return (xor3((1, 2, 3), 0) + xor3((1, 2, 4), 1)
            + wire(3, 5, 1, 0) + wire(4, 5, 2, 1-disagree))


def bridge_set():
    """Paired compatible/incompatible controls. Auxiliary IDs are never sent to the solver."""
    r = Random(52016631)
    for k in (4, 6, 8, 10, 12):
        for i in range(10):
            # A path on 2k vertices and a matching. Internal edges appear twice.
            n = 3*k + 4
            a, b, h, p, q = 1, 2, 3, 4, 5
            verts = list(range(2*k))
            r.shuffle(verts)
            edges = list(zip(range(2*k-1), range(1, 2*k))) + list(zip(verts[::2], verts[1::2]))
            incidence = [[j for j, edge in enumerate(edges, 6) if v in edge] for v in range(2*k)]
            incidence[0].append(a)
            incidence[-1].append(b)
            charge = [r.randrange(2) for _ in verts]
            link = r.randrange(2)
            rows = [c for vs, d in zip(incidence, charge) for c in xor3(vs, d)]
            rows += wire(a, h, p, link)
            # Independently relabel each pair. The two locks differ in just one link.
            labels = list(range(1, n+1))
            r.shuffle(labels)
            change = [0] + [x*r.choice((-1, 1)) for x in labels]
            for disagree in (0, 1):
                second = link ^ (sum(charge) % 2) ^ disagree
                f = []
                for c in rows + wire(b, h, q, second):
                    t = [change[abs(x)] * (1 if x>0 else -1) for x in c]
                    r.shuffle(t)
                    f.append(tuple(t))
                r.shuffle(f)
                status = 'UNSAT' if disagree else 'SAT'
                yield f'bridge-{n}-{i:02}-{disagree}', 'Bridge', n, f, status


def write(path, n, f):
    Path(path).write_text(f"p cnf {n} {len(f)}\n" + "".join(
        " ".join(map(str, row)) + " 0\n" for row in f), encoding="ascii")


if __name__ == "__main__":
    for i, tag in enumerate(("possible", "impossible")):
        write(Path(__file__).parent / "examples" / (tag + ".cnf"), 5, little(i))
