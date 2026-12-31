"""Regression checks for the graph parity plus one clause recognizer."""
from copy import deepcopy
from itertools import combinations, product
from pathlib import Path
import random
import sys
import unittest
from unittest.mock import patch


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from backdoor import backdoor_tree
from check import check
from cnf import normalize
from pipeline import DEFAULT_ORDER, LEGACY_ORDER, NINE_ORDER, ONE_CLAUSE_ORDER, PARITY_PLUS, solve
from recognizers import METHODS, PARITY_ONE, parity_one


K4 = list(combinations(range(4), 2))


def encode(edges, odd_vertices=()):
    """Build the four forbidden assignments per vertex independently."""
    rows = []
    for u in sorted({x for edge in edges for x in edge}):
        incident = [i for i, edge in enumerate(edges, 1) if u in edge]
        assert len(incident) == 3
        for bits in product((0, 1), repeat=3):
            if sum(bits) % 2 != int(u in odd_vertices):
                rows.append(tuple(-i if b else i for i, b in zip(incident, bits)))
    return rows


def truth_k4(rows):
    """Use all 64 assignments, without graph or parity reasoning."""
    for bits in product((False, True), repeat=6):
        if all(any(bits[abs(x)-1] == (x > 0) for x in c) for c in rows):
            return 'SAT'
    return 'UNSAT'


class ParityOneTests(unittest.TestCase):
    def only(self, n, rows, expected):
        ans = solve(n, rows, order=(PARITY_ONE,))
        self.assertEqual(ans['status'], expected)
        if expected == 'SAT':
            self.assertIn(PARITY_ONE, ans['methods'])
        else:
            self.assertEqual(ans['method'], PARITY_ONE)
            self.assertIn('xor', ans)
        check(n, rows, ans)
        return ans

    def test_registration(self):
        self.assertIs(METHODS[PARITY_ONE], parity_one)
        self.assertEqual(ONE_CLAUSE_ORDER.count(PARITY_ONE), 1)
        self.assertNotIn(PARITY_ONE, LEGACY_ORDER)

    def test_default_and_adaptive_scope(self):
        self.assertNotIn(PARITY_ONE, NINE_ORDER)
        self.assertLess(ONE_CLAUSE_ORDER.index(PARITY_ONE), ONE_CLAUSE_ORDER.index('bounded elimination'))
        rows = encode(K4, (0,)) + [(1, 2, 4)]
        root = backdoor_tree(6, rows, order=ONE_CLAUSE_ORDER)
        self.assertEqual(root['stats']['leaf_methods'], {PARITY_ONE: 1})
        self.assertIn('xor', root)
        check(6, rows, root)
        current = backdoor_tree(6, rows)
        self.assertEqual(current['stats']['leaf_methods'], {PARITY_PLUS: 1})
        self.assertEqual(root['xor'], current['xor'])
        check(6, rows, current)
        # A redundant guard splits the problem into two parity-plus-one
        # children. Their XOR answers cannot be turned into path clauses.
        guarded = [(g,) + row for g in (7, -7) for row in rows]
        # Suppress elimination only on the guarded parent so the test
        # exercises child handling even on a small, otherwise easy graph.
        eliminate = METHODS['bounded elimination']

        def triples_only(n, clauses):
            if all(len(c) == 3 for c in clauses):
                return eliminate(n, clauses)
            return None

        with patch.dict(METHODS, {PARITY_ONE: unittest.mock.Mock(wraps=parity_one),
                                  'bounded elimination': triples_only}):
            out = backdoor_tree(7, guarded, order=(PARITY_ONE, 'bounded elimination'),
                                branch_order=[7], probing=False, autarky=False)
            self.assertEqual(METHODS[PARITY_ONE].call_count, 1)
        self.assertEqual(out['stats']['leaves'], 2)
        self.assertNotIn('xor', out)
        check(7, guarded, out)

    def test_every_signed_extra_on_k4(self):
        # Includes a new triple, a duplicated row, and an additional pattern
        # on an existing triple. In the last two cases the group has five rows.
        for charges in [(0, 2), (1,)]:
            core = encode(K4, charges)
            for triple in combinations(range(1, 7), 3):
                for signs in product((1, -1), repeat=3):
                    extra = tuple(x*s for x, s in zip(triple, signs))
                    rows = [extra] + core
                    with self.subTest(charges=charges, extra=extra):
                        self.only(6, rows, truth_k4(rows))

    def test_scrambled_sparse_names_and_signs(self):
        rng = random.Random(1217)
        for charges in [(), (2,)]:
            for extra in [(1, 2, 4), (-1, 2, 3)]:
                rows = encode(K4, charges) + [extra]
                labels = [0] + [x*rng.choice((-1, 1)) for x in rng.sample(range(1, 51), 6)]
                image = [tuple(labels[abs(x)] * (1 if x > 0 else -1)
                               for x in rng.sample(c, 3)) for c in rows]
                rng.shuffle(image)
                self.only(52, image, truth_k4(rows))

    def test_count_sign_patterns_and_incidence(self):
        core = encode(K4)
        extra = (1, 2, 4)
        for rows in [
            core, core + [extra, extra], core + [(1, 2, 7)], core + [(1, 2)],
            core + [(1, 1, 2)], core + [(1, -1, 2)], core + [(1, 2, 3, 4)],
            # A repeated pattern cannot stand in for the missing fourth one.
            core[1:] + [core[1], extra], core[1:] + [core[1], core[2]],
            core[1:] + [(1, 2, 3), extra],
            # The first block is valid on its own but uses the wrong edge.
            [tuple(6 if x == 3 else -6 if x == -3 else x for x in c)
             for c in core[:4]] + core[4:] + [extra],
        ]:
            with self.subTest(rows=rows):
                self.assertIsNone(parity_one(7, normalize(7, rows)))

    def test_graph_boundaries(self):
        # Joining two subdivided K4s creates a cubic graph with one bridge.
        half = K4[1:] + [(0, 4), (1, 4)]
        bridge = half + [(u+5, v+5) for u, v in half] + [(4, 9)]
        disconnected = K4 + [(u+4, v+4) for u, v in K4]
        parallel = [(0, 1), (0, 1), (2, 3), (2, 3), (0, 2), (1, 3)]
        for edges, extra in [(bridge, (1, 2, 4)), (disconnected, (1, 2, 7)),
                             (parallel, (1, 3, 5))]:
            for charges in [(), (0,)]:
                # A mixed clause can connect otherwise separate parity cores.
                rows = encode(edges, charges) + [extra]
                with self.subTest(edges=edges, charges=charges):
                    self.assertIsNone(parity_one(len(edges), rows))

    def test_preprocessing_and_components(self):
        for charges, expected in [((), 'SAT'), ((0,), 'UNSAT')]:
            block = encode(K4, charges) + [(1, 2, 4)]
            # UNSAT sources in the simplified formula must still be justified
            # with respect to the original input, including the guard.
            self.only(7, [(7,)] + [(-7,) + row for row in block], expected)
        left = encode(K4) + [(1, 2, 4)]
        right = [tuple(x+6 if x > 0 else x-6 for x in row) for row in left]
        ans = self.only(12, left + right, 'SAT')
        self.assertEqual(ans['methods'], [PARITY_ONE, PARITY_ONE])

    def test_damage_is_rejected(self):
        sat = encode(K4) + [(1, 2, 4)]
        answer = self.only(6, sat, 'SAT')
        with self.assertRaises(AssertionError):
            check(6, sat, dict(answer, key='000000'))
        unsat = encode(K4, (0,)) + [(1, 2, 4)]
        answer = self.only(6, unsat, 'UNSAT')
        damaged = deepcopy(answer)
        damaged['xor']['equations'][0]['rhs'] ^= 1
        with self.assertRaises(AssertionError):
            check(6, unsat, damaged)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Tests require assertions')
    unittest.main()
