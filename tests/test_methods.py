"""Small constructed cases and independent exhaustive checks."""
import unittest
from collections import deque
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'src'))
import audit_math as a


def queue(xs, k, deferred):
    """Literal queue simulation, independent of prefix formulas."""
    pending = deque()
    passed = failed = paid = 0
    for used, x in enumerate(xs, 1):
        if x:
            pending.append(x)
        else:
            failed += 1
        while pending and (not deferred or passed+len(pending) >= k):
            paid += 1
            flagged = pending.popleft() == 2
            passed += int(not flagged)
            failed += int(flagged)
            if passed >= k or failed > len(xs)-k:
                break
        if passed >= k or failed > len(xs)-k:
            return passed >= k, used, paid
    raise AssertionError('Unresolved terminal state')


class Checks(unittest.TestCase):
    def test_schedules(self):
        for xs in product((0, 1, 2), repeat=8):
            for k in range(1, 9):
                actual = a.costs(xs, k)
                complete = xs.count(1) >= k
                self.assertEqual(actual['full'], (8, 8))
                self.assertEqual(actual['gate'], (8, 8-xs.count(0)))
                for label in ('stop_both', 'defer'):
                    verdict, used, paid = queue(xs, k, label == 'defer')
                    self.assertEqual(verdict, complete)
                    self.assertEqual(actual[label], (used, paid))
                t = actual['stop_both'][0]
                self.assertEqual(actual['paired'], (t, t))
                self.assertEqual(actual['batch'], (8, paid))

    def test_prefixes(self):
        for n in range(1, 9):
            for f in range(n+1):
                for t in range(n+1):
                    for prefix in product((0, 1), repeat=t):
                        final = {Q(f-sum(prefix)-sum(end), n)
                                 for end in product((0, 1), repeat=n-t)}
                        lo, hi, sign = a.sign_interval(n, f, prefix)
                        self.assertEqual((min(final), max(final)), (lo, hi))
                        signs = {'history' if d>0 else 'answer' if d<0 else 'tie' for d in final}
                        self.assertEqual(sign, next(iter(signs)) if len(signs)==1 else 'unresolved')

    def test_boundaries(self):
        self.assertIsNone(a.sign_interval(0, 0, []))
        self.assertEqual(a.sign_interval(1, 1, [1]), (0, 0, 'tie'))
        self.assertEqual(a.sign_interval(2, 0, [1])[-1], 'answer')
        self.assertEqual(a.sign_interval(2, 2, [0])[-1], 'history')
        self.assertEqual(a.sign_interval(2, 1, [0])[-1], 'unresolved')
        with self.assertRaises(ValueError):
            a.sign_interval(2, 1, [3])
        with self.assertRaises(ValueError):
            a.costs([0, 1], 3)

    def test_invariance(self):
        users = (b'u', b'v', b'w')
        x, y = b' a\r\n', b'\xc2\xa0b '
        A, D, F, C = a.judge_inputs(users, (b'1', b'2'), (b'3', b'4'), x, y)
        for row in (A, D, F, C):
            self.assertEqual(row[::2], users)
        self.assertEqual(A[:-1], D[:-1])
        self.assertEqual(C[:-1], F[:-1])
        self.assertNotEqual(A[:-1], F[:-1])
        self.assertIs(A[-1], F[-1])
        self.assertIs(C[-1], D[-1])
        with self.assertRaises(ValueError):
            a.judge_inputs(users, (b'1', b'2'), (b'3', b'4'), 'text', y)

    def test_duplicates(self):
        rows = [(i, 0, 0, 0, 0) for i in range(8)]
        with self.assertRaises(ValueError):
            a.paired(rows[1:]+[rows[-1]])
        with self.assertRaises(ValueError):
            a.paired(rows[1:])

    def test_matched(self):
        rows = [(i, 0, 0, 0, 0) for i in range(8)]
        self.assertIsNone(a.paired(rows)['persistence'])
        rows[:3] = [(0, 0, 1, 0, 1), (1, 1, 0, 0, 0), (2, 0, 0, 1, 1)]
        self.assertEqual(a.paired(rows), dict(gains=1, losses=1, risk=2,
                                               kept=1, shift=0, persistence=Q(1, 2)))

    def test_import(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'counts.csv'
            header = 'group,names,scripts,T_per_name,B_per_name\n'
            path.write_text(header+'a,1,8,3,0\n')
            self.assertEqual(a.read_panel(path), [3])
            self.assertEqual(sum(r['subsets'] for r in a.panel([3])[1]), 8)
            for bad in ('a,1,8,3,1', 'a,1,8,3,0\na,1,8,3,0', 'a,1,7,2,0', 'a,1,8,9,0'):
                path.write_text(header+bad+'\n')
                with self.assertRaises(ValueError):
                    a.read_panel(path)
