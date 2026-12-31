"""Regression and adversarial checks for Frontier's two one-sided methods."""
import sys
import unittest
from itertools import product, permutations
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from backdoor import backdoor_tree
from check import check
from pipeline import DEFAULT_ORDER, LEGACY_ORDER, NINE_ORDER, ONE_CLAUSE_ORDER, PARITY_ONE, PARITY_PLUS, solve
from recognizers import MAJORITY, METHODS, SPECTRAL, majority_vote, spectral_refutation
from spectral_check import strict_upper

# Each of two supports covers all eight sign patterns.
BLOCK = [(a, 2*b, c*d) for d in (3, 4) for a, b, c in product((-1, 1), repeat=3)]


def determinant(a):
    """Small independent oracle using the signed permutation expansion."""
    total = 0
    for p in permutations(range(len(a))):
        term = 1
        for i, j in enumerate(p):
            term *= (-1 if sum(u > j for u in p[:i]) % 2 else 1) * a[i][j]
        total += term
    return total


class Recognition(unittest.TestCase):
    def test_order(self):
        self.assertEqual(NINE_ORDER, LEGACY_ORDER + (MAJORITY, SPECTRAL))
        self.assertEqual(tuple(x for x in DEFAULT_ORDER if x != PARITY_PLUS), NINE_ORDER)
        self.assertEqual(DEFAULT_ORDER.count(PARITY_PLUS), 1)
        self.assertEqual(ONE_CLAUSE_ORDER.count(PARITY_ONE), 1)
        self.assertNotIn(PARITY_ONE, DEFAULT_ORDER)
        self.assertNotIn(MAJORITY, LEGACY_ORDER)
        self.assertNotIn(SPECTRAL, LEGACY_ORDER)
        self.assertEqual(solve(4, BLOCK, order=())['status'], 'UNKNOWN')

    def test_vote(self):
        rows = [(1, 2, 3), (-1, 2, -3)]
        # Ties on 1 and 3 and the absent variable 4 are all false.
        a = solve(4, rows, probing=False, autarky=False, order=(MAJORITY,))
        self.assertEqual(a['key'], '0100')
        check(4, rows, a)
        self.assertEqual(majority_vote(4, rows + rows[:1])[1][1], True)
        with self.assertRaises(AssertionError):
            check(4, rows, dict(a, key='0001'))

    def test_vote_declines_on_both_outcomes(self):
        # Every sign ties. 000 misses the first clause, yet 001 works.
        rows = [(1, 2, 3), (-1, -2, -3)]
        check(3, rows, dict(status='SAT', key='001'))
        for formula in (rows, BLOCK):
            self.assertIsNone(majority_vote(4, formula))
            self.assertEqual(solve(4, formula, order=(MAJORITY,))['status'], 'UNKNOWN')

    def test_multiple_components_and_fixed_values(self):
        rows = [(1,), (2, 3, 4), (-2, 3, -4), (5, 6, 7), (5, -6, -7)]
        answer = solve(7, rows, autarky=False, probing=False, order=(MAJORITY,))
        self.assertEqual(answer['methods'], [MAJORITY, MAJORITY])
        check(7, rows, answer)

    def test_pairs_and_multiplicity(self):
        for rows, count, bias in [(BLOCK, 64, 0), (BLOCK * 2, 256, 0),
                                  (BLOCK + [(1, 2, 3)], 72, 24)]:
            result = solve(4, rows, order=(SPECTRAL,))
            cert = result['spectral']
            self.assertEqual((cert['pairs'], cert['imbalance_sum']), (count, bias))
            check(4, [tuple(reversed(c)) for c in rows[::-1]], result)
            self.assertEqual(result['proof'], [])
        # Single support, identical third variables, shorter rows and tautologies.
        rows = BLOCK[:8] + [(1, 1, 4), (-1, 1, 4), (-1, 2), (1, 2, 3, 4)]
        self.assertIsNone(spectral_refutation(4, rows))
        self.assertIsNone(spectral_refutation(4, [(1, 2, 3), (1, 2, 4)]))

    def test_original_triples_only(self):
        rows = [(5,), (-5, 1, 2, 3), (6, -6, 3)] + BLOCK
        # Ignore non-triples for this certificate. Unused names do not change r.
        ans = solve(12, rows, order=(SPECTRAL,), autarky=False, probing=False)
        self.assertEqual(ans['spectral']['pairs'], 64)
        check(12, rows, ans)
        lifted = [(5,)] + [(-5,) + c for c in BLOCK]
        self.assertEqual(solve(5, lifted, order=(SPECTRAL,))['status'], 'UNKNOWN')

    def test_tree_root_and_branches(self):
        ans = backdoor_tree(4, BLOCK, order=(SPECTRAL,))
        self.assertEqual(ans['stats']['nodes'], 1)
        self.assertIn('spectral', ans)
        check(4, BLOCK, ans)
        with patch.dict(METHODS, {SPECTRAL: unittest.mock.Mock(return_value=None)}):
            ans = backdoor_tree(4, BLOCK, order=(SPECTRAL,))
            self.assertGreater(ans['stats']['nodes'], 1)
            self.assertEqual(METHODS[SPECTRAL].call_count, 1)
            self.assertNotIn('spectral', ans)
            check(4, BLOCK, ans)

    def test_malformed_or_mixed_certificates(self):
        rows = BLOCK + [(1, 2, 3)]
        ans = solve(4, rows, order=(SPECTRAL,))
        cert = ans['spectral']
        check(4, rows, ans)
        for delta in (dict(version=True), dict(version=2), dict(extra=0),
                      dict(pairs=71), dict(imbalance_sum=23), dict(u256=1),
                      dict(v256=0), dict(v256=0.5), dict(u256=4096, v256=2048)):
            with self.assertRaises(AssertionError, msg=str(delta)):
                check(4, rows, dict(ans, spectral=dict(cert, **delta)))
        for delta in (dict(status='SAT', key='1111'), dict(proof=[[]]),
                      dict(xor={}), dict(key='1111'), dict(spectral={})):
            with self.assertRaises(AssertionError, msg=str(delta)):
                check(4, rows, dict(ans, **delta))
        with self.assertRaises(AssertionError):
            check(4, BLOCK, ans)

    def test_default_on_pinned_inputs(self):
        from families import random_3sat
        from measure import read_dimacs, ROOT
        for name in ('equal.cnf', 'free.cnf'):
            n, rows = read_dimacs(ROOT / 'experiments' / 'concealed' / 'examples' / name)
            self.assertEqual(solve(n, rows, order=LEGACY_ORDER)['status'], 'UNKNOWN')
            ans = solve(n, rows)
            self.assertEqual(ans['status'], 'SAT')
            self.assertIn(MAJORITY, ans.get('methods', []))
            check(n, rows, ans)
        n, rows = random_3sat(64, 80.0, 64400000)
        self.assertEqual(solve(n, rows, order=LEGACY_ORDER)['status'], 'UNKNOWN')
        ans = solve(n, rows)
        self.assertEqual(ans['method'], SPECTRAL)
        check(n, rows, ans)

    def test_integer_eigenvalue_boundary(self):
        matrix = [[0, 2], [2, 0]]
        self.assertFalse(strict_upper(matrix, 512))
        self.assertTrue(strict_upper(matrix, 513))
        for x, y, z in product(range(-2, 3), repeat=3):
            a = [[0, x, y], [x, 0, z], [y, z, 0]]
            for b in (1, 256, 512, 513, 768, 1024, 1025):
                shifted = [[b*(i == j) - 256*a[i][j] for j in range(3)] for i in range(3)]
                oracle = all(determinant([r[:k] for r in shifted[:k]]) > 0 for k in (1, 2, 3))
                self.assertEqual(strict_upper(a, b), oracle)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Tests require assertions')
    unittest.main()
