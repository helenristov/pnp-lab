"""A structural pivot rule using only the clauses, with independent replay.
After propagation, choose the dial that minimizes the largest remaining
connected component in the variable graph. Disconnected components are
tested independently. A single inconsistent one supplies a proof.
"""
import argparse
from collections import Counter
from locks12 import Checker,make
from parity_proof import read_cnf
from retry import certify

def simplify(f,units):
    """Apply the pending assumptions and close under unit propagation."""
    assigned=set()
    stack=list(units)
    while stack:
        x=stack.pop()
        if x in assigned:continue
        if -x in assigned:return None
        assigned.add(x)
        out=[]
        for c in f:
            if x in c:continue
            if -x in c:
                c=tuple(u for u in c if u!=-x)
                if not c:return None
                if len(c)==1:stack.append(c[0])
            out.append(c)
        f=out
    return f

def graph(f):
    adj={}
    for c in f:
        supp=set(map(abs,c))
        for i in supp:adj.setdefault(i,set()).update(supp-{i})
    return adj

def pieces(adj,skip=0):
    unseen=set(adj)-{skip}
    while unseen:
        first=min(unseen)
        stack=[first]
        seen={first}
        unseen.remove(first)
        while stack:
            for i in adj[stack.pop()]&unseen:
                seen.add(i)
                unseen.remove(i)
                stack.append(i)
        yield seen

def proof(n,f,t,cap):
    """List = proof. False = a satisfying counterexample exists. None = unknown."""
    work=Counter()
    def visit(g,units,d):
        work['calls']+=1
        h=simplify(g,units)
        if h is None:return [0]
        if not h:return False
        if not d:return None
        adj=graph(h)
        parts=list(pieces(adj))
        if len(parts)>1:
            unknown=False
            for part in parts:
                component=[c for c in h if abs(c[0]) in part]
                result=visit(component,(),d)
                if result:return result
                if result is None:unknown=True
            return None if unknown else False
        work['scored']+=len(adj)
        _,pivot=min((max(map(len,pieces(adj,i)),default=0),i) for i in adj)
        left=visit(h,(pivot,),d-1)
        if not left:return left
        right=visit(h,(-pivot,),d-1)
        if not right:return right
        return [pivot]+left+right
    trees=[]
    for j,c in enumerate(f,1):
        if -t in c:
            trace=visit(f,[-t]+[-a for a in c if a!=-t],cap)
            if not trace:return trace,dict(work)
            trees.append([j,trace])
    assert certify(n,f,t,trees)<=cap
    return trees,dict(work)

if __name__=='__main__':
    if not __debug__:raise SystemExit('Keep assertions enabled.')
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('file',nargs='?')
    ap.add_argument('--target',type=int,default=1)
    ap.add_argument('--cap',type=int,default=9)
    a=ap.parse_args()
    n,f=read_cnf(a.file) if a.file else make(16)[:2]
    if not 1<=abs(a.target)<=n or a.cap<0:ap.error('Invalid target or depth cap')
    out,work=proof(n,f,a.target,a.cap)
    if out is None:print('UNKNOWN')
    elif out is False:print('Unsafe turn')
    else:print('Safe turn',a.target,'| depth',certify(n,f,a.target,out),
               '| proof nodes',sum(len(tr) for _,tr in out))
    print('Discovery calls and scored variables',work)
