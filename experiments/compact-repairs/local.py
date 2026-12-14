"""Compile a move for a proposed target by bounded search on the input key."""
from repair import bit

class Compiled:
    def __init__(self,n,F):
        self.n=n
        self.F=F
        self.affected=[[] for _ in range(2*n+1)]
        for c in F:
            mask=sum(bit(q) for q in c)
            pattern=sum(bit(q) for q in c if q<0)
            for q in c:
                self.affected[-q].append((mask,pattern))

    def move(self,key,target,radius):
        """Return a repaired integer key or None. The old key must satisfy F."""
        if not 0<abs(target)<=self.n or not 1<=radius<=self.n:
            raise ValueError('invalid budget or target')
        if bool(key&bit(target)) == (target>0):return key
        def visit(changed,steps):
            trial=key^changed
            for v in steps:
                for mask,pat in self.affected[v]:
                    if trial&mask!=pat:continue
                    if len(steps)>=radius:return None
                    # Any successful extension must touch some currently
                    # untouched variable in this failed clause.
                    choices=mask&~changed
                    while choices:
                        q=choices&-choices
                        choices-=q
                        v=q.bit_length()
                        if key&q:v=-v
                        result=visit(changed|q,steps+(v,))
                        if result is not None:return result
                    return None
            return trial
        return visit(bit(target),(target,))
