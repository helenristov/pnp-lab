"""Construct lock families and the three random sample streams for note 04."""
from itertools import combinations, product
from random import Random
from pathlib import Path
from safe_groups import read_cnf

HERE = Path(__file__).resolve().parent

# Same six private variables and connectors as note 03, with fresh indices.
PRIVATE = [(2,3,-6),(-2,-4,6),(-1,-4,6),(-3,-4,-6),(-1,3,5),
           (1,-3,6),(-1,5,-6),(2,-4,-5),(-3,5,6),(4,-5,-6),
           (-3,-4,-5),(2,3,4),(-1,2,5),(-2,-5,6),(2,3,5),(-1,2,-6)]


def attach(n, clauses, gates):
    out = list(clauses)
    offset = n
    for gate in gates:
        assert 1 <= gate <= n
        out.extend(tuple(x + offset if x > 0 else x - offset for x in c) for c in PRIVATE)
        out += [(gate, -offset-1, offset+2), (-gate, -offset-1, -offset-4)]
        offset += 6
    return offset, out


def blocks(r):
    if r < 3:
        raise ValueError("Use at least three gates.")
    gates = range(1, r+1)
    return attach(r, [(i,j,-k) for i,j,k in combinations(gates, 3)], gates)


def parity(a, b, c):
    # Each clause rejects exactly one odd-parity assignment.
    return [(a,b,-c), (a,-b,c), (-a,b,c), (-a,-b,-c)]


def bridge(n, clauses):
    """Preserve keys one-to-one while forbidding proper nonempty autarkies."""
    assert n >= 2
    out = list(clauses)
    for x in range(1,n):
        out.extend(parity(x, x+1, n+x))
    return 2*n-1, out


def equal_ring(n):
    """All dials equal. Every edge uses both signs of the next-but-one dial."""
    assert n >= 3
    out = []
    for i in range(n):
        a,b,c = i+1, (i+1)%n+1, (i+2)%n+1
        out.extend([(-a,b,c),(-a,b,-c)])
    return n,out


def renamed(n, clauses, rng):
    labels = list(range(1,n+1))
    rng.shuffle(labels)
    labels = [v if rng.getrandbits(1) else -v for v in labels]
    new = []
    for clause in clauses:
        row = [labels[abs(v)-1] * (1 if v>0 else -1) for v in clause]
        rng.shuffle(row)
        new.append(tuple(row))
    rng.shuffle(new)
    return new


def dataset():
    for seed, sizes in [(20261213, range(4,10)), (20261214, (10,12,14,16)),
                        (20261215, (20,24,32,48,64))]:
        rng = Random(seed)
        for n in sizes:
            pool = [tuple(i*s for i,s in zip(ids,signs))
                    for ids in combinations(range(1,n+1),3)
                    for signs in product((-1,1),repeat=3)]
            for index in range(1,101):
                yield seed,n,index,rng.sample(pool,4*n)


def named():
    for p in sorted((HERE / 'instances').glob('*.cnf')):
        yield p.stem, read_cnf(p)
    for name in ('S','U'):
        n, f = read_cnf(HERE / 'instances' / (name + '.cnf'))
        yield name + '55', attach(n, f, (1,2,3,4))
    for n in (4,8,16,32):
        yield 'xor' + str(2*n-1), bridge(n, [])
    for n in (12,30,60):
        yield 'equal' + str(n), equal_ring(n)


def wrap(n, f, copies, linked=True):
    """Put copies of x_i XOR x_(i+1) along a path. Optionally link copies in cycles."""
    if n < 2 or copies < 2:
        raise ValueError("Need at least two originals and two copies.")
    rows = list(f)
    for i in range(1,n):
        group = [n+(i-1)*copies+j for j in range(1,copies+1)]
        for h in group:
            rows.extend(parity(i,i+1,h))
        if linked:
            for h,other in zip(group, group[1:]+group[:1]):
                rows.extend([(-h,other,i),(-h,other,-i)])
    return n+(n-1)*copies,rows


def windows(n, f):
    """Three new pairwise parity bits per consecutive triple, with their implied parity."""
    if n<4:
        raise ValueError("Need two adjacent windows.")
    rows=list(f)
    for i in range(n-2):
        a,b,c = i+1,i+2,i+3
        p,q,r = n+3*i+1,n+3*i+2,n+3*i+3
        for edge in ((a,b,p),(b,c,q),(c,a,r),(p,q,r)):
            rows.extend(parity(*edge))
    return n + 3*(n-2), rows


def triangles(n, f):
    """One edge per dial of the complete graph on 0..n. The star is the input."""
    if n<2:
        raise ValueError("Use n >= 2")
    edges = {pair:j+1 for j,pair in enumerate(combinations(range(n+1),2))}
    rows = list(f)
    for a,b,c in combinations(range(n+1),3):
        rows.extend(parity(edges[a,b], edges[b,c], edges[a,c]))
    return len(edges),rows


def write_cnf(path,n,f):
    Path(path).write_text(f"p cnf {n} {len(f)}\n" + ''.join(
        ' '.join(map(str,c))+' 0\n' for c in f), encoding="utf-8")


if __name__=="__main__":
    import argparse
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('kind',choices=('blocks','linked','plain','windows','triangles','S55','U55'))
    cli.add_argument('output',type=Path)
    cli.add_argument('--size',type=int,default=8,help='Gate count or copies per edge')
    args=cli.parse_args()
    if args.output.exists():
        cli.error("Choose a new filename.")
    if args.kind=='blocks':
        inst=blocks(args.size)
    elif args.kind in ('linked','plain'):
        inst=wrap(*blocks(4),args.size,args.kind=='linked')
    elif args.kind=='triangles':
        inst=triangles(*blocks(4))
    elif args.kind=='windows':
        inst=windows(*blocks(4))
    else:
        inst=dict(named())[args.kind]
    write_cnf(args.output,*inst)
