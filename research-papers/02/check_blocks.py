"""Finite certificates for the 31-point template. Python 3.10+, standard library.
The only input is the original 155-digit table in geometric_check.py.
"""
from collections import Counter, defaultdict
from itertools import combinations, product
from math import comb
import geometric_check as g

if not __debug__:
    raise RuntimeError("Enable assertions")
LOW = (1<<15)-1
SHARED=[(m,v) for m,v in g.C if m<=LOW]
MIXED=[(m,v) for m,v in g.C if m>LOW]
assert len(SHARED)==35 and len(MIXED)==120
assert all((m&LOW).bit_count()==1 and (m>>15).bit_count()==2 for m,v in MIXED)

def all_feasible_cores():
    # Exhaust all assignments that satisfy only the 120 mixed clauses.
    hp=[[x for x in sorted(g.POINTS) if (x&normal).bit_count()%2==0]
        for normal in (5,24,29)]
    H=list(map(g.bits,hp))
    overlap=H[0]&H[1]
    assert H[0]|H[1]|H[2]==(1<<31)-1
    assert H[0]&H[2]==H[1]&H[2]==overlap and overlap.bit_count()==7
    tables=[]
    for h,points in zip(H,hp):
        local=[(m,b) for m,b in MIXED if m&h==m]
        rows=defaultdict(list)
        assert len(local)==28 and len(points)==15
        for key in range(32768):
            row=g.bits(v for i,v in enumerate(points) if key>>i&1)
            if g.agrees(row,local):
                rows[row&overlap].append(row)
        tables.append(rows)
    result=defaultdict(set)
    n=0
    for v in sorted(set.intersection(*(set(d) for d in tables))):
        for a,b,c in product(*(d[v] for d in tables)):
            r=a|b|c
            n+=1
            if g.agrees(r,MIXED):
                result[r&LOW].add(r>>15)
    assert n==38992 and len(result)==51 and sum(map(len,result.values()))==92
    assert Counter(map(len,result.values()))=={1:29,2:15,3:3,4:2,8:2}
    return result

def shared_bounds(feasible):
    # Dropping the requirements on changed shared lines can only increase
    # the number of possible shared rows.
    missing=[{i for i,(m,b) in enumerate(SHARED) if l&m==b} for l in feasible]
    result=[max(sum(v.issubset(E) for v in missing)
                for E in combinations(range(35),r)) for r in range(4)]
    assert result==[1,3,4,6] and len(feasible)<=3**4
    assert {l:s for l,s in feasible.items() if g.agrees(l,SHARED)}=={0:{0}}
    print("Shared rows:",len(feasible),"Local rows:",sum(map(len,feasible.values())))
    print("Max shared rows after dropping r=0..3 clauses:",result)

def local_bounds(feasible):
    # The 120-bit mask potential[y] marks mixed clauses whose two marker
    # positions match the forbidden pair. A bitwise AND with active below
    # gives exactly the old violation set V for the full row (l,y).
    pairs=[(m>>15,v>>15) for m,v in MIXED]
    potential=[sum(1<<i for i,(m,v) in enumerate(pairs) if y&m==v)
               for y in range(1<<16)]
    maxima=[0]*11
    for l,allowed in feasible.items():
        active=sum(1<<i for i,(m,v) in enumerate(MIXED) if l&m==(v&LOW))
        groups=defaultdict(list)
        for y,mask in enumerate(potential):
            V=mask&active
            if V.bit_count()<=10:
                groups[V].append(y)
        assert set(groups[0])==allowed
        counts=[Counter() for _ in range(11)]
        for V,ys in groups.items():
            # Rows occur in increasing numerical order. A strict subset
            # has a smaller integer mask. Retain all minimal rows.
            mins=[]
            for y in ys:
                if not any((x&y)==x for x in mins):
                    mins.append(y)
            counts[V.bit_count()][len(ys),len(mins)]+=1
        for e in range(11):
            total=0
            for i in range(e+1):
                # Top binom(e,i) weights, with zero terms if missing.
                left=comb(e,i)
                weights=sorted(((min(n,c*(1<<(e-i))),f) for (n,c),f
                                in counts[i].items()),reverse=True)
                for w,f in weights:
                    take=min(left,f)
                    total+=take*w
                    left-=take
                    if not left:
                        break
            assert total<=3**e
            maxima[e]=max(maxima[e],total)
    assert maxima==[1,3,9,27,69,165,348,682,1275,2243,3879]
    assert (1<<16)<=3**11
    print("Max local cover bounds e=0..10:",maxima)
    print("Local rows checked with fixed core:",len(feasible)*(1<<16))

def one_flip(feasible):
    j=g.LINES.index((3,13,14))
    assert j==34 and g.SIGN[j]=="2"
    key=g.bits([3,13,14])
    new=[(m,0 if m==key else b) for m,b in SHARED]
    assert {l:s for l,s in feasible.items() if g.agrees(l,new)}=={6442:{58184,59208}}
    S={i for i in range(16) if 58184>>i&1}
    assert S=={3,6,8,9,13,14,15} and 0 not in S
    assert 59208==58184+(1<<10) and {a^b for a in S for b in S}==set(range(16))
    print("Digit 35 changed from 2 to 0: shared mask 6442, marker masks 58184 and 59208")

if __name__=="__main__":
    feasible=all_feasible_cores()
    shared_bounds(feasible)
    local_bounds(feasible)
    one_flip(feasible)
    print("PASS")
