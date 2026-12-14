"""Run the clause-only search on a bundled example. Never reads labels or keys."""
import argparse
from locks import formulas,size,literals,threats
from search import Probe
from verify import Checker
from collections import Counter

def first(n,formula,mode='global',cap=9,order='few'):
    p=Probe(n,formula,mode)
    orderlist=literals(n)
    if order=='few':
        k=Counter(v for c in formula for v in c)
        orderlist.sort(key=lambda v:k[-v])
    for t in orderlist:
        pr=p.check(t,cap,True)
        if pr is not None:return t,p.hits,pr
    return None,p.hits,None

def display(name,mode,cap,order,target):
    form=next((f for i,f in formulas('all') if i==name),None)
    if form is None:raise SystemExit('No such case name')
    n=size(name)
    if target is None:
        t,events,trees=first(n,form,mode,cap,order)
    else:
        if not 1<=abs(target)<=n:raise SystemExit('Target out of range.')
        t=target
        p=Probe(n,form,mode)
        trees=p.check(t,cap,True)
        events=p.hits
    print('Case',name,'| depth cap',cap,'| pivot pool',mode)
    print('Branches satisfying all clauses during this run',events)
    if trees is None:
        print('UNKNOWN. No proof within the cap for this search.')
        return
    checker=Checker(n,form)
    bad=threats(form,t)
    assert [j for j,z in trees]==[j for j,pair in bad]
    for (j,tree),(_,pair) in zip(trees,bad):
        depth=checker.proof([-t,-pair[0],-pair[1]],tree)
        assert depth<=cap
        print('Clause',j,form[j-1],'| implied pair',pair,'| depth',depth,'| nodes',len(tree))
    print('Verified. Set dial',abs(t),'to',int(t>0),'on any working key.')
    print('The proof guarantees preservation only. The target might already be forced.')

if __name__=='__main__':
    if not __debug__:raise SystemExit('Keep Python assertions enabled.')
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('name',nargs='?',default='prior-001')
    ap.add_argument('--mode',choices=['global','local'],default='global')
    ap.add_argument('--cap',type=int,default=9)
    ap.add_argument('--order',choices=['id','few'],default='few')
    ap.add_argument('--target',type=int,help='Test just one signed literal.')
    a=ap.parse_args()
    if a.cap<0:raise SystemExit('Choose a nonnegative cap.')
    display(a.name,a.mode,a.cap,a.order,a.target)
