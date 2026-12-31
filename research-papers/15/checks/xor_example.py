"""Paper 15 Section 18. A direct certificate check against an input CNF.
This standalone example is not connected to a solver or to its proof log.
"""
from itertools import product

if not __debug__:
    raise SystemExit("Run with assertions enabled")

def verify(cnf, selected_rows):
    # A certificate supplies the actual three positions and the bit for each row.
    # Variables are positive integers. A positive literal is true on 1.
    clauses = set(map(frozenset,cnf))
    odd=set()
    parity=0
    for row,bit in selected_rows:
        if type(bit) is not int or bit not in (0,1):return False
        if len(row)!=3 or len(set(row))!=3:return False
        if not all(type(x) is int and x>0 for x in row):return False
        for values in product((0,1), repeat=3):
            if sum(values)%2!=bit:
                blocker=frozenset(-x if a else x for x,a in zip(row,values))
                if blocker not in clauses:return False
        odd.symmetric_difference_update(row)
        parity ^= bit
    return not odd and parity == 1

def test():
    # Explicit clauses of four rows, independent of the verifier's generation.
    cnf=[(1,2,3),(1,-2,-3),(-1,2,-3),(-1,-2,3),
         (-1,4,5),(1,-4,5),(1,4,-5),(-1,-4,-5),
         (-2,4,6),(2,-4,6),(2,4,-6),(-2,-4,-6),
         (-3,5,6),(3,-5,6),(3,5,-6),(-3,-5,-6)]
    rows=[((1,2,3),1),((1,4,5),0),((2,4,6),0),((3,5,6),0)]
    assert verify(cnf,rows)
    assert not verify(cnf,[])
    for i in range(16):assert not verify(cnf[:i]+cnf[i+1:],rows)
    for i,(row,bit) in enumerate(rows):
        assert not verify(cnf,rows[:i]+rows[i+1:])
        assert not verify(cnf,rows[:i]+[(row,bit^1)]+rows[i+1:])
    def holds(assignment):
        return all(any(assignment[abs(v)-1]==(v>0) for v in clause) for clause in cnf)
    assert not any(holds(v) for v in product((0,1),repeat=6))
    print("Certificate accepted. Four rows sum to 0 = 1.")
    print("Rejected 16 missing blockers, 4 missing rows, 4 flipped bits and the empty certificate.")
    print("Independent check of all 64 assignments found no model.")
    print("PASS")
if __name__=='__main__':test()
