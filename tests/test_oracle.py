"""Page 8: interval oracle against brute force, and the weighted bound below it."""
import random, unittest
from fractions import Fraction as F
from tests import FAST
from originlab import frontier as fr, oracle as orc
from originlab.policies import compositions
from originlab.route import fast_profile
from tests.test_provenance import random_composition


def random_law(rng, n):
    w = [F(rng.randint(0, 6)) for _ in range(n + 1)]
    if not any(w):
        w[rng.randrange(n + 1)] = F(1)
    t = sum(w)
    return [x / t for x in w]


class Oracle(unittest.TestCase):
    def test_brute_force(self):
        rng = random.Random(8)
        for _ in range(40 if FAST else 200):
            n = rng.randint(1, 7)
            old = random_composition(rng, n)
            p = random_law(rng, n)
            parts = rng.choice([(1, 2, 4, 8), (1, 2, 3), tuple(range(1, n + 2))])
            allq = compositions(n + 1, tuple(sorted(parts)))
            exp = lambda q: sum(pk * d for pk, d in zip(p, fast_profile(old, q)))
            got, q = orc.best_new(old, p, parts)
            self.assertEqual(got, min(map(exp, allq)))
            self.assertEqual(got, exp(q))
            T = rng.choice(sorted({len(x) for x in allq}))
            got_t, q_t = orc.best_new(old, p, parts, tokens=T)
            self.assertEqual(len(q_t), T)
            self.assertEqual(got_t, min(exp(x) for x in allq if len(x) == T))

    def test_weighted_bound_below_oracle(self):
        rng = random.Random(12)
        for _ in range(60 if FAST else 400):
            n = rng.randint(1, 30)
            old = random_composition(rng, n, rng.choice([2, 4, None]))
            p = random_law(rng, n)
            cdf, acc = [], F(0)
            for x in p:
                acc += x
                cdf.append(acc)
            best, _ = orc.best_new(old, p, tuple(range(1, n + 2)))
            self.assertLessEqual(fr.weighted_bound(old, cdf), best)
            self.assertLessEqual(fr.weighted_bound_s(n, fr.singles(old), cdf), fr.weighted_bound(old, cdf))

    def test_uniform_weighted_matches_page4(self):
        """With K uniform and s = 0 the weighted bound equals floor((n+1)^2/4)/(n+1)."""
        for n in range(1, 60):
            cdf = [F(i + 1, n + 1) for i in range(n + 1)]
            self.assertEqual(fr.weighted_bound_s(n, 0, cdf), F((n + 1) ** 2 // 4, n + 1))


    def test_uniform_weighted_equals_page4_for_every_s(self):
        """Page 8 bound (drop the s largest weights) equals the page 4 mean bound."""
        for n in range(1, 40 if FAST else 90):
            cdf = [F(i + 1, n + 1) for i in range(n + 1)]
            for s in range(n + 1):
                self.assertEqual(fr.weighted_bound_s(n, s, cdf), fr.mean_bound(n, s))


class Rounding(unittest.TestCase):
    def test_float_edge_plan_differs_for_non_dyadic_alpha(self):
        """geometry.edge_plan uses floats: alpha = 0.3, b = 2, n = 360 floors one block lower."""
        import geometry
        self.assertNotEqual(geometry.edge_plan(360, 2, 0.3), fr.edge_plan(360, 2, F(3, 10)))
        self.assertEqual(fr.edge_plan(360, 2, F(3, 10)).count(2), 2 * 63)
        for a in (0, 0.125, 0.25, 0.5, 0.75, 1):          # the pilot uses dyadic alphas only
            for n in range(1, 600):
                self.assertEqual(geometry.edge_plan(n, 8, a), fr.edge_plan(n, 8, F(a)))


if __name__ == '__main__':
    unittest.main()
