import random, unittest
from tests import FAST
import geometry
from originlab import provenance as pv
from originlab.route import fast_profile


def random_composition(rng, n, maxpart=None):
    out, left = [], n
    while left:
        x = rng.randint(1, min(left, maxpart or left))
        out.append(x)
        left -= x
    return tuple(out)


def related(rng, old):
    """A new segmentation close to old: insert a unit or grow a token somewhere."""
    i = rng.randrange(len(old) + 1)
    if rng.random() < 0.5 or i == len(old):
        return old[:i] + (1,) + old[i:]
    return old[:i] + (old[i] + 1,) + old[i + 1:]


class ThreeImplementations(unittest.TestCase):
    def test_random_agreement(self):
        rng = random.Random(20261226)
        trials = 300 if FAST else 3000
        for _ in range(trials):
            n = rng.randint(1, 40 if FAST else 120)
            old = random_composition(rng, n, rng.choice([2, 4, 8, None]))
            new = related(rng, old) if rng.random() < 0.7 else random_composition(rng, n + 1)
            slow = pv.profile(old, new)
            self.assertEqual(slow, fast_profile(old, new))
            self.assertEqual(slow, list(geometry.rewards(old, new)))
            self.assertEqual(slow, [geometry.brute(old, new, k) for k in range(n + 1)])

    def test_page3_table(self):
        P = (4, 4)
        table = {(4, 4, 1): [8, 8, 4, 4, 0], (4, 1, 4): [4, 4, 0, 4, 4], (1, 4, 4): [0, 4, 4, 8, 8]}
        for Q, row in table.items():
            self.assertEqual([pv.loss(P, Q, k) for k in (0, 2, 4, 6, 8)], row)

    def test_touching_and_interior(self):
        # Token [2, 5) of old (2, 3, 3). Gap 2 touches its start, gap 5 its end, 3 and 4 are inside.
        old = (2, 3, 3)
        same = (2, 3, 1, 3)            # keeps [2,5) unshifted, then a unit
        shifted = (2, 1, 3, 3)         # unit at 2, then [3,6) = shifted image of [2,5)
        for k in (3, 4):               # interior: always lost, whatever Q is
            for Q in (same, shifted):
                self.assertIn('interior', pv.breakdown(old, Q, k))
                self.assertGreaterEqual(pv.breakdown(old, Q, k)['interior'], 3)
        self.assertNotIn('touch', pv.breakdown(old, shifted, 2))   # start touches k: shifted image exists
        self.assertEqual(pv.breakdown(old, same, 2).get('touch'), 3)  # unshifted image cannot serve k = 2
        self.assertNotIn('touch', pv.breakdown(old, same, 5))      # end touches k: unshifted image exists
        self.assertEqual(pv.breakdown(old, shifted, 5).get('touch'), 3)

    def test_breakdown_sums_to_loss(self):
        rng = random.Random(7)
        for _ in range(200 if FAST else 1500):
            n = rng.randint(1, 30)
            old = random_composition(rng, n)
            new = related(rng, old)
            lo = rng.randint(0, n)
            hi = rng.randint(lo, n)
            for k in range(n + 1):
                parts = pv.breakdown(old, new, k, (lo, hi))
                total = sum(v for key, v in parts.items() if key != 'border')
                self.assertEqual(total, pv.loss(old, new, k, (lo, hi)))

    def test_id_distance_is_not_D(self):
        # Same text, same ID sequences, different provenance loss.
        old, new = (4, 4), (4, 1, 4)
        ids = lambda seg: [f'sp{m}' for m in seg]
        self.assertEqual(pv.id_edit_distance(ids(old), ids(new)), 1)
        self.assertEqual([pv.loss(old, new, k) for k in range(9)], [4, 4, 4, 4, 0, 4, 4, 4, 4])

    def test_text_loss_checks_spelling(self):
        x = '    def f():'
        old = ['    ', 'def', ' ', 'f', '():']
        new = ['     ', 'def', ' ', 'f', '():']
        self.assertEqual(pv.text_loss(x, 2, ' ', old, new), 4)
        with self.assertRaises(ValueError):
            pv.text_loss(x, 2, ' ', old, new[1:])


if __name__ == '__main__':
    unittest.main()
