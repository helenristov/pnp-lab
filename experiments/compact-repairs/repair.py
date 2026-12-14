"""Find a fixed safe turn using a bounded tree of conditional changes.

Standard library Python. The search and proof use only the clauses. A negative
answer means UNKNOWN. Signed IDs are one-based. Key integers use dial 1 as bit 0.
"""
from functools import lru_cache
from collections import Counter
from pathlib import Path
import argparse
import json


def bit(i):
    return 1 << (abs(i)-1)


def load(path):
    lines=[s.split() for s in Path(path).read_text().splitlines() if s.strip() and not s.startswith('c')]
    fmt,kind,n,m=lines[0]
    if (fmt,kind)!=('p','cnf') or int(m)!=len(lines)-1 or any(r[-1]!='0' for r in lines[1:]):
        raise ValueError('expected a DIMACS header and one zero-terminated clause per line')
    return int(n),[tuple(map(int,row[:-1])) for row in lines[1:]]


def check_input(n,F):
    if n<1 or any(len(c)>3 or len(set(map(abs,c)))!=len(c) or
                  any(not 1<=abs(i)<=n for i in c) for c in F):
        raise ValueError('expected clauses of width at most 3 on distinct dials')


class Planner:
    def __init__(self,n,F):
        check_input(n,F)
        self.n,self.F=n,F
        self.occ=[[] for _ in range(2*n+1)]
        self.units=[]
        self.empty=False
        for j,c in enumerate(F):
            if not c:self.empty=True
            if len(c)==1:self.units.append(c[0])
            for v in c:
                other=[q for q in c if q!=v]
                self.occ[-v].append((j,other))
        self.calls=self.nodes=0
        self.count=Counter(x for c in F for x in c)

    def close(self,old,extra):
        """Extend the known mandatory literals by unit propagation or None upon contradiction."""
        self.calls+=1
        if self.empty:return None
        todo=list(extra)
        known=set(old)
        while todo:
            v=todo.pop()
            if v in known:continue
            if -v in known:return None
            known.add(v)
            for _,rest in self.occ[v]:
                if not rest:return None
                if -rest[0] in known:
                    if len(rest)==1:return None
                    todo.append(rest[1])
                elif len(rest)==2 and -rest[1] in known:
                    todo.append(rest[0])
        return frozenset(known)

    def target(self,t,radius):
        if not 1<=abs(t)<=self.n or not 1<=radius<=self.n:
            raise ValueError('invalid target or change budget')
        guards=self.close((),self.units+[-t])
        if guards is None:
            return dict(target=t, radius=radius, tree={'impossible':True})
        @lru_cache(None)
        def visit(changes,old):
            self.nodes+=1
            # Signed changes specify final values. Each was false on input.
            base=set(changes)
            touched=sorted({j for literal in changes for j,_ in self.occ[literal]})
            branches=[]
            for j in touched:
                c=self.F[j]
                if not base.isdisjoint(c):
                    continue
                movable=[v for v in c if -v not in base]
                if any(v in old for v in movable):
                    continue
                # For c to fail after these changes, every untouched
                # literal in c must already be false in the old key.
                forced=self.close(old,[-v for v in movable])
                if forced is None:
                    continue
                if len(changes)>=radius:
                    return None
                for literal in sorted(movable,key=lambda z:(self.count[-z],abs(z))):
                    child=visit(changes|{literal},forced)
                    if child is not None:
                        branches.append([j+1,literal,child])
                        break
                else:
                    return None
            return {'if_broken':branches}
        result=visit(frozenset([t]),guards)
        visit.cache_clear()
        return None if result is None else dict(target=t,radius=radius,tree=result)

    def find(self,radius):
        # Try the settings that could break fewest clauses first.
        targets=sorted((v for i in range(1,self.n+1) for v in (-i,i)),
                       key=lambda v:(self.count[-v],abs(v),v))
        for t in targets:
            cert=self.target(t,radius)
            if cert is not None:return cert
        return None


def apply(cert,F,key):
    """Apply a certificate to an integer key. Input must satisfy F."""
    t=cert['target']
    if bool(key&bit(t))==(t>0):return key
    cur=key^bit(t)
    node=cert['tree']
    while True:
        if 'impossible' in node:raise ValueError('input violates a precondition')
        for j,literal,child in node['if_broken']:
            if not any(bool(cur&bit(v))==(v>0) for v in F[j-1]):
                cur ^= bit(literal)
                node=child
                break
        else:
            return cur


def verify(n,F,cert):
    """Independent slow scan of every clause, including unchanged clauses.

    Under each branch premise, give every unhandled output failure a direct
    unit-propagation refutation. No planner cache or solution list is used.
    """
    check_input(n,F)
    def impossible(given):
        a=set(given)
        if any(-v in a for v in a):return True
        while True:
            size=len(a)
            for c in F:
                if not a.isdisjoint(c):continue
                rest=[v for v in c if -v not in a]
                if not rest:return True
                if len(rest)==1:a.add(rest[0])
            if size==len(a):return False
    if cert is None:return False
    t=cert['target']
    radius=cert['radius']
    if not (0<abs(t)<=n and 0<radius<=n):return False
    if 'impossible' in cert['tree']:return impossible({-t})
    def node_ok(node,changed,given):
        if len(changed)>radius or 'if_broken' not in node:return False
        branches={j:(u,w) for j,u,w in node['if_broken']}
        if len(branches)!=len(node['if_broken']) or any(j<1 or j>len(F) for j in branches):
            return False
        for j,c in enumerate(F,1):
            if not set(c)&(changed | {-z for z in changed}):
                if j in branches:return False
                continue
            failure=given|{v if v in changed or -v in changed else -v for v in c}
            if j in branches:
                v,child=branches[j]
                if v not in c or v in changed or -v in changed or -v not in failure:return False
                if not node_ok(child,changed|{v},failure):return False
            elif not impossible(failure):return False
        return True
    return node_ok(cert['tree'],{t},{-t})


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input',type=Path,nargs='?',default=Path(__file__).parent/'inputs/core.cnf')
    parser.add_argument('--radius',type=int,default=2)
    parser.add_argument('--target',type=int)
    args=parser.parse_args()
    n,F=load(args.input)
    solver=Planner(n,F)
    cert=solver.target(args.target,args.radius) if args.target else solver.find(args.radius)
    if cert is None:
        print('UNKNOWN. No turn certified at this budget.')
    else:
        if not verify(n,F,cert):raise RuntimeError('invalid certificate')
        print(json.dumps(cert,indent=2))
        print('Certified. Commit only the signed target.')
