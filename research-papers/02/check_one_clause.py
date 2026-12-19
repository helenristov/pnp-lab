"""Evaluate all 43,435 signed projective lines for each of eight sign patterns
and eight possible rows on the readout points at m=1. All other coordinates
are forced to zero by the intact blocks and the remaining forcing lines.
"""
from itertools import combinations
import geometric_check as g

if not __debug__:
    raise RuntimeError("Assertions must be enabled.")

def main():
    d = 256
    readout = (16, 32, 48)
    assert readout[0] ^ readout[1] == readout[2]
    # Use point masks as keys and the true positions forbidden by each
    # reference clause as values. Every unassigned line is all negative.
    ref = {g.bits((a,b,a^b)):g.bits((a,b,a^b))
           for a,b in combinations(range(1,512),2) if b<a^b}
    assert len(ref)==511*510//6==43435
    signed = {}
    for j in range(16):
        def place(x):
            return x if x<16 else d+16*j+(x-16)
        for line,digit in zip(g.LINES,g.SIGN):
            key = g.bits(map(place,line))
            ban = g.bits(place(x) for i,x in enumerate(line) if int(digit)&(1<<i))
            assert key in ref and signed.setdefault(key,ban)==ban
    assert len(signed)==35+16*120
    ref.update(signed)
    force = {h:g.bits((h,d,d^h)) for h in range(16,d)}
    for h,line in force.items():
        assert line in ref and line not in signed
        ref[line]=g.bits([h])
    assert all(ref.values())
    def on_readout(code):
        return g.bits(p for i,p in enumerate(readout) if code>>i&1)
    key = g.bits(readout)
    assert ref[key]==key
    for digit in range(8):
        clauses = ref.copy()
        for h in readout:
            clauses[force[h]] = force[h]
        clauses[key] = on_readout(digit)
        assert all(clauses[line]==ref[line] for line in signed)
        assert all(clauses[line]==g.bits([h]) for h,line in force.items() if h not in readout)
        edits = sum(ref[line]!=ban for line,ban in clauses.items())
        assert edits == (3 if digit==7 else 4)
        accepted = []
        for x in range(8):
            row = on_readout(x)
            bad = [line for line,ban in clauses.items() if row&line==ban]
            assert bad == ([key] if x==digit else [])
            if not bad:
                accepted.append(x)
        assert len(accepted)==7
        print("Sign digit",digit,"edits",edits,"models",len(accepted))
    print("Verified 64 rows against 43,435 projective lines each.")
    print("PASS")

if __name__ == "__main__":
    main()
