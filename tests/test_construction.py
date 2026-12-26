"""The constructions of pages 6 and 7 attain the frontier; checks of t = 0 and rounding."""
import unittest
from fractions import Fraction as F
from statistics import mean
from tests import FAST
import geometry, advice
from originlab import frontier as fr
from originlab.route import fast_profile

ALPHAS = [F(0), F(1, 8), F(1, 4), F(1, 3), F(1, 2), F(7, 10), F(3, 4), F(1)]


class EdgePlan(unittest.TestCase):
    def test_matches_prototype_on_dyadic_alpha(self):
        for b in (2, 4, 8, 16):
            for a in (0, 0.125, 0.25, 0.5, 0.75, 1):
                for n in range(1, 200):
                    self.assertEqual(fr.edge_plan(n, b, F(a)), geometry.edge_plan(n, b, a))

    def test_profile_within_4b(self):
        top = 160 if FAST else 600
        for b in (2, 3, 4, 8):
            for a in ALPHAS:
                for n in range(1, top):
                    d = fast_profile(fr.edge_plan(n, b, a), fr.edge_plan(n + 1, b, a))
                    ideal = [max(F(0), (1 - a) * n / 2 - k, k - (1 + a) * n / 2) for k in range(n + 1)]
                    self.assertLessEqual(max(abs(x - y) for x, y in zip(d, ideal)), 4 * b)

    def test_exact_cost_when_h_is_constant(self):
        """If h(n+1) = h(n): D(k) = b*ceil((h-k)/b) left, 0 centre, symmetric right."""
        b = 4
        for a in ALPHAS:
            for n in range(1, 200):
                x, y = fr.edge_plan(n, b, a), fr.edge_plan(n + 1, b, a)
                h = b * x.count(b) // 2
                hn = b * y.count(b) // 2
                d = fast_profile(x, y)
                if hn == h:
                    want = [b * -(-(h - k) // b) if k < h else (b * -(-(k - (n - h)) // b) if k > n - h else 0)
                            for k in range(n + 1)]
                    self.assertEqual(d, want)
                else:
                    self.assertEqual(hn, h + b)
                    self.assertTrue(all(v > 0 for v in d))      # t = 0 exception
                    self.assertTrue(all(v - (b * -(-(h - k) // b) if k < h else 0) - (b * -(-(k - (n - h)) // b) if k > n - h else 0) <= 2 * b for k, v in enumerate(d)))

    def test_t0_exception_general(self):
        """D(k) = 0 for some k forces T(n+1) = T(n) + 1; with rate < 1 that fails infinitely often."""
        b = 8
        for a in [F(0), F(1, 4), F(1, 2)]:
            jumps = 0
            for n in range(1, 400):
                x, y = fr.edge_plan(n, b, a), fr.edge_plan(n + 1, b, a)
                d = fast_profile(x, y)
                if min(d) == 0:
                    self.assertEqual(len(y), len(x) + 1)
                if len(y) <= len(x):
                    self.assertGreater(min(d), 0)
                    jumps += 1
            self.assertGreater(jumps, 10)

    def test_limits(self):
        b, n = 8, 4096
        for a in (F(0), F(1, 4), F(1, 2)):
            d = fast_profile(fr.edge_plan(n, b, a), fr.edge_plan(n + 1, b, a))
            self.assertAlmostEqual(mean(d) / n, float((1 - a) ** 2 / 4), delta=4 * b / n)
            self.assertAlmostEqual(max(d) / n, float((1 - a) / 2), delta=4 * b / n)
        self.assertEqual(fr.asymptotic(8, F(1, 8)),
                         dict(alpha=0, mean=F(1, 4), worst=F(1, 2), quantile=F(19, 40), tail=F(3, 5)))


class Quantizer(unittest.TestCase):
    def test_page7_table(self):
        want = {1: (0.250915, 0.5), 2: (0.125885, 0.25), 4: (0.063370, 0.125), 8: (0.032112, 0.0625)}
        n, b = 4096, 8
        for M, (avg, worst) in want.items():
            x, opts = fr.quantizer(n, b, M)
            self.assertEqual((x, opts), advice.quantizer(n, b, M))
            d = [min(c) for c in zip(*(fast_profile(x, q) for q in opts))]
            self.assertAlmostEqual(mean(d) / n, avg, places=6)
            self.assertAlmostEqual(max(d) / n, worst, places=6)

    def test_general_s(self):
        """With s single bytes the M-option frontier is (1 - a)^2 / (4M): attained up to O(b/n)."""
        b = 4
        for M in (1, 2, 4):
            for s_frac in (F(0), F(1, 4), F(1, 2)):
                m = 2 * b * M * (64 if FAST else 256)
                s = int(m * s_frac / (1 - s_frac))
                n = m + s
                x, opts = fr.quantizer_general(n, b, M, s)
                self.assertEqual(fr.singles(x), s)
                d = [min(c) for c in zip(*(fast_profile(x, q) for q in opts))]
                a = F(s, n)
                self.assertGreaterEqual(F(sum(d), n + 1), fr.mean_bound(n, s, M))
                self.assertAlmostEqual(mean(d) / n, float((1 - a) ** 2 / (4 * M)), delta=2 * b / n + 1e-9)
                self.assertGreaterEqual(max(d), fr.worst_bound(n, s, M))
                self.assertLessEqual(max(d) / n, float((1 - a) / (2 * M)) + 2 * b / n)


if __name__ == '__main__':
    unittest.main()
