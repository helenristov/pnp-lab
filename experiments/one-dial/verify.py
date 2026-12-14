"""Small, independent verifier for the audit evidence. No SAT solver used.
Replay each contradiction by ordinary unit propagation and two-child splits.
Check the positive witnesses and one counterexample for each excluded turn.
"""
from pathlib import Path
from collections import Counter
import argparse
from locks import ROOT,size,formulas,read,digest

class Checker:
    def __init__(self,n,f):
        self.n,self.f=n,f
        self.occ={v:[] for i in range(1,n+1) for v in (i,-i)}
        for c in f:
            for v in c:
                a,b=(lit for lit in c if lit!=v)
                self.occ[-v].append((a,b))
        self.counts=Counter()

    def close(self,assignment,stack):
        # No bit masks or heuristic. A set of signed literals records a path.
        while stack:
            v=stack.pop()
            if v in assignment:continue
            if -v in assignment:return False
            assignment.add(v)
            for a,b in self.occ[v]:
                if -a in assignment:stack.append(b)
                elif -b in assignment:stack.append(a)
        return True

    def proof(self,given,trace):
        assert trace
        pos=0
        def node(assigned,pending):
            nonlocal pos
            assert pos<len(trace)
            v=trace[pos]
            pos+=1
            self.counts['nodes']+=1
            ok=self.close(assigned,pending)
            if v==0:
                assert not ok, 'conflict leaf without a unit contradiction'
                return 0
            assert ok and 0<abs(v)<=self.n and v not in assigned and -v not in assigned
            a=node(assigned.copy(),[v])
            b=node(assigned,[-v])
            return 1+max(a,b)
        d=node(set(),list(given))
        assert pos==len(trace),'unused proof suffix'
        self.counts['trees']+=1
        return d

    def row(self,e):
        assert e['digest']==digest(self.f)
        if 'impossible' in e:
            self.proof([],e['impossible'])
            self.counts['unsat']+=1
            return {},set()
        assert e['words']
        words=[]
        for text in e['words']:
            assert len(text)==self.n and set(text)<={'0','1'}
            w={i if ch=='1' else -i for i,ch in enumerate(text,1)}
            assert all(any(v in w for v in c) for c in self.f)
            words.append(w)
        self.counts['witnesses']+=len(words)
        fixed=set.intersection(*words)
        assert len(e['units'])==len(fixed) and {t for t,p in e['units']}==fixed
        for t,p in e['units']:self.proof([-t],p)
        self.counts['units']+=len(fixed)
        proofs=dict(e['repairs'])
        assert len(proofs)==len(e['repairs'])
        result={}
        for t,cs in self.occ.items():
            if t in fixed or -t in fixed:continue
            if t not in proofs:
                # A concrete counterexample is crucial to show that a
                # direction really fails rather than merely exceeding a cap.
                assert any(-t in w and any(-a in w and -b in w for a,b in cs) for w in words)
                self.counts['excluded']+=1
                continue
            trees=proofs[t]
            ids=[j for j,c in enumerate(self.f,1) if -t in c]
            assert [j for j,z in trees]==ids
            deps=[]
            depth=0
            for j,z in trees:
                a,b=(v for v in self.f[j-1] if v!=-t)
                depth=max(depth,self.proof([-t,-a,-b],z))
                if a not in fixed and b not in fixed:deps.append(j)
            result[t]=(len(ids),deps,depth)
            self.counts['repairs']+=1
        assert set(proofs)==set(result)
        self.counts['sat']+=1
        return result,fixed

def verify(folder=ROOT/'data',groups=('original','holdout','larger')):
    totals=Counter()
    for group in groups:
        audit=read(folder/(group+'-audit.jsonl'))
        evidence=read(folder/(group+'-evidence.jsonl'))
        discovery=read(folder/(group+'-search.jsonl'))
        for (name,f),a,e,s in zip(formulas(group),audit,evidence,discovery,strict=True):
            assert a['name']==s['name']==name==e['name']
            assert a['digest']==s['digest']==e['digest']
            checker=Checker(size(name),f)
            facts,fixed=checker.row(e)
            assert fixed==set(a['forced'])
            assert a['sat']==('impossible' not in e)
            assert {t:(k,ds) for t,k,ds,w in a['passing']}=={t:v[:2] for t,v in facts.items()}
            for t,k,ds,w in a['passing']:
                assert w in e['words'] and w[abs(t)-1]==('0' if t>0 else '1')
            if a['sat']:
                for method in ('local8','local9','global8','global9'):
                    got=dict(s[method]['proofs'])
                    assert set(got)<=fixed|set(facts)
                    if method.startswith('global'):
                        cap=int(method[-1])
                        assert {t:d for t,d in got.items() if t not in fixed}=={
                            t:d for t,(_,_,d) in facts.items() if d<=cap}
            totals.update(checker.counts)
        print('Verified',group,flush=True)
    return dict(totals)

if __name__=='__main__':
    if not __debug__:raise SystemExit('Run with Python assertions enabled.')
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--data',type=Path,default=ROOT/'data')
    args=ap.parse_args()
    print(verify(args.data))
