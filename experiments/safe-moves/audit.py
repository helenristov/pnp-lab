"""Small independent exhaustive checks including the whole ternary truth-table space."""
import itertools,random,copy
from engine import *
from verify import finish,changed,canon,live
from cnf import satisfies,read
from diagnose import verify


def test(exe,ex):
    gen=random.Random(1717)
    problems=[]
    for mask in range(256):
        f=[tuple(-(j+1) if (v>>j)&1 else j+1 for j in range(3)) for v in range(8) if (mask>>v)&1]
        problems.append((3,f))
    for i in range(750):
        n=gen.randint(3,8)
        f=[tuple(x*gen.choice((1,-1)) for x in gen.sample(range(1,n+1),3 if i%2 else gen.randint(1,3)))
           for _ in range(gen.randint(0,6*n))]
        if i%117==0:f.append(())
        problems.append((n,f))
    def project(g,n,ids):
        return {tuple(b[i] for i in ids) for vals in itertools.product((0,1),repeat=n)
                for b in [[0]+list(vals)] if satisfies(g,b)}
    checked=0
    for (n,f),rec in zip(problems,generate(exe,problems,4),strict=True):
        a=finish(n,f,rec,True,True)
        sat=bool(project(f,n,[]))
        assert a['answer']==('SAT' if sat else 'UNSAT')
        g=canon(f)
        for x,y,*_ in rec['steps']:
            h=sorted({d for c in g if (d:=changed(c,x,y,n+1)) is not None})
            ids=[i for i in range(1,n+1) if i!=x]
            assert project(g,n,ids)==project(h,n,ids)
            checked+=1
            g=h
    errors=0
    for name in ['sat','unsat','lock128']:
        n,f=read(ex/(name+'.cnf'))
        t=json.loads((ex/(name+'.json')).read_text())
        if name=='lock128':t['tree'][0]=0
        else:
            a=next(a for a in t['steps'] if a[2] and a[-1])
            a[-1].append(0)
        try:verify(n,f,t) if name=='lock128' else finish(n,f,t)
        except (AssertionError,StopIteration):errors+=1
    assert errors==3
    print(len(problems),'truth checks,',checked,'exact projections,',errors,'corruptions rejected',flush=True)
    return checked


if __name__=='__main__':
    import tempfile
    if not __debug__:raise SystemExit('enable assertions')
    with tempfile.TemporaryDirectory() as d:test(compile_tool(Path(d)/'rewrite'),ROOT/'examples')
