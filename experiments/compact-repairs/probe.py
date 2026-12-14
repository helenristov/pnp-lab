"""Certify a single-dial repair by bounded refutations. Uses no model list.

For each candidate t, every clause (-t,a,b) is tested under (-t,-a,-b).
An impossible combination for every such clause proves that flipping t alone
works. The CNF has at most three distinct variables per clause.
"""
from repair import check_input, bit
from collections import Counter


class Probe:
    def __init__(self,n,F):
        check_input(n,F)
        self.n,self.F=n,F
        self.pos=[0]*n
        self.neg=[0]*n
        self.support=[]
        self.groups=[0]*4
        self.obs=Counter()
        for j,c in enumerate(F):
            self.groups[len(c)] |= 1<<j
            self.support.append(sum(bit(x) for x in c))
            for v in c:
                (self.pos if v>0 else self.neg)[abs(v)-1] |= 1<<j
        self.occ=[a|b for a,b in zip(self.pos,self.neg)]
        self.trials=0
        self.complete_at_first=None

    def refute(self,preset,cap):
        # u, b, t are bitsets of unsatisfied clauses with 1, 2, 3 open literals.
        # The split variable rule is independent of the depth budget. A
        # returned integer is the depth of the refutation. None is inconclusive.
        if self.groups[0]:return 0
        p,m,occ=self.pos,self.neg,self.occ
        def visit(free,u,b,t,budget,pending):
            self.trials+=1
            while pending or u:
                if pending:
                    val=pending.pop()
                    j=abs(val)-1
                    mask=1<<j
                    positive=val>0
                else:
                    mask=self.support[(u&-u).bit_length()-1]&free
                    j=mask.bit_length()-1
                    positive=bool(u&p[j])
                assert free&mask
                wrong=m[j] if positive else p[j]
                if u&wrong:return 0
                free ^= mask
                u=(u&~occ[j])|(b&wrong)
                b=(b&~occ[j])|(t&wrong)
                t&=~occ[j]
            if not (b|t):
                self.obs['complete_branch']+=1
                return None
            if not budget:
                self.obs['cutoffs']+=1
                return None
            q=b or t
            opts=self.support[(q&-q).bit_length()-1]&free
            best=-1
            while opts:
                mask=opts&-opts
                opts-=mask
                j=mask.bit_length()-1
                a=4*(b&p[j]).bit_count()+(t&p[j]).bit_count()
                z=4*(b&m[j]).bit_count()+(t&m[j]).bit_count()
                score=(a+1)*(z+1)
                if score>best:
                    best=score
                    split=j+1 if a>=z else -j-1
            left=visit(free,u,b,t,budget-1,[split])
            if left is None:return None
            right=visit(free,u,b,t,budget-1,[-split])
            if right is None:return None
            return 1+max(left,right)
        return visit((1<<self.n)-1,*self.groups[1:],cap,list(preset))

    def all_targets(self,cap):
        if cap<0:raise ValueError('negative depth')
        proofs={}
        for i in range(1,self.n+1):
            for t in (-i,i):
                depth=0
                for c in self.F:
                    if -t not in c:continue
                    given=[-t]+[-v for v in c if v!=-t]
                    d=self.refute(given,cap)
                    if d is None:break
                    depth=max(depth,d)
                else:
                    if not proofs:self.complete_at_first=self.obs["complete_branch"]
                    proofs[t]=depth
        return proofs
