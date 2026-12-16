"""Full signed formula check. Aliases are saved Note 21 outputs, never solver inputs."""
from data import ROOT,weave,unpack,pack,regular
from solve import read
from cube import discover,check,template,covers
from pathlib import Path
import sys
import numpy as np
from construct import base,hide,digest

# Same construction as Note 21.

def lift(n,src):
    regular(n,src)
    f=np.empty((n*2160,3),dtype=np.int32)
    v=base()['equal']
    f[:n*1080].reshape(n,1080,3)[:]=v[None,:,:]+81*np.arange(n,dtype=np.int32)[:,None,None]*np.sign(v)[None,:,:]
    k=np.arange(81,dtype=np.int32)
    rule=np.array([np.stack([k,(k+j)%81,(k+2*j)%81],axis=1) for j in range(10)],np.int32)+1
    a=f[n*1080:].reshape(len(src),10,81,3)
    a[:]=81*np.array(src,np.int32)[:,None,None,:]+rule[None,:,:,:]
    a[:,5:]*=-1
    return f

def run(dest):
    n,F=read(ROOT/'old/weave-32.nae')
    c=discover(n,F)
    assert c and check(n,F,c)
    s=template(c);assert s.count('*')==960 and covers(F,s)
    (dest/'free-960.txt').write_text(s+'\n')
    pack(dest/'cube-32.json.gz',c)
    key=s.replace('*','0')
    # Recreate the original signed formula. The generator permutation is not used.
    raw,_=hide(81*n,lift(n,weave(32,2102032)),2101032)
    assert digest(raw)=='62981e5ed0b5f8ed02e503e17e6407343c79c3241c8f85d678641dd03d460eb7'
    d=unpack(ROOT/'old/aliases.json.gz')
    g=np.array(d['mapping'],np.int32)
    g*=np.array(d['orientation'],np.int32)[np.abs(g)]
    assert len(g)==81*n+1 and g[0]==0 and np.all(np.bincount(np.abs(g))[1:]==81)
    vals=np.array([0]+[0 if v=='*' else 2*int(v)-1 for v in s],np.int32)
    assign=np.array([0]+[2*int(v)-1 for v in key],np.int32)
    full=assign[np.abs(g)]*np.sign(g)
    (dest/'expanded.txt').write_text(''.join('1' if i==1 else '0' for i in full[1:])+'\n')
    quotient=set();taut=0;fixed=0
    for j in range(0,len(raw),100000):
        a=raw[j:j+100000]
        assert (full[np.abs(a)]==np.sign(a)).any(axis=1).all()
        t=g[np.abs(a)]*np.sign(a)
        x,y,z=t.T
        auto=(x==-y)|(y==-z)|(x==-z)
        forced=(vals[np.abs(t)]==np.sign(t)).any(axis=1)
        assert (auto|forced).all()
        taut+=int(auto.sum());fixed+=int((~auto&forced).sum())
        quotient.update(map(tuple,np.unique(np.sort(t[~auto],axis=1),axis=0).tolist()))
    assert quotient=={tuple(sorted(sgn*(i+1) for i in t)) for t in F for sgn in [-1,1]}
    assert len(quotient)==2*len(F)
    lines=[f'Original SHA-256  {digest(raw)}',f'{len(raw)} clauses on {81*n} signed dials',
          f'{taut} tautologies after alias substitution',f'{fixed} other clauses have a fixed true literal',
          f'{len(quotient)} distinct projected signed clauses, exactly two per group rule',
          'All 960 group coordinates vary independently. The concrete expanded key also passed every clause.',
          'The larger product certificate survives the same projection.']
    (dest/'lift.txt').write_text('\n'.join(lines)+'\n')
    print(*lines,sep='\n')
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    run(Path(sys.argv[1]))

