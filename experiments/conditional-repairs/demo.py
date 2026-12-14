"""Self-contained proof demonstration. No checkout, compiler or third-party packages."""
from conditional import examples, next_step
from trigger import repair
from flips import find
from grids import all_keys, make, bit, true, literal_bits
from audit_masks import large,large_keys

class Simple:
    """Plain Python unit propagation and failed literal probing. No backtracking."""
    def __init__(self,f):
        self.f=f
        self.vs=sorted({abs(v) for c in f for v in c})
        self.calls=0
    def up(self,w):
        if any(-q in w for q in w):return None
        while True:
            old=len(w)
            for c in self.f:
                if not w.isdisjoint(c):continue
                rest=[v for v in c if -v not in w]
                if not rest:return None
                if len(rest)==1:w.add(rest[0])
            if len(w)==old:return w
    def call(self,a=()):
        self.calls+=1
        w=self.up(set(a))
        while w is not None:
            for i in self.vs:
                if i in w or -i in w:continue
                if self.up(w|{-i}) is None:
                    w=self.up(w|{i})
                    break
                if self.up(w|{i}) is None:
                    w=self.up(w|{-i})
                    break
            else:
                return (0 if all(not w.isdisjoint(c) for c in self.f) else 1),w
        return -1,None

def main():
    if not __debug__:raise SystemExit('Run without -O.')
    print('1. Five dials')
    for name in ('five','even_odd'):
        f=examples()[name]
        cert,stats=repair(Simple(f))
        print(name,cert)
        keys=all_keys(f,5)
        t=cert['target']
        for x in keys:
            y=x
            if not true(x,t):
                y=x^bit(t)
                for d,u in cert['rules']:
                    if not any(true(x,z) for z in d):
                        assert u and not true(x,u)
                        y^=bit(u)
                        break
            assert y in keys and true(y,t)
    print('2. Eighteen dials')
    f=make(True)
    step,info=find(Simple(f))
    t,g,m=step
    print('Set',t,'using guard',g,'and flip sets',[literal_bits(x,18) for x in m])
    print('Proof calls',info['calls'],'first complete-key probe',info['first_hit'] or 'none')
    assert (t,g,m)==(1,4,[245,195]) and not info['first_hit']
    keys=all_keys(f,18)
    kept={x for x in keys if true(x,t)}
    out={x if true(x,t) else x^m[int(true(x,g))] for x in keys}
    assert out==kept and len(keys)==92 and len(out)==60
    print('Independent audit found',len(keys),'original keys and',len(kept),'retained keys.')
    print('3. Twenty-seven dials')
    assert len(large())==81
    print('Parity reduces the exhaustive check to 4096 candidates. Keys:',len(large_keys()))
    print('Run python audit_masks.py to test 0, 1 and 2 unchanged guards.')

if __name__=='__main__':main()
