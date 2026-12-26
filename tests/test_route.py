"""Independent policies and route against src/bridge.py and the archived bridge table."""
import json, math, random, unittest
from tests import FAST, ROOT
import bridge
from originlab import policies as po, route as rt

HIST = {4: 25, 8: 85, 12: 55, 16: 14, 20: 1}     # audit indentation widths (pilot, page 11)
REST = 3830                                     # tokens after the indentation (pilot)


class Policies(unittest.TestCase):
    def test_left_and_menu(self):
        for n in range(0, 40):
            for b in (1, 2, 4, 8, 16):
                self.assertEqual(po.left(n, b), bridge.greedy(n, b))
            self.assertEqual(po.menu(n), bridge.menus(n))

    def test_center_same_multiset(self):
        for n in range(0, 80):
            for b in (2, 4, 8, 16):
                self.assertEqual(sorted(po.center(n, b)), sorted(po.left(n, b)))

    def test_archived_bridge_metrics(self):
        table = json.loads((ROOT / 'results' / 'bridge.json').read_text())
        plans = {}
        for b in (1, 2, 4, 8, 16):
            plans['left' + str(b)] = [po.left(n, b) for n in range(34)]
            plans['half' + str(b)] = [po.half(n, b) for n in range(34)]
        for b in (2, 4, 8, 16):
            plans['center' + str(b)] = [po.center(n, b) for n in range(34)]
            plans['fixed' + str(b)] = [tuple(x) for x in table['paths']['fixed' + str(b)]['plan']]
        for name, plan in plans.items():
            got = rt.score_plan(plan, HIST)
            want = table['metrics'][name]
            self.assertEqual(REST + got['tokens'], want['tokens'], name)
            for key in ('avg', 'risk', 'worst_mean'):
                self.assertTrue(math.isclose(got[key], want[key], rel_tol=1e-12, abs_tol=1e-12), (name, key))


class Route(unittest.TestCase):
    def test_against_bridge_path(self):
        rng = random.Random(3)
        top = 14 if FAST else 34
        layers = [po.menu(n) for n in range(top)]
        for _ in range(3 if FAST else 8):
            w = [rng.randint(1, 9) for _ in range(top - 1)]
            pen = rng.choice([0, 0.25, 0.7, 1, 4])
            plan, v = rt.layered(layers, w, pen)
            _, v2 = bridge.path(layers, w, pen)
            self.assertTrue(math.isclose(v, v2, rel_tol=1e-12, abs_tol=1e-12))
            score = sum(wi * (rt.expected_cost(x, y) + pen * len(x)) for wi, x, y in zip(w, plan, plan[1:]))
            self.assertTrue(math.isclose(score, v, rel_tol=1e-12, abs_tol=1e-12))

    def test_against_exhaustive(self):
        rng = random.Random(9)
        layers = [po.menu(n) for n in range(6)]
        for dist in ('uniform', 'edges', 'end'):
            for _ in range(3):
                w = [rng.randint(1, 5) for _ in range(5)]
                pen = rng.choice([0, 0.5, 1])
                _, v = rt.layered(layers, w, pen, dist)
                v2, _ = rt.exhaustive(layers, w, pen, dist)
                self.assertTrue(math.isclose(v, v2, rel_tol=1e-12, abs_tol=1e-12))


if __name__ == '__main__':
    unittest.main()
