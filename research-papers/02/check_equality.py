"""Check the finite lemmas excluding equality in LockLab's 31-point template.
Python 3.10 or later. Use the files in this folder and enable assertions.
"""
from collections import defaultdict
from itertools import combinations
from check_blocks import all_feasible_cores, SHARED, MIXED
if not __debug__:
    raise RuntimeError("Assertions must be enabled.")

def chain_count(rows):
    # Each chain ends at tops[j]. The rows arrive in increasing integer order.
    # A new row can extend a chain iff it contains that chain's current top.
    tops=[]
    for row in rows:
        for j,x in enumerate(tops):
            if x&row==x:
                tops[j]=row
                break
        else:
            tops.append(row)
    return len(tops)

def offsets(x):
    return {i for i in range(16) if x>>i&1}

def main():
    feasible=all_feasible_cores()
    bad={l:{i for i,(m,b) in enumerate(SHARED) if l&m==b} for l in feasible}
    peak=[max(sum(v.issubset(E) for v in bad.values())
              for E in combinations(range(35),r)) for r in range(5)]
    assert peak==[1,3,4,6,8]
    print("Maximum shared masks with r=0..4 shared lines dropped",peak)
    rare={l:v for l,v in bad.items() if len(v)<=1}
    assert rare=={0:set(),2:{12},514:{12},6442:{18}}
    for options in ((0,2,514),(0,6442)):
        for a,b in combinations(options,2):
            assert a&b==a
            assert all(x&y==x for x in feasible[a] for y in feasible[b])
        for l in options: assert chain_count(sorted(feasible[l]))==1
    dense={6442,6186,22570,22826}
    expected={0:{0},2:{0,16384},514:{16384,16385},
              546:{16385},578:{16384,16385}}
    expected.update({l:{58184,59208} for l in dense})
    assert {l:feasible[l] for l,v in bad.items() if len(v)<=2}==expected
    S=offsets(58184)
    assert 0 not in S and {x^y for x in S for y in S}==set(range(16))
    assert S|{10}==offsets(59208)
    print("Shared masks with at most one violation",sorted(rare))
    # Split each forbidden pattern into its shared coordinate and marker pair.
    pairs=[(m>>15,b>>15) for m,b in MIXED]
    possible=[sum(1<<j for j,(m,b) in enumerate(pairs) if row&m==b)
              for row in range(1<<16)]
    direct=defaultdict(int)
    split=defaultdict(int)
    for l in sorted(expected):
        active=sum(1<<j for j,(m,b) in enumerate(MIXED) if l&m==(b&32767))
        groups=defaultdict(list)
        for row,p in enumerate(possible):
            groups[p&active].append(row)
        assert set(groups[0])==feasible[l]
        if l in rare:
            # Costs for every exact violation set, including those whose
            # contributions vanish after imposing the new signs.
            for v,rows in groups.items():
                i=v.bit_count()
                u=chain_count(rows)
                w=sum(chain_count([x for x in rows if (x&1)==j]) for j in (0,1))
                factor=2 if l==514 else 1
                cost=1 if i==0 else 2**(i-1)
                assert u<=cost and w<=factor*cost
                direct[i]=max(direct[i],u)
                split[i]=max(split[i],(w+factor-1)//factor)
        extra={v.bit_length()-1:set(rows) for v,rows in groups.items() if v.bit_count()==1}
        if l==0:
            assert extra=={4:{53504},14:{16384},22:{4096,20480},
                           52:{32768,36864,53248},54:{1024},95:{128}}
            assert min(v.bit_count() for v,ys in groups.items() if any(y&1 for y in ys))==3
            used=set()
            gaps=set()
            for rows in extra.values():
                assert chain_count(sorted(rows|{0}))==1
                for x in rows:
                    used.update(offsets(x))
                    for y in rows:
                        gaps.update(a^b for a in offsets(x) for b in offsets(y)-offsets(x))
            assert used=={7,8,10,12,14,15} and gaps=={1,2,3}
            print("Possible offsets with one deletion at zero",sorted(used))
            print("Differences between a retained bit and a later added bit",sorted(gaps))
        if l==546:
            assert extra=={40:{16384}}
        if l==514:
            assert extra=={76:{0},83:{16392},95:{16512,16513}}
            assert all(offsets(y)<={0,3,7,14} for ys in extra.values() for y in ys)
    for name,c in [('ordinary',direct),('distinguished, normalized',split)]:
        print("Max chains for i=0,1,2,3 and i>=4 ("+name+")",
              [c[i] for i in range(4)]+[max(n for i,n in c.items() if i>=4)])
    # Elementary counts of available fresh groups for the single-clause argument.
    for e,f in [(0,1),(0,2),(1,1)]:
        assert 15-e-f-f*(e+f)>=7
        assert 15-3*f-f*(f-1)//2>=8
    print("PASS")

if __name__=="__main__":
    main()
