"""Independent DPLL audit for small inputs. Never used by the detector."""
from collections import Counter
from itertools import combinations

def exact(n,rows):
    # One bit mask per column indexes satisfying cubes. A variable free in any
    # such cube is neither fixed nor tied to any other variable.
    free=set()
    columns=[0]*(n+1)
    cubes=count=0
    def visit(f,assignment):
        nonlocal cubes,count
        while f:
            unit=min(f,key=len)
            if len(unit)==0:
                return
            if len(unit)>1:
                freq=Counter(abs(x) for c in f for x in c)
                v=max(freq,key=freq.get)
                for l in (v,-v):
                    visit([(l,)]+f,assignment.copy())
                return
            l=unit[0]
            assignment[abs(l)]=l>0
            f=[tuple(t for t in c if t!=-l) if -l in c else c for c in f if l not in c]
        for i in range(1,n+1):
            if i not in assignment:
                free.add(i)
            elif assignment[i]:
                columns[i]|=1<<cubes
        count+=1<<(n-len(assignment))
        cubes+=1
    visit(list(rows),{})
    fixed=set()
    pairs=set()
    if count:
        mask=(1<<cubes)-1
        vals={}
        for i in range(1,n+1):
            if i in free:continue
            if columns[i] in (0,mask):
                fixed.add(i if columns[i] else -i)
            else:
                vals[i]=columns[i]
        for i,j in combinations(vals,2):
            if vals[i]^vals[j] in (0,mask):
                pairs.add((i,j if vals[i]==vals[j] else -j))
    return count,fixed,pairs

def pairset(groups):
    pairs=set()
    for group in groups:
        for i,j in combinations(sorted(group,key=abs),2):
            pairs.add((abs(i),j if i>0 else -j))
    return pairs

def audit(n,f,answer,ground):
    count,fixed,pairs=ground
    if answer['status']=='SAT':
        key=answer['key']
        assert count and len(key)==n
        assert all(any((key[abs(x)-1]=='1')==(x>0) for x in c) for c in f)
    if answer['status']=='UNSAT':
        assert not count
    # If the exact formula has solutions, check each predicted fixed bit and
    # every claimed signed relationship. A solver may also link two constants.
    if count:
        assert set(answer['fixed']) <= fixed
        gp=pairset(answer['groups'])
        assert len(gp)==answer['pairs']
        for i,j in gp-pairs:
            assert (i in fixed and j in fixed) or (-i in fixed and -j in fixed)
        return len(gp & pairs)
    return 0
