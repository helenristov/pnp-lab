"""A reproducible cover bound of 2**q for q edited mixed lines in one group.
Requires check_blocks.py and geometric_check.py. Use Python 3.10+ with assertions.
For q>=16 use the trivial bound of 2**16 singleton rows.
"""
from collections import Counter, defaultdict
from itertools import product
from math import comb
from check_blocks import LOW, MIXED, all_feasible_cores
if not __debug__:
    raise RuntimeError("Enable assertions.")

def bits(v):
    while v:
        b=v&-v
        yield b
        v-=b

def chains(rows):
    # Greedy chain partition. Every subset of a chain is meet-closed.
    ends=[]
    for y in rows:
        for j,x in enumerate(ends):
            if x&y==x:
                ends[j]=y
                break
        else:
            ends.append(y)
    return len(ends)

def minimal_count(rows):
    # A proper subset has a smaller numeric mask. Input must be sorted.
    minimal=[]
    for y in rows:
        if not any(x&y==x for x in minimal):
            minimal.append(y)
    return len(minimal)

def covered(groups, weights, q, stats):
    target=1<<q
    def visit(W, E, r):
        stats["nodes"]+=1
        # E = edits already selected, r = remaining budget.
        # W[S] sums the original chain counts of all feasible buckets V
        # with residual set V minus E equal to S. Any bucket hitting a
        # previously excluded position, or needing >r more edits, is gone.
        bins=[[] for _ in range(r+1)]
        for v,w in W.items():
            bins[v.bit_count()].append(w)
        # A completion can contain at most binom(r,i) distinct i-subsets.
        ub=sum(sum(sorted(a,reverse=True)[:comb(r,i)]) for i,a in enumerate(bins))
        if ub<=target:
            stats["weight"]+=1
            return
        if len(W)==1:
            assert 0 in W
            # No further deletions can enlarge the allowed rows. Repartition
            # the whole family as chains, ignoring all replacement signs.
            rows=sorted(y for V,ys in groups.items() if V&E==V for y in ys)
            if chains(rows)<=target:
                stats["chains"]+=1
                return
            # Check every binary restriction on E. Each is either automatic
            # or forbids one assignment to the two marker bits. The allowed
            # family in each case is a 2-CNF, covered by its minimal rows.
            options=[]
            for b in bits(E):
                pair=MIXED[b.bit_length()-1][0]>>15
                assert pair.bit_count()==2
                options.append([(pair,v) for v in (-1,0,*bits(pair),pair)])
            for restrictions in product(*options):
                good=[y for y in rows if all(y&m!=v for m,v in restrictions)]
                # Remaining r new constraints can always be split in two each.
                assert minimal_count(good)<=1<<E.bit_count()
                stats["restrictions"]+=1
            stats["exact"]+=1
            return
        # Choose any surviving position. Favor high weight on small sets.
        score=Counter()
        for v,w in W.items():
            if v.bit_count()<r:
                for b in bits(v):
                    score[b]+=w
        b=score.most_common(1)[0][0] if score else next(bits(max(W)))
        assert b&E==0 and r>0
        exclude={v:w for v,w in W.items() if not v&b}
        include=Counter({v:w for v,w in exclude.items() if v.bit_count()<r})
        for v,w in W.items():
            if v&b:
                include[v^b]+=w
        visit(include,E|b,r-1)
        visit(exclude,E,r)
    visit({v:w for v,w in weights.items() if v.bit_count()<=q},0,q)

def main():
    feasible=all_feasible_cores()
    assert len(feasible)==51
    potential=[sum(1<<i for i,(m,v) in enumerate(MIXED) if y&(m>>15)==v>>15)
               for y in range(1<<16)]
    stats=[Counter() for _ in range(16)]
    horn=0
    for l in sorted(feasible):
        base=sorted(feasible[l])
        assert minimal_count(base)==1
        if not any(l&m==v for m,v in MIXED):
            # No active positive pair in the original signing. The old
            # constraints still present are Horn. Split on each changed pair.
            horn+=1
            continue
        active=sum(1<<i for i,(m,v) in enumerate(MIXED) if l&m==(v&LOW))
        groups=defaultdict(list)
        for y,p in enumerate(potential):
            V=p&active
            if V.bit_count()<=15:
                groups[V].append(y)
        assert groups[0]==base
        weights={v:chains(rows) for v,rows in groups.items()}
        for q in range(1,16):
            covered(groups, weights, q, stats[q])
    print("Original Horn masks",horn,"Other masks",len(feasible)-horn)
    print("q nodes weight chains exact restrictions")
    for q in range(1,16):
        s=stats[q]
        assert s["nodes"]==2*(s["weight"]+s["chains"]+s["exact"])-(len(feasible)-horn)
        print(q, *(s[k] for k in "nodes weight chains exact restrictions".split()))
    assert horn==8 and len(feasible)-horn==43
    assert sum(s["exact"] for s in stats)==24
    assert sum(s["restrictions"] for s in stats)==980
    print("PASS")
if __name__=="__main__":
    main()
