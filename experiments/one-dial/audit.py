"""Post hoc validation. A complete SAT search stops at the first model for
each question. This routine may run in exponential time. It is never called
by the bounded proof searches.
"""
import argparse
from pathlib import Path
from multiprocessing import Pool
from collections import Counter
from locks import size,ROOT, N, formulas,literals,threats,valid,holds,key,digest,write

class Judge:
    def __init__(self,n,f):
        self.n,self.f=n,f
        self.true=[0]*(2*n+1)
        self.mask=[]
        for j,c in enumerate(f):
            self.mask.append(sum(1<<(abs(v)-1) for v in c))
            for v in c:self.true[v]|=1<<j
        self.every=(1<<len(f))-1
        self.cache=[]
        self.answers={}
        self.nodes=self.calls=0

    def ask(self,*preset):
        """Return one satisfying word with these signed literals, or None."""
        q=tuple(sorted(preset))
        if q in self.answers:return self.answers[q]
        mask=sum(1<<(abs(v)-1) for v in q)
        pat=sum(1<<(v-1) for v in q if v>0)
        for w in self.cache:
            if w&mask==pat:return w
        self.calls+=1
        n=self.n
        pos=self.true
        supp=self.mask
        def dfs(opened,value,unit,binary,triple,pending):
            self.nodes+=1
            while unit or pending:
                if pending:
                    v=pending[-1]
                    pending=pending[:-1]
                    bit=1<<(abs(v)-1)
                else:
                    bit=opened&supp[unit.bit_length()-1]
                    v=bit.bit_length()
                    if pos[-v]&unit:v=-v
                assert opened&bit
                if pos[-v]&unit:return None
                opened^=bit
                if v>0:value|=bit
                wrong=pos[-v]
                omit=~(wrong|pos[v])
                unit=(unit&omit)|(wrong&binary)
                binary=(binary&omit)|(wrong&triple)
                triple&=omit
            if not (binary|triple):return value
            choices=supp[(binary or triple).bit_length()-1]&opened
            best=-1
            while choices:
                b=choices&-choices
                choices^=b
                j=b.bit_length()
                a=3*(pos[j]&binary).bit_count()+(pos[j]&triple).bit_count()
                z=3*(pos[-j]&binary).bit_count()+(pos[-j]&triple).bit_count()
                if a+z>best:
                    best=a+z
                    pivot=j if a>=z else -j
            word=dfs(opened,value,0,binary,triple,(pivot,))
            if word is not None:return word
            return dfs(opened,value,0,binary,triple,(-pivot,))
        w=dfs((1<<n)-1,0,0,0,self.every,q)
        if w is not None:
            assert valid(self.f,w) and w&mask==pat
            self.cache.append(w)
        self.answers[q]=w
        return w

def inspect(name,f,n=N):
    solver=Judge(n,f)
    sat=solver.ask() is not None
    forced=[]
    passing=[]
    if sat:
        forced=[t for t in literals(n) if solver.ask(-t) is None]
        fixed=set(map(abs,forced))
        for t in literals(n):
            if abs(t) in fixed:continue
            pairs=threats(f,t)
            dependencies=[]
            for index,(a,b) in pairs:
                if a in forced or b in forced:continue
                if solver.ask(-a,-b) is not None:break
                dependencies.append(index)
            else:
                w=solver.ask(-t)
                assert w is not None and valid(f,w^(1<<(abs(t)-1)))
                passing.append([t,len(pairs),dependencies,key(w,n)])
    return dict(name=name,digest=digest(f),sat=sat,forced=forced,passing=passing,
                calls=solver.calls,nodes=solver.nodes,witnesses=len(solver.cache))

def audit_row(row):
    return inspect(*row,size(row[0]))
def run(group,dest,workers):
    dest.mkdir(parents=True,exist_ok=True)
    path=dest/(group+'-audit.jsonl')
    with Pool(workers) as pool,path.open('w') as out:
        for j,r in enumerate(pool.imap(audit_row,formulas(group)),1):
            write(out,r)
            if j%25==0:print('audited',j,flush=True)
if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable Python assertions.')
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--group',choices=['original','holdout','larger'],default='original')
    ap.add_argument('--out',type=Path,default=ROOT/'rerun')
    ap.add_argument('--workers',type=int,default=4)
    args=ap.parse_args()
    run(args.group,args.out,args.workers)
