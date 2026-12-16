"""Generate the featured seven-bit map from the input alone. No known key is read."""
from instances import *
from algebra import *
from reduce import assess
import subprocess as sp, sys, os
from tempfile import TemporaryDirectory

def run(out):
    seed,n,f=next(z for z in instances() if z[0]==17012809)
    raw=dimacs(n,f);q=(len(raw)*8).bit_length()-1
    with TemporaryDirectory() as td:
        exe=Path(td)/"frontier"
        sp.run([os.getenv('CXX','c++'),'-std=c++17','-O3',str(HOME/'frontier.cpp'),'-o',str(exe)],check=True)
        status,nodes,L,*cc=sp.check_output([str(exe)],input=f"{q}\n".encode()+raw).decode().split()
    assert status=='COVER' and len(cc)==int(L)
    leaves,stats=assess(f,cc)
    assert len(leaves)==1
    cube=leaves[0];unknown=[i for i,v in enumerate(cube,1) if v=='*']
    x=vector(cube.replace('*','0'))
    # Compute expressions symbolically without evaluating any complete key.
    expr=[];simple={};residual=[]
    for j,(c,(a,b)) in enumerate(zip(f,rows(f)),1):
        constant=((a&x).bit_count()&1)^b
        keep=[i for i in unknown if bit(i)&a]
        expr.append(dict(row=j,offset=constant,dials=keep))
        if len(keep)==1:simple.setdefault(keep[0],(j,constant))
        if all(abs(v) in unknown or bool(bit(v)&x)!=(v>0) for v in c):
            residual.append([v for v in c if abs(v) in unknown])
    assert sorted(simple)==unknown
    info=dict(seed=seed,n=n,m=len(f),digest=digest(n,f),nodes=int(nodes),
        q=q,partial=cc,propagated=cube,free=unknown,readouts=simple,
        residual=residual,exception_map=expr)
    (out/'map.json').write_text(json.dumps(info,indent=1)+'\n')
    print("Visited",nodes,"nodes. Partial cubes",L,"survivors",len(leaves))
    print("x_i = e_row XOR offset. Table i -> (row,offset)",simple)
    print("Residual",residual)
    # Only now evaluate the candidates and check every original clause.
    valid_count=0
    for h in range(1<<len(unknown)):
        k=x|sum(bit(v) for j,v in enumerate(unknown) if h>>j&1)
        e=exceptions(f,k)
        assert all(int(bool(bit(v)&k))==((e>>(j-1)&1)^b) for v,(j,b) in simple.items())
        assert all((e>>(a['row']-1)&1)==(a['offset']^(sum(bool(bit(v)&k) for v in a['dials'])&1)) for a in expr)
        assert valid(f,k)==valid(residual,k)
        if valid(f,k):valid_count+=1
    print("Verified keys",valid_count)
    return info
if __name__=='__main__':run(Path(sys.argv[1]) if len(sys.argv)>1 else DATA)
