"""Finite census of unions of codimension-three faces, fixed small cubes only.

Normalizing one face to the first three coordinates set to zero preserves
the possible sizes, period dimensions and incidence connectivity. The
number of anchored sets of each kind is not the total number of formulas.
"""
from collections import Counter
from itertools import combinations


def census(n):
    assert n in (6, 7, 8)
    points = range(1 << n)
    faces = {}
    for triple in combinations(range(n), 3):
        mask = sum(1 << i for i in triple)
        group = {}
        for x in points:
            key = x & mask
            group[key] = group.get(key, 0) | (1 << x)
        assert len(group) == 8
        for face in group.values():
            faces[face] = mask
    base = sum(1 << x for x in points if x & 7 == 0)
    assert faces[base] == 7
    # Add each face optionally. All partial unions lie inside the final union.
    limit = 5 * 2**(n-4) + (3 if n == 8 else 0)
    masks = {base}
    for f in faces:
        masks.update([d | f for d in masks if (d | f).bit_count() <= limit])
    counts = Counter()
    for d in masks:
        # All faces contained in the union can be included simultaneously.
        supports = {s for f, s in faces.items() if f & d == f}
        reached = 7
        for _ in range(n):
            old = reached
            for s in supports:
                if reached & s:
                    reached |= s
            if reached == old:
                break
        if reached != (1 << n)-1:
            continue
        # The model set spans by size. The forbidden set has the same
        # periods, all drawn from itself since it contains the origin.
        missing = {x for x in points if (d >> x) & 1}
        periods = [v for v in missing if all((x ^ v) in missing for x in missing)]
        order = len(periods)
        assert order and (order & (order-1)) == 0
        counts[len(points)-len(missing), n-(order.bit_length()-1)] += 1
    lower, upper = 11 * 2**(n-4), 3 * 2**(n-2)
    predicted = {(lower+h, n) for h in (1, 2, 3)}
    predicted.update([(lower, 4), (upper, 2), (upper+1, n)])
    if n in (6, 7):
        predicted.add((lower, n))
    if n == 8:
        # Record the separate check immediately below the main table.
        predicted.add((173, 8))
    assert set(counts) == predicted, counts
    high = sum(k for (m, b), k in counts.items() if m >= lower)
    assert high == {6: 8037, 7: 13515, 8: 18729}[n]
    print("Unions at or above the model threshold =", sum(d.bit_count() <= 5*2**(n-4) for d in masks),
          "connected in that range =", high, flush=True)
    print("n =", n, "faces =", len(faces), "anchored unions =", len(masks),
          "connected =", sum(counts.values()), flush=True)
    for (size, b), multiplicity in sorted(counts.items()):
        print("M =", size, "b =", b, "anchored sets =", multiplicity, flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O or -OO.")
    for dimension in (6, 7, 8):
        census(dimension)
    print("PASS")
