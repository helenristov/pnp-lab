"""Bounded proofs of a safe one-dial move. This module never loads keys,
trial labels or audit results. It requires Python 3.12, standard library only.
"""
from locks import ROOT,formulas,size,literals,digest,write
from multiprocessing import Pool
from pathlib import Path
import argparse

class Probe:
    def __init__(self,n,f,mode):
        assert mode in ['local','global']
        self.mode=mode
        self.n=n
        self.f=f
        self.literal=[0]*(2*n+1)
        self.masks=[]
        self.trials=self.hits=self.scores=0
        self.threats={v:[] for v in literals(n)}
        for j,c in enumerate(f,1):
            assert len(c)==len(set(map(abs,c)))==3 and all(1<=abs(v)<=n for v in c)
            self.masks.append(sum(1<<(abs(v)-1) for v in c))
            for v in c:
                self.literal[v]|=1<<(j-1)
                self.threats[-v].append((j,tuple(-z for z in c if z!=v)))
        self.keep=[~(self.literal[q]|self.literal[-q]) for q in range(n+1)]

    def prove(self,presets,depth,trace=False):
        """Search for a contradiction under assumptions. For an opposed clause
        (-t, a, b) the assumptions are (-t, -a, -b). The residual clause
        (a OR b) follows iff there is a contradiction. -t follows from the
        other two assumptions, and is kept explicitly to match Note 10.
        Return depth, or None for an inconclusive search. In trace mode,
        return a flat preorder list. A zero marks a unit conflict leaf.
        """
        sign=self.literal
        keep=self.keep
        masks=self.masks
        local=self.mode=='local'
        def visit(opened,u,b,t,budget,pending):
            self.trials+=1
            while pending or u:
                if pending:
                    v=pending.pop()
                    i=abs(v)
                    bit=1<<(i-1)
                else:
                    bit=masks[(u&-u).bit_length()-1]&opened
                    i=bit.bit_length()
                    v=i if u&sign[i] else -i
                assert opened&bit and bit.bit_count()==1
                wrong=sign[-v]
                if u&wrong:return [0] if trace else 0
                opened^=bit
                u=(u&keep[i])|(b&wrong)
                b=(b&keep[i])|(t&wrong)
                t &= keep[i]
            if not (b or t):
                self.hits+=1
                return None
            if not budget:return None
            pool=b or t
            opts=opened&masks[(pool&-pool).bit_length()-1] if local else opened
            self.scores+=opts.bit_count()
            best=-1
            while opts:
                bit=opts&-opts
                opts^=bit
                i=bit.bit_length()
                x=4*(b&sign[i]).bit_count()+(t&sign[i]).bit_count()
                y=4*(b&sign[-i]).bit_count()+(t&sign[-i]).bit_count()
                score=(1+x)*(1+y)
                if score>best:
                    best=score
                    pivot=i if x>=y else -i
            a=visit(opened,u,b,t,budget-1,[pivot])
            if a is None:return None
            z=visit(opened,u,b,t,budget-1,[-pivot])
            if z is None:return None
            if trace:return [pivot]+a+z
            return 1+max(a,z)
        return visit((1<<self.n)-1,0,0,(1<<len(self.f))-1,depth,list(presets))

    def check(self,t,depth,trace=False):
        d=0
        trees=[]
        for j,pair in self.threats[t]:
            proof=self.prove((-t,)+pair,depth,trace)
            if proof is None:return None
            if trace:trees.append([j,proof])
            else:d=max(d,proof)
        return trees if trace else d

    def scan(self,depth):
        found=[]
        touches=[]
        for t in literals(self.n):
            before=self.hits
            proof=self.check(t,depth)
            touches.append(self.hits-before)
            if proof is not None:found.append([t,proof])
        return dict(proofs=found,hit_counts=touches,nodes=self.trials,scores=self.scores)

def run_one(row):
    name,f=row
    result={'name':name,'digest':digest(f)}
    for mode in ('local','global'):
        for d in (8,9):
            result[mode+str(d)]=Probe(size(name),f,mode).scan(d)
    return result

def run(group,dest,workers):
    dest.mkdir(exist_ok=True,parents=True)
    with Pool(workers) as pool,(dest/(group+'-search.jsonl')).open('w') as out:
        for j,row in enumerate(pool.imap(run_one,formulas(group)),1):
            write(out,row)
            if j%25==0:print('Searched',group,j,flush=True)

if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions.')
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--group',choices=['original','holdout','larger'],default='original')
    ap.add_argument('--out',type=Path,default=ROOT/'rerun')
    ap.add_argument('--workers',type=int,default=4)
    args=ap.parse_args()
    run(args.group,args.out,args.workers)
