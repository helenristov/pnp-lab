"""Direct truth tables for the endpoint examples in the research note."""
from itertools import product
from math import comb

if not __debug__:
    raise RuntimeError("Run with assertions enabled.")

for n in range(8, 13):
    low = high = 0
    for row in product((False, True), repeat=n):
        g,u,v,*leaves = row
        left = all(g or u or p for p in leaves[:2])
        right = all(g or v or p for p in leaves[2:])
        low += left and right
        others = (v,*leaves)
        enforced = all(g or u or p for p in others) and (g or u or not v)
        high += enforced and (g or others[0] or others[1])
    t = 2**(n-5)
    assert low == 21*t + 5 and high == 22*t
    print(n, "variables:", low, "and", high)
disjoint = sum(all(any(row[i:i+3]) for i in (0,3,6))
               for row in product((False, True), repeat=9))
assert disjoint == 343
print("Disjoint triples:",disjoint)
families = 9 * 8 * 7 * comb(6,2) * 2**9
assert families * 6 == 34560 * 672
print("Fixed-face lower-endpoint unions:",families * 6 // 672)
print("PASS")
