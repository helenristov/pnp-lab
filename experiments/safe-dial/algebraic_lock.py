#!/usr/bin/env python3
"""Find dial reversals using bounded-degree Boolean polynomial calculus.

Python 3.10+, standard library. Try: python algebraic_lock.py --degree 4
Pass a DIMACS 3-CNF filename to solve a different lock. Each clause must
use three distinct variables. UNKNOWN is inconclusive. The solver never
enumerates the 2**n possible keys, but high degree can be just as costly.
"""
from argparse import ArgumentParser
from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations
from math import comb
from pathlib import Path


def text_bits(value, n):
    return format(value, f'0{n}b')[::-1]


def verify(clauses, key):
    return all(any(((key >> (abs(lit)-1)) & 1) == (lit > 0)
                   for lit in clause) for clause in clauses)


def columns(n,d):
    return sum(comb(n,j) for j in range(min(d,n)+1))


@lru_cache(maxsize=10)
def layout(n,d):
    # A monomial is the bit mask of its variables. Its position in a row
    # is a compact column index. The constant is always column zero.
    terms = [sum(1<<i for i in s) for k in range(d+1)
             for s in combinations(range(n),k)]
    pos = {m:j for j,m in enumerate(terms)}
    lower = columns(n,d-1)
    times = [[pos[terms[j] | (1<<i)] for j in range(lower)] for i in range(n)]
    return terms,pos,lower,times


def clause_row(clause, pos):
    # x_i = 1 + m_i. A positive literal is false at m_i=1, a negative
    # literal at m_i=0. Multiply the three indicators of falsity.
    monomials = [0]
    for lit in clause:
        v = 1 << (abs(lit)-1)
        multiplied = [m | v for m in monomials]
        monomials = multiplied if lit>0 else monomials+multiplied
    return sum(1 << pos[m] for m in monomials)


def insert(basis,row):
    """Eliminate from high degree down. Return a new independent row or zero."""
    while row:
        j = row.bit_length()-1
        if j not in basis:
            basis[j] = row
            return row
        row ^= basis[j]
    return 0


def multiply(row,mapping):
    out = 0
    while row:
        j = row.bit_length()-1
        row ^= 1<<j
        out ^= 1<<mapping[j]  # XOR cancels duplicate products; m_i^2 = m_i
    return out


def closure(n,f,d):
    _,pos,lower,times = layout(n,d)
    basis,queue = {},[]
    def add(r):
        new = insert(basis,r)
        if new and new.bit_length() <= lower:
            queue.append(new)
    for clause in f:
        add(clause_row(clause,pos))
        if 0 in basis:
            return basis
    # Echelon order ensures the lower-degree rows span the full intersection
    # with polynomials of degree < d. Each such row needs processing only once.
    while queue:
        r = queue.pop()
        for mapping in times:
            add(multiply(r,mapping))
            if 0 in basis:
                return basis
    return basis


def linear_readout(basis,n):
    # Column 0 represents 1. Choose zero flips for nonpivot singletons.
    z = 1
    for j in range(1,n+1):
        if j in basis and (basis[j] & z).bit_count()%2:
            z |= 1<<j
    return z>>1


def conditional_readout(basis,n,d):
    # Restrict the linearized moments one dial at a time. Feasibility is
    # necessary only. No backtracking and no UNSAT claims from this step.
    work = basis.copy()
    mask = 0
    times = layout(n,d)[3]
    for i, mapping in enumerate(times):
        for b in (0,1):
            trial = work.copy()
            for j,k in enumerate(mapping):
                insert(trial,(1<<k) ^ (b<<j))
                if 0 in trial:
                    break
            if 0 not in trial:
                work = trial
                mask |= b<<i
                break
        else:
            return None
    return mask


@dataclass(frozen=True)
class Result:
    status: str
    mask: int | None
    key: int | None
    stage: str
    rank: int  # for refutations, rank when 1 was found (early stop)
    width: int
    linear_rank: int | None


def solve(n,clauses,degree=4,condition=True):
    f = tuple(tuple(c) for c in clauses)
    if n<3 or degree<3 or any(len(c)!=3 or len(set(map(abs,c)))!=3 or
                 any(not 1<=abs(l)<=n for l in c) for c in f):
        raise ValueError('Use degree >= 3 and three distinct dials per clause.')
    d = min(n,degree)
    size = columns(n,d)
    basis = closure(n,f,d)
    if 0 in basis:
        return Result('UNSAT',None,None,'derived 1 = 0',len(basis),size,None)
    r = sum(j in basis for j in range(1,n+1))
    ones = (1<<n)-1
    m = linear_readout(basis,n)
    if verify(f,ones^m):
        return Result('SAT',m,ones^m,'direct',len(basis),size,r)
    if condition:
        m = conditional_readout(basis,n,d)
        if m is not None and verify(f,ones^m):
            return Result('SAT',m,ones^m,'conditioned',len(basis),size,r)
    return Result('UNKNOWN',None,None,'inconclusive',len(basis),size,r)


SIX = [(-2,-4,-6),(-3,4,-5),(1,-2,6),(-3,5,6),(2,3,-4),(2,3,6),
       (4,5,-6),(-1,3,6),(3,4,-6),(1,2,-4),(-1,-3,-5),(2,-3,5)]


def read_cnf(path):
    n,m = None,None
    f,row = [],[]
    for line in Path(path).read_text().splitlines():
        line = line.strip()
        if not line or line[0]=='c':
            continue
        if line.startswith('p cnf '):
            n,m = map(int,line.split()[2:])
            continue
        for token in map(int,line.split()):
            if token:
                row.append(token)
            else:
                f.append(tuple(row))
                row=[]
    if n is None or row or len(f)!=m:
        raise ValueError('Bad DIMACS header or clause count.')
    return n,f


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('file',nargs='?',help='DIMACS 3-CNF file (default: both six-dial examples)')
    p.add_argument('-d','--degree',type=int,default=4)
    p.add_argument('--direct-only',action='store_true')
    args=p.parse_args()
    for n,f in ([read_cnf(args.file)] if args.file else [(6,SIX[:-1]),(6,SIX)]):
        r=solve(n,f,args.degree,not args.direct_only)
        print(n,'dials,',len(f),'clauses:',r.status,r.stage,'columns',r.width)
        if r.key is not None:
            print('Flips:',text_bits(r.mask,n),'Key:',text_bits(r.key,n))
