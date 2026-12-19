"""Check complete projective line lists on five original examples.

All possible assignments of the occurring source variables are evaluated
in parallel. These rows are the consistent active copies with inactive bits
zero, as justified by the forcing and copy-agreement proofs.
"""
from itertools import product
from audit import signed31, verify_structure
from hand_seed import lines

if not __debug__:
    raise RuntimeError("Enable assertions.")


def main():
    signs = [tuple(s*i for i,s in enumerate(a,1))
             for a in product([1,-1],repeat=3)]
    cases = [
        ("one", [(1,-2,3)], (127,3,7)),
        ("twice", [(1,2,-3),(-3,1,-2)], (511,9,6)),
        ("mixed", [(1,2,-3),(-1,4,5),(2,4,3),(-4,6,1)], (511,14,36)),
        ("seven", signs[:-1], (511,21,1)),
        ("eight", signs, (511,24,0)),
    ]
    for name,source,(npoints,nactive,accepted) in cases:
        N,code,active,k = verify_structure(source,signed31(),4)
        assert N==npoints and len(active)==nactive
        n=max(active.values())
        assert set(active.values())==set(range(1,n+1))
        rows=1<<n
        full=(1<<rows)-1
        # Bit r of a column is the corresponding variable on assignment r.
        original={i:sum(1<<r for r in range(rows) if r>>(i-1)&1)
                  for i in range(1,n+1)}
        def clause(c,cols):
            mask=0
            for v in c:
                value=cols.get(abs(v),0)
                mask |= value if v>0 else full^value
            return mask
        src=full
        for c in source:
            src &= clause(c,original)
        encoded={p:original[x] for p,x in active.items()}
        tgt=full
        total=0
        for line in lines(N):
            signed=code.get(line,tuple(-x for x in line))
            tgt &= clause(signed,encoded)
            total+=1
        assert total==N*(N-1)//6
        assert src==tgt and src.bit_count()==accepted
        print(name,"points",N,"lines",total,"source rows",rows,"models",accepted)
    print("PASS")


if __name__=="__main__":
    main()
