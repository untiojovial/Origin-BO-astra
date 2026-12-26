"""Attempts to break the incompatibility lemma and the frontier (pages 4, 5, 7)."""
import random, unittest
from fractions import Fraction as F
from itertools import combinations, product
from tests import FAST
from originlab import frontier as fr, provenance as pv
from originlab.policies import compositions
from originlab.route import fast_profile
from tests.test_provenance import random_composition, related


def check_pair(test, old, new):
    d = fast_profile(old, new)
    u = fr.u_coordinate(old)
    n, s = sum(old), fr.singles(old)
    for i in range(n + 1):
        for j in range(i, n + 1):
            test.assertGreaterEqual(d[i] + d[j], u[j] - u[i], (old, new, i, j))
    srt = sorted(d)
    for r in range(max(d) + 1):
        test.assertLessEqual(sum(x <= r for x in d), fr.count_bound(n, s, r), (old, new, r))
    test.assertGreaterEqual(F(sum(d), n + 1), fr.mean_bound(n, s))
    test.assertGreaterEqual(max(d), fr.worst_bound(n, s))
    for q in (F(1, 2), F(9, 10), F(95, 100)):
        quant = srt[next(i for i in range(n + 1) if F(i + 1, n + 1) >= q)]
        test.assertGreaterEqual(quant, fr.quantile_bound(n, s, q))
    return d


class Lemma(unittest.TestCase):
    def test_exhaustive(self):
        top = 6 if FAST else 8
        for n in range(1, top + 1):
            for old in compositions(n, tuple(range(1, n + 1))):
                for new in compositions(n + 1, tuple(range(1, n + 2))):
                    check_pair(self, old, new)

    def test_random_large(self):
        rng = random.Random(4)
        for _ in range(60 if FAST else 400):
            n = rng.randint(10, 80 if FAST else 300)
            old = random_composition(rng, n, rng.choice([2, 3, 4, 8, 16]))
            new = old
            for _ in range(rng.randint(1, 3)):          # several local moves
                new = related(rng, new) if sum(new) == n else new
            if sum(new) != n + 1:
                new = related(rng, old)
            check_pair(self, old, new)

    def test_closed_form(self):
        for n in range(0, 80):
            for s in range(0, n + 1):
                self.assertEqual(fr.mean_bound(n, s), fr.mean_bound_closed(n, s))
                self.assertEqual(fr.worst_bound(n, s), -(-(n - s) // 2))

    def test_run_inside_text(self):
        """Lemma restricted to the bytes of a run inside fixed text."""
        rng = random.Random(11)
        for _ in range(150 if FAST else 1200):
            L, n, R = rng.randint(0, 6), rng.randint(1, 20), rng.randint(0, 6)
            total = L + n + R
            old = random_composition(rng, total, rng.choice([2, 3, 5, None]))
            new = related(rng, old)
            region = (L, L + n)
            # Only gaps inside the run give the same edited text.
            d = [pv.loss(old, new, L + k, region) for k in range(n + 1)]
            # u counts run bytes whose token has length >= 2 (the token may leave the run).
            grouped, pos = [], 0
            for m in old:
                grouped.extend([m >= 2] * m)
                pos += m
            u = [0]
            for p in range(L, L + n):
                u.append(u[-1] + grouped[p])
            for i in range(n + 1):
                for j in range(i, n + 1):
                    self.assertGreaterEqual(d[i] + d[j], u[j] - u[i])

    def test_advice_counts(self):
        """With M options, #{k : D*(k) <= r} <= s + M(2r + 1) (page 7)."""
        rng = random.Random(5)
        top = 6 if FAST else 7
        for n in range(1, top + 1):
            olds = compositions(n, tuple(range(1, n + 1)))
            news = compositions(n + 1, tuple(range(1, n + 2)))
            for old in rng.sample(olds, min(len(olds), 12)):
                s = fr.singles(old)
                for M in (2, 3):
                    if len(news) < M:
                        continue
                    for opts in (rng.sample(news, M) for _ in range(20)):
                        d = [min(c) for c in zip(*(fast_profile(old, q) for q in opts))]
                        for r in range(max(d) + 1):
                            self.assertLessEqual(sum(x <= r for x in d), fr.count_bound(n, s, r, M))
                        self.assertGreaterEqual(F(sum(d), n + 1), fr.mean_bound(n, s, M))


class Tightness(unittest.TestCase):
    def test_bound_is_attained_for_small_n(self):
        """Observed, not proved: for n <= 8 the exhaustive minimum of sum_k D(k) exceeds
        (n + 1) * mean_bound by at most 5 bytes (table in results/new/theory/tightness.json)."""
        top = 6 if FAST else 7
        for n in range(1, top + 1):
            best = {}
            for old in compositions(n, tuple(range(1, n + 1))):
                s = fr.singles(old)
                for new in compositions(n + 1, tuple(range(1, n + 2))):
                    v = F(sum(fast_profile(old, new)), n + 1)
                    if s not in best or v < best[s]:
                        best[s] = v
            for s, v in best.items():
                self.assertGreaterEqual(v, fr.mean_bound(n, s))
                self.assertLessEqual((v - fr.mean_bound(n, s)) * (n + 1), 5)


if __name__ == '__main__':
    unittest.main()


class BlockInsertion(unittest.TestCase):
    """Inserting L identical bytes: only tokens longer than L are incompatible."""

    def test_generalised_lemma(self):
        from originlab.route import block_profile
        rng = random.Random(21)
        top = 6 if FAST else 7
        for L in (1, 2, 3, 4):
            for n in range(1, top + 1):
                for old in compositions(n, tuple(range(1, n + 1))):
                    news = compositions(n + L, tuple(range(1, n + L + 1)))
                    for new in (news if len(news) < 80 else rng.sample(news, 80)):
                        d = block_profile(old, new, L)
                        self.assertEqual(d, [pv.block_loss(old, new, k, L) for k in range(n + 1)])
                        long_ = [0]
                        for m in old:
                            for _ in range(m):
                                long_.append(long_[-1] + (m > L))
                        for i in range(n + 1):
                            for j in range(i, n + 1):
                                self.assertGreaterEqual(d[i] + d[j], long_[j] - long_[i])

    def test_aligned_soft_tab_is_free(self):
        """4-space tokens and 4-space insertions at multiples of 4 lose nothing."""
        from originlab.route import block_profile
        from originlab.policies import left, center
        for w in range(4, 64, 4):
            for pol in (left, center):
                d = block_profile(pol(w, 4), pol(w + 4, 4), 4)
                self.assertTrue(all(d[k] == 0 for k in range(0, w + 1, 4)))
            d8 = block_profile(left(w, 8), left(w + 4, 8), 4)
            if w >= 8:
                self.assertTrue(any(d8[k] > 0 for k in range(0, w + 1, 4)))
