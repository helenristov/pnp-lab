"""Independent finite check of the 155 printed digits in Note 03.
Only Python 3.10+ and its standard library are needed.
"""
from itertools import combinations, product
if not __debug__:
    raise RuntimeError("Enable assertions.")

SIGN = ("3517331136524356477412473574573411264613721645264412"
        "3331752121447177163155422544116577747265163517311716"
        "313243712577222673654133112477341772167241373312341")
POINTS = set(range(1,32))
LINES = [c for c in combinations(sorted(POINTS), 3) if c[0]^c[1]^c[2]==0]
assert len(LINES)==len(SIGN)==155 and set(SIGN)==set("1234567")
# A clause is false precisely when its true coordinates coincide with the
# negatively signed positions. Represent the three-point scope and that
# forbidden pattern by two bit masks in the same 31-bit coordinate system.
def bits(xs):
    return sum(1<<(x-1) for x in xs)
C = [(bits(c), bits(x for j,x in enumerate(c) if int(d)&(1<<j)))
     for c,d in zip(LINES,SIGN)]

def agrees(row, clauses):
    return all((row & mask)!=ban for mask,ban in clauses)

def main():
    # Binary projective hyperplanes with normals 5, 24 and 5 XOR 24.
    hp = [[x for x in sorted(POINTS) if (x&a).bit_count()%2==0]
          for a in (5,24,29)]
    H = list(map(bits,hp))
    core = H[0]&H[1]
    assert core==H[0]&H[2]==H[1]&H[2]
    assert core.bit_count()==7 and all(len(p)==15 for p in hp)
    assert H[0]|H[1]|H[2]==bits(POINTS)
    tables = []
    for p,h in zip(hp,H):
        inside = [(m,b) for m,b in C if (m&h)==m]
        assert len(inside)==35
        rows = {}
        for val in range(1<<15):
            row = bits(v for j,v in enumerate(p) if val&(1<<j))
            if agrees(row,inside):
                rows.setdefault(row&core,[]).append(row)
        tables.append(rows)
    outside = [(m,b) for m,b in C if all((m&h)!=m for h in H)]
    assert len(outside)==64
    counts = [sum(map(len,t.values())) for t in tables]
    common = set.intersection(*(set(t) for t in tables))
    candidates = [a|b|c for u in sorted(common)
                  for a,b,c in product(*(t[u] for t in tables))]
    hits = [r for r in candidates if agrees(r,outside)]
    assert counts==[278,157,276] and len(common)==12
    assert len(set(candidates))==len(candidates)==920
    assert hits==[0] and agrees(0,C)
    print("Local rows",counts)
    print("Common restrictions",len(common))
    print("Combined rows",len(candidates))
    print("Remaining lines",len(outside))
    print("Surviving masks",hits)

if __name__=="__main__":
    main()
