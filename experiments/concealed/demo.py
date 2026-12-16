"""Replay one stored proof and optionally write its input as standard DIMACS."""
from run import *
from audit import verify,proofs
from residual import source,lift,hide
from coloring import rainbow
import argparse
def demo(key,out=None):
    if key.startswith('residual-'):
        _,label,k=key.split('-');k=int(k)
        assert key in ('residual-three-12','residual-three-27','residual-plane-9','residual-cycle-27')
        n=81*k
        f,_=hide(n,lift(k,source(k,label=='cycle')),77700+k)
    else:
        task=next(t for t in tasks() if name(t)==key)
        n,f,_=sample(*task)
    log=proofs(HOME/'results'/'proofs'/(key+'.json.gz'))
    with tempfile.TemporaryDirectory() as td:
        ex=build(td)
        result,count,sizes=verify(n,f,log,ex/'check',True)
        print(n,'dials,',len(f),'clauses. Checked',result)
        if sizes:print(len(sizes),'groups of sizes',sizes)
        if count is not None:print('Exact number of keys',count)
        if key.startswith('residual-'):
            ans,d,tests,hit,w=rainbow(n,f,np.array(log['mapping'],np.int32))
            print('Coloring search',ans,'after',tests,'candidates with',hit,'valid colorings.')
        elif count:
            print('Every assignment of group bits works. Negative IDs in the map reverse a bit.')
        if out:
            with Path(out).open('x') as s:
                s.write(f'p cnf {n} {len(f)}\n')
                for a,b,c in f:s.write(f'{a} {b} {c} 0\n')
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions.')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('example',nargs='?',default='dense-1-20261215-free')
    p.add_argument('--dimacs')
    a=p.parse_args()
    demo(a.example,a.dimacs)
