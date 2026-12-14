"""A solvable 3-CNF with a known zero key and a hard short-repair problem.

Everything is encoded in the clauses. Variable IDs 1,2,3 denote h,g,z.
Each of g and z has L copies, including the indicated representative.
"""
from dataclasses import dataclass
from pathlib import Path
from repair import bit, load, check_input
import argparse


@dataclass
class Gate:
    p:int
    original:list
    F:list
    D:int
    L:int
    G:int
    Z:int

    @property
    def n(self):
        return self.D+2*self.L

    def extend(self,solution):
        """Prepare target-side key at g=z=0 given an original solution."""
        x=1|(solution<<3)
        for j,(a,_,_) in enumerate(self.original):
            w=self.p+4+2*j
            x|=bit(w)
            if bool(solution&bit(a))!=(a>0):
                x|=bit(w+1)
        return x

    def short(self,x,solution):
        # h=0 implies g=0. Replace only h and the data, preserving z.
        return x if x&1 else self.extend(solution)|(x&self.Z)

    def fallback(self,x):
        # Always valid. Commit h=0. Clear g and its copies as well.
        return (x & ~(self.G|1)) if x&1 else x

    def extract(self,y):
        return (y>>3)&((1<<self.p)-1)


def build(p,H,L=None):
    check_input(p,H)
    if any(len(c)!=3 for c in H):
        raise ValueError('use triples of three distinct variables')
    D=p+2*len(H)+1
    L=2*D if L is None else L
    if L<=D:raise ValueError('copy count must exceed the small budget')
    h,g,z=1,2,3
    F=[(-g,h,z),(-g,h,-z)]
    def copies(base,start):
        group=bit(base)
        for q in range(start,start+L-1):
            group|=bit(q)
            for u in (h,-h):
                F.extend([(-base,q,u),(base,-q,u)])
        return group
    G=copies(g,D+3)
    Z=copies(z,D+3+L-1)
    def pin(v,literal):
        F.extend([(-g,-v,literal),(-g,v,-literal)])
    for x in range(4,p+4):pin(x,z)
    def shift(l):
        return l+3 if l>0 else l-3
    for j,(a,b,c) in enumerate(H):
        w=p+4+2*j
        v=w+1
        # At g=1 the common value of w,v is the truth of b when every x=z.
        pin(w,z if b>0 else -z)
        pin(v,z if b>0 else -z)
        F.extend([(g,-h,w),(-w,shift(a),v),(-v,shift(b),shift(c))])
    gate=Gate(p,H,F,D,L,G,Z)
    check_input(gate.n,F)
    assert all(len(row)==3 for row in F)
    assert max(abs(v) for row in F for v in row)==gate.n
    return gate


def dimacs(n,F):
    return f'p cnf {n} {len(F)}\n'+''.join(' '.join(map(str,row))+' 0\n' for row in F)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('input',type=Path)
    cli.add_argument('--write',type=Path)
    args=cli.parse_args()
    gate=build(*load(args.input))
    print(f'{gate.n} dials. {len(gate.F)} clauses. The all-zero key works.')
    print(f'If the original formula is SAT, radius at most {gate.D} suffices.')
    print(f'If it is UNSAT, the optimum radius is {gate.L+1}.')
    if args.write:args.write_text(dimacs(gate.n,gate.F))
