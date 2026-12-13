"""A connected satisfiable family. Use one six-dial block per gate."""
from itertools import combinations
from algebraic_lock import verify,text_bits
from probe import greedy,closure

BASE = [(2,3,-6),(-2,-4,6),(-1,-4,6),(-3,-4,-6),(-1,3,5),
        (1,-3,6),(-1,5,-6),(2,-4,-5),(-3,5,6),(4,-5,-6),
        (-3,-4,-5),(2,3,4),(-1,2,5),(-2,-5,6),(2,3,5),(-1,2,-6)]
EXTRA = [(-1,2),(-1,-4)]


def family(r):
    if r<3:
        raise ValueError("Use at least 3 blocks.")
    f=[(i,j,-k) for i,j,k in combinations(range(1,r+1),3)]
    for i in range(1,r+1):
        offset=r+6*(i-1)
        def lift(c):
            return tuple((offset+abs(v))*(1 if v>0 else -1) for v in c)
        f.extend(lift(c) for c in BASE)
        f.append((i,)+lift(EXTRA[0]))
        f.append((-i,)+lift(EXTRA[1]))
    return 7*r,f


def local_certificates():
    results=[]
    for gate in (0,1):
        f=BASE+[EXTRA[gate]]
        keys=[text_bits(x,6) for x in range(64) if verify(f,x)]
        B=closure(6,f,3)
        prefixes=[greedy(B,6,b) for b in (0,1)]
        assert len(keys)==7 and ('010101','101010')[gate] in keys
        assert not any(j in B for j in range(7))
        assert prefixes==['000','111']
        assert not any(k.startswith(('000','111')) for k in keys)
        results.append(dict(gate=gate,keys=keys,rank=len(B),greedy_prefixes=prefixes))
    return results


def write_cnf(path,n,f):
    from pathlib import Path
    Path(path).write_text(f'p cnf {n} {len(f)}\n'+''.join(
        ' '.join(map(str,c))+' 0\n' for c in f))


if __name__=='__main__':
    print(local_certificates())
    n,f=family(4)
    write_cnf('instances/blocks28.cnf',n,f)
    print(n,len(f))
