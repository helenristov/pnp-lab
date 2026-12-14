"""Try more than one pivot when the first choice reaches the depth limit.

No audit data, hints, known targets, or keys are used here. A failed capped
search is not a proof of impossibility. The two child traces are recorded
only when both succeed. All work in discarded attempts counts in the log.
"""
from locks12 import Probe,Checker,formulas
from locks import size,literals,digest

class Retry(Probe):
    def __init__(self,n,f,choices):
        super().__init__(n,f,'global')
        self.choices=choices
        self.retries=0

    def refute(self,preset,cap):
        """Return a tree, None for unknown, or False for a satisfying branch."""
        def visit(opened,u,b,t,d,pending):
            self.trials+=1
            while pending or u:
                if pending:
                    v=pending.pop()
                    i=abs(v)
                    bit=1<<(i-1)
                else:
                    bit=self.masks[(u&-u).bit_length()-1]&opened
                    i=bit.bit_length()
                    v=i if u&self.literal[i] else -i
                assert opened&bit and bit.bit_count()==1
                wrong=self.literal[-v]
                if u&wrong:return [0]
                opened^=bit
                u=(u&self.keep[i])|(b&wrong)
                b=(b&self.keep[i])|(t&wrong)
                t &= self.keep[i]
            if not (b or t):
                self.hits+=1
                return False
            if not d:return None
            ranking=[]
            opts=opened
            self.scores+=opts.bit_count()
            while opts:
                bit=opts&-opts
                opts^=bit
                i=bit.bit_length()
                x=4*(b&self.literal[i]).bit_count()+(t&self.literal[i]).bit_count()
                y=4*(b&self.literal[-i]).bit_count()+(t&self.literal[-i]).bit_count()
                ranking.append((-(1+x)*(1+y),i,i if x>=y else -i))
            for index,(_,_,pivot) in enumerate(sorted(ranking)[:self.choices]):
                if index:self.retries+=1
                a=visit(opened,u,b,t,d-1,[pivot])
                if a is False:return False
                if a is None:continue
                z=visit(opened,u,b,t,d-1,[-pivot])
                if z is False:return False
                if z is not None:return [pivot]+a+z
            return None
        return visit((1<<self.n)-1,0,0,(1<<len(self.f))-1,cap,list(preset))

    def test(self,t,cap):
        trees=[]
        for j,pair in self.threats[t]:
            proof=self.refute((-t,)+pair,cap)
            if not proof:return None
            trees.append([j,proof])
        return trees

def certify(n,f,t,trees):
    assert [j for j,_ in trees]==[j for j,c in enumerate(f,1) if -t in c]
    return max((Checker(n,f).proof([-t]+[-a for a in f[j-1] if a!=-t],tr)
                for j,tr in trees),default=0)

def cases():
    names={'holdout-090','larger-025','larger-041','larger-042','larger-065'}
    for group in ('holdout','larger'):
        for name,f in formulas(group):
            if name in names:yield name,size(name),f

def scan(n,f,choices=2,cap=9):
    search=Retry(n,f,choices)
    out={}
    for t in literals(n):
        proof=search.test(t,cap)
        if proof is not None:
            depth=certify(n,f,t,proof)
            assert depth<=cap
            out[t]=(depth,proof)
    return out,dict(nodes=search.trials,retries=search.retries,hits=search.hits,scored=search.scores)

if __name__=='__main__':
    import sys
    if not __debug__:raise SystemExit('Run with assertions enabled.')
    for name,n,f in cases():
        solutions,work=scan(n,f,*map(int,sys.argv[1:]))
        print(name,[(t,d) for t,(d,_) in solutions.items()],work,flush=True)
