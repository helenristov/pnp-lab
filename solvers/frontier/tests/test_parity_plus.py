"""Bounded projection, historical compatibility and certificate integrity."""
from copy import deepcopy
from itertools import product
from pathlib import Path
import random
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from backdoor import backdoor_tree
from check import check
from parity_plus import parity_plus, PARITY_PLUS
from pipeline import solve, DEFAULT_ORDER, ONE_CLAUSE_ORDER, PARITY_ONE
from recognizers import METHODS
from test_parity_one import encode, K4, truth_k4


def exclude(triple, bits):
    return tuple(-x if bit else x for x, bit in zip(triple, bits))


# Leave only 000 at the first vertex, then forbid every compatible pattern
# at its neighbor. Neither set of extra clauses forms a full parity block.
KILL = [exclude((1, 2, 3), t) for t in [(1,1,0), (0,1,1), (1,0,1)]]
KILL += [exclude((1, 4, 5), t) for t in [(0,0,0), (0,1,1)]]


def only(n, rows):
    a=solve(n, rows, order=(PARITY_PLUS,), probing=False, autarky=False, decompose=False)
    if a['status']!='UNKNOWN':
        check(n, rows, a)
    return a


class Multi(unittest.TestCase):
    def test_slot(self):
        self.assertEqual(tuple(PARITY_PLUS if s==PARITY_ONE else s for s in ONE_CLAUSE_ORDER),
                         DEFAULT_ORDER)
        self.assertIs(METHODS[PARITY_PLUS], parity_plus)
        self.assertEqual(len(DEFAULT_ORDER), len(ONE_CLAUSE_ORDER))

    def test_truth_tables_and_signs(self):
        rng = random.Random(327127)
        for odd in [(), (0,), (0,2)]:
            for k in (2,3,4,7,14,25):
                for _ in range(30):
                    rows = encode(K4, odd)
                    rows += [tuple(v*rng.choice([-1,1]) for v in rng.sample(range(1,7),3))
                             for _ in range(k)]
                    rng.shuffle(rows)
                    a=only(6,rows)
                    self.assertEqual(a['status'],truth_k4(rows))
                    names=[0]+[v*rng.choice([-1,1]) for v in rng.sample(range(1,31),6)]
                    relabelled=[tuple(names[abs(x)]*(1 if x>0 else -1)
                                      for x in rng.sample(c,3)) for c in rows]
                    self.assertEqual(only(30,relabelled)['status'],a['status'])

    def test_overlapping_signatures(self):
        core=encode(K4)
        for extra in [[core[0]]*40, KILL[:-1], KILL, [(1,2,4)]*3,
                      [exclude((1,2,4),b) for b in product([0,1],repeat=3) if sum(b)%2],
                      [exclude((1,2,3),b) for b in product([0,1],repeat=3) if not sum(b)%2]]:
            rows=core+extra
            self.assertEqual(only(6,rows)['status'], truth_k4(rows))
        self.assertIn('xor',only(6,rows))
        self.assertIn('xor',only(6,encode(K4,(0,))+KILL))
        self.assertEqual(only(6,core)['status'],'UNKNOWN')
        for bad in [(1,2,7),(1,1,2),(1,0,2),(1,2),(1,2,3,4),(1,True,3)]:
            self.assertIsNone(parity_plus(7,core+[(1,2,4),bad]))
        self.assertIsNone(parity_plus(6,core[1:]+[core[1]]*4))

    def test_projection_proof_and_damage(self):
        rows=encode(K4)+KILL
        a=only(6,rows)
        self.assertEqual(a['status'],'UNSAT')
        self.assertEqual(a['projection']['patterns'],8)
        for k,v in [('rank',2),('patterns',4),('clauses',KILL[:-1]),('rank',True)]:
            bad=deepcopy(a)
            bad['projection'][k]=v
            with self.assertRaises(AssertionError):
                check(6,rows,bad)
        for bad in [dict(a,xor={}),dict(a,key='000000'),dict(a,spectral={}),
                    dict(a,proof=[[]]),dict(a,projection={}),dict(a,status='SAT')]:
            with self.assertRaises(AssertionError):
                check(6,rows,bad)
        # Supplying the proof against a satisfiable formula must never work.
        with self.assertRaises(AssertionError):
            check(6,rows[:-1],a)
        guarded=[(7,)]+[(-7,)+r for r in rows]
        b=only(7,guarded)
        self.assertIn('projection',b)
        with self.assertRaises(AssertionError):
            check(7,guarded,dict(b,proof=[]))

    def test_components_and_adaptive_boundary(self):
        rows=encode(K4)+KILL
        a=backdoor_tree(6,rows,order=(PARITY_PLUS,))
        check(6,rows,a)
        self.assertIn('projection',a)
        self.assertEqual(a['stats']['leaves'],1)
        guarded=[(g,)+r for g in (7,-7) for r in rows]
        with patch.dict(METHODS,{PARITY_PLUS:unittest.mock.Mock(wraps=parity_plus)}):
            b=backdoor_tree(7,guarded,order=(PARITY_PLUS,),branch_order=[7],
                            probing=False,autarky=False)
            self.assertEqual(b['status'],'UNKNOWN')
            self.assertEqual(METHODS[PARITY_PLUS].call_count,1)
        left=rows[:-1]
        for part,status in [(rows,'UNSAT'),(left,'SAT')]:
            right=[tuple(x+6 if x>0 else x-6 for x in r) for r in part]
            a=solve(12,left+right,order=(PARITY_PLUS,))
            self.assertEqual(a['status'],status)
            check(12,left+right,a)

    def test_cap_precedes_enumeration(self):
        edges=[(i,(i+1)%64) for i in range(64)]+[(i,i+32) for i in range(32)]
        core=encode(edges)
        extras=[(-i,-i-1,-i-2) for i in range(1,97,3)]
        with patch('parity_plus._first_model',side_effect=RuntimeError('over budget')):
            self.assertIsNone(parity_plus(96,core+extras))
        # Same 33-dimensional core. Only three bits occur in these extras.
        self.assertEqual(only(96,core+[extras[0]]*500)['status'],'SAT')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    unittest.main()
