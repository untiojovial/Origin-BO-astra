"""Single transition versus many edits."""
import random, unittest
from fractions import Fraction as F
from tests import FAST
from originlab import frontier as fr, session as se
from originlab.policies import left, center
from originlab.route import fast_profile
from tests.test_provenance import random_composition


class Session(unittest.TestCase):
    def test_btree_invariants(self):
        rng = random.Random(10)
        for b in (2, 4, 8, 16):
            state = (b,) * 4
            for _ in range(150 if FAST else 600):
                n = sum(state)
                k = rng.randrange(n + 1)
                # exact expected cost of this step and the interior bound
                exp = F(sum(se.btree_insert(state, j, b)[1] for j in range(n + 1)), n + 1)
                self.assertGreaterEqual(exp, se.interior_bound(state))
                self.assertGreaterEqual(se.interior_bound(state), se.interior_bound_rate(n, len(state)))
                new, d = se.btree_insert(state, k, b)
                self.assertEqual(sum(new), n + 1)
                self.assertLessEqual(d, b)
                self.assertTrue(all(-(-b // 2) <= m <= b for m in new))
                self.assertEqual(fast_profile(state, new)[k], d)
                state = new

    def test_interior_bound_any_policy(self):
        rng = random.Random(13)
        for _ in range(300 if FAST else 2000):
            n = rng.randint(1, 30)
            old = random_composition(rng, n)
            # best possible new segmentation for every gap separately (full information)
            per_gap = []
            for k in range(n + 1):
                # full information: keep every token, put the new byte in its own
                # token; a token crossed by k is split around it (it is lost anyway)
                a, out = 0, []
                for m in old:
                    if a < k < a + m:
                        out += [k - a, 1, a + m - k]
                    elif k == a:
                        out += [1, m]
                    else:
                        out.append(m)
                    a += m
                if k == n:
                    out.append(1)
                self.assertEqual(sum(out), n + 1)
                per_gap.append(fast_profile(old, tuple(out))[k])
            self.assertEqual(F(sum(per_gap), n + 1), se.interior_bound(old))

    def test_recanonicalisation_is_subadditive(self):
        """Advice then return to canonical form costs at least the canonical D."""
        rng = random.Random(14)
        for _ in range(100 if FAST else 800):
            n = rng.randint(2, 60)
            b = rng.choice([2, 4, 8])
            pol = rng.choice([left, center])
            P, P1 = pol(n, b), pol(n + 1, b)
            opts = [random_composition(rng, n + 1, b) for _ in range(rng.randint(1, 4))] + [P1]
            canon = fast_profile(P, P1)
            for q in opts:
                via = fast_profile(P, q)
                r = se.relabel_loss(q, P1)
                for k in range(n + 1):
                    self.assertGreaterEqual(via[k] + r, canon[k])

    def test_unit_insert_has_only_interior_loss(self):
        rng = random.Random(15)
        state = (4,) * 8
        for _ in range(200):
            n = sum(state)
            k = rng.randrange(n + 1)
            new, d = se.unit_insert(state, k)
            self.assertEqual(sum(new), n + 1)
            self.assertEqual(fast_profile(state, new)[k], d)
            state = new


if __name__ == '__main__':
    unittest.main()
