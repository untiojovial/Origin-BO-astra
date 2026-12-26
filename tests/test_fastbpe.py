"""Fast BPE and line codecs against the prototype and the slow references."""
import random, unittest
from tests import FAST
import orders
from originlab import fastbpe as fb, linecodec as lc, provenance as pv
from originlab.policies import center


def corpus(rng, n):
    alph = '    ab_()=:.,\'"x\tdefin'
    return [''.join(rng.choice(alph) for _ in range(rng.randint(1, 40))) for _ in range(n)]


class FastBPE(unittest.TestCase):
    def test_train_matches_prototype(self):
        rng = random.Random(31)
        for _ in range(8 if FAST else 40):
            lines = corpus(rng, rng.randint(2, 30))
            k = rng.randint(1, 25)
            try:
                want = orders.train(lines, k)
            except StopIteration:
                continue
            self.assertEqual(fb.train(lines, k), want)

    def test_encode_batch_matches_prototype(self):
        rng = random.Random(32)
        lines = corpus(rng, 60)
        rules = orders.train(lines, 30)
        sp = orders.selfpairs(rules)
        for mask in [0] + [sum(1 << i for i in sp if rng.random() < 0.5) for _ in range(5)]:
            test = corpus(rng, 80)
            got = fb.encode_batch(test, rules, mask)
            self.assertEqual(got, [orders.encode(s, rules, mask) for s in test])
            L = fb.Lengths(rules)
            parts = orders.alphabet(rules)
            for e in got:
                self.assertEqual(L(e), [len(parts[c]) for c in e])


class EditLoss(unittest.TestCase):
    def test_against_slow_reference(self):
        rng = random.Random(33)
        lines = corpus(rng, 40)
        rules = orders.train(lines, 30)
        codecs = [lc.Native(rules), lc.Isolated(rules, lambda w: center(w, 4), 'centre4')]
        for _ in range(100 if FAST else 600):
            s = rng.choice(lines)
            k = rng.randint(0, len(s))
            L = rng.choice([1, 1, 4])
            c = ' ' * L if rng.random() < 0.5 else (s[k - 1] if k else 'x') * L
            y = s[:k] + c + s[k:]
            for codec in codecs:
                old, new = codec.batch([s, y])
                d, frags, win = lc.edit_loss(old, new, k, L)
                self.assertEqual(d, pv.block_loss(old, new, k, L))
                self.assertLessEqual(d, win if d else 0) if d else self.assertEqual(win, 0)
                self.assertTrue((frags == 0) == (d == 0))


if __name__ == '__main__':
    unittest.main()
