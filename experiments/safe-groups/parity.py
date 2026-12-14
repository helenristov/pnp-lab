"""Defer a whole visible parity subsystem only when every boundary setting extends.

Detection is syntactic. Missing even one pattern may hide a parity equation.
If the projection is restrictive or contradictory, leave the input intact.
"""
from collections import defaultdict
from dataclasses import dataclass
from itertools import product
from safe_groups import variables, verify, validate


def extract(f):
    # A clause is false on exactly one bit pattern (the signs of its literals).
    patterns = defaultdict(set)
    labels = []
    for c in f:
        if len(c)!=3:
            labels.append(None)
            continue
        ordered = sorted(c,key=abs)
        support = tuple(map(abs,ordered))
        word = tuple(int(v<0) for v in ordered)
        label = support,1-(sum(word)%2)
        patterns[label].add(word)
        labels.append(label)
    # Four different forbidden words of one parity comprise its entire class.
    found = {key for key,words in patterns.items() if len(words)==4}
    drop = [c for c,key in zip(f,labels) if key in found]
    keep = [c for c,key in zip(f,labels) if key not in found]
    return sorted(found),drop,keep


@dataclass
class Projection:
    private: tuple[int,...]
    outside: tuple[int,...]
    basis: dict[int,tuple[int,int]]
    removed: list[tuple[int,...]]
    rest: list[tuple[int,...]]
    equations: int

    def lift(self, bits):
        out = dict(bits)
        for i in self.private:
            out[i] = 0
        # Rows pivot on the highest remaining private bit. Free bits use 0.
        word = sum((int(out.get(i,0)) << (i-1)) for i in self.outside)
        for v,(mask,rhs) in sorted(self.basis.items()):
            out[v] = rhs ^ ((word & mask).bit_count() & 1)
            word |= out[v] << (v-1)
        if not verify(self.removed,out):
            raise AssertionError("Parity reconstruction failed")
        return out


def project(n,f):
    """Return a certificate of unrestricted projection or the identity step."""
    validate(n,f)
    eq,drop,keep = extract(f)
    remaining = variables(keep)
    private = variables(drop) - remaining
    outside = variables(drop) & remaining
    private_mask = sum(1<<(v-1) for v in private)
    rows = {}
    for support,bit in eq:
        mask = sum(1<<(v-1) for v in support)
        while mask & private_mask:
            pivot = (mask & private_mask).bit_length()
            if pivot not in rows:
                rows[pivot] = (mask,bit)
                break
            other,target = rows[pivot]
            mask,bit = mask ^ other,bit ^ target
        else:
            if mask or bit:  # residual equation on outside variables or 0 = 1
                return Projection((),(),{},[],list(f),len(eq))
    return Projection(tuple(sorted(private)),tuple(sorted(outside)),rows,drop,keep,len(eq))
