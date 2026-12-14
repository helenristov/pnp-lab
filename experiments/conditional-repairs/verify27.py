"""Verify a supplied certificate from clauses alone. No key or solution list required."""
from itertools import product
from audit_masks import large
from demo import Simple

GUARDS=(1,21,24)
TARGET=18
TABLE={
    '000':(11,12,17,18),
    '001':(11,12,17,18),
    '010':(11,12,17,18,19,20,22,23),
    '011':(11,12,17,18,19,20,22,23),
    '100':(2,3,4,6,7,8,11,12,17,18,22,23,25,26),
    '101':(10,12,13,14,17,18),
    '110':(10,12,16,18),
    '111':(14,15,17,18,22,23,25,26),
}

def verify(f,target,guards,table):
    k=Simple(f)
    assert len(set(guards))==len(guards) and abs(target) not in guards
    assert set(table)=={''.join(t) for t in product('01',repeat=len(guards))}
    for pattern,changes in sorted(table.items()):
        assert len(set(changes))==len(changes) and set(changes)<=set(k.vs)
        assert set(changes).isdisjoint(guards) and abs(target) in changes
        given={-target}|{g if b=='1' else -g for g,b in zip(guards,pattern,strict=True)}
        for clause in f:
            if not any(abs(u) in changes for u in clause):continue
            # For the output clause to fail, each flipped literal must have been
            # true on input. Each untouched literal must have been false there.
            would_fail=given|{u if abs(u) in changes else -u for u in clause}
            if any(-u in would_fail for u in would_fail):continue
            pivot,_=k.call(would_fail)
            assert pivot==-1,(pattern,changes,clause,'failure not excluded')
    return k.calls

if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions.')
    total=verify(large(),TARGET,GUARDS,TABLE)
    assert total==188
    print('All eight rows passed. Contradictions from bounded propagation:',total)
    wrong=dict(TABLE)
    wrong['000']=(18,)
    try:verify(large(),TARGET,GUARDS,wrong)
    except AssertionError:print('Negative control passed. A damaged certificate was rejected.')
    else:raise AssertionError('Bad certificate accepted')
