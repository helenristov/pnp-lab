"""Opt-in Mixed graph backdoor, certificate integrity and pre-search budget."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import bounded_mixed as mixed
from check import check
from test_parity_one import K4, encode, truth_k4
from test_parity_plus import KILL


def cycle_with_matching(n):
    v = 2 * n // 3
    edges = [(i, (i + 1) % v) for i in range(v)]
    edges += [(i, i + v // 2) for i in range(v // 2)]
    # Repeated triples keep the projected rank small at both sizes.
    return encode(edges) + [(1, 2, 3)] * (7 * n // 4)


class BoundedMixedTests(unittest.TestCase):
    def test_checked_answers_and_budget(self):
        for extra, status in [(KILL[:-1], 'SAT'), (KILL, 'UNSAT')]:
            rows = encode(K4) + extra
            self.assertEqual(truth_k4(rows), status)
            with patch.object(mixed, 'solve_with_backdoor', wraps=mixed.solve_with_backdoor) as call:
                record = mixed.run(6, rows)
            self.assertEqual(len(set(record['basis'])), 3)
            call.assert_called_once_with(6, rows, record['basis'], max_leaves=8, order=(),
                                         decompose=False, probing=False, autarky=False)
            answer = mixed.solve(6, rows)
            self.assertEqual(answer['status'], status)
            check(6, rows, answer)
            self.assertLessEqual(answer['stats']['leaves'], 8)
            if status == 'UNSAT':
                self.assertEqual(len(answer['proof']), 2 * answer['stats']['leaves'] - 1)
                with self.assertRaises(AssertionError):
                    check(6, rows, dict(answer, proof=[[]]))

    def test_full_dimension_and_canonical_length(self):
        # Only inspect eligibility here. No large traversal is necessary.
        with patch.object(mixed, 'solve_with_backdoor') as search:
            rows = cycle_with_matching(132)
            order, bits = mixed.graph_order(132, rows)
            dimacs = f'p cnf 132 {len(rows)}\n' + ''.join('%d %d %d 0\n' % row for row in rows)
            self.assertEqual(bits, 8 * len(dimacs.encode('ascii')))
            self.assertEqual(len(order), 45)
            self.assertLess(bits ** 2, 2 ** 45)
            self.assertLessEqual(2 ** 45, bits ** 3)
            self.assertEqual(mixed.graph_order(132, rows[::-1]), (order, bits))
            self.assertEqual(mixed.solve(144, cycle_with_matching(144))['status'], 'UNKNOWN')
            search.assert_not_called()

    def test_out_of_scope_declines_before_search(self):
        core = encode(K4)
        disconnected = encode(K4 + [(i + 4, j + 4) for i, j in K4])
        with patch.object(mixed, 'solve_with_backdoor') as search:
            for n, rows in [(6, core), (7, core + KILL), (6, core + KILL + [(1, 1, 3)]),
                            (12, disconnected + KILL)]:
                self.assertIsNone(mixed.run(n, rows))
                self.assertEqual(mixed.solve(n, rows)['status'], 'UNKNOWN')
            search.assert_not_called()


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    unittest.main()
