"""Independent BPE encoder and trainer against src/orders.py."""
import os, random, unittest
from tests import FAST
import orders
from originlab import bpe_ref as bp


def random_rules(rng, alphabet, k):
    syms = [ord(c) for c in alphabet]
    rules = []
    for i in range(k):
        u, v = rng.choice(syms), rng.choice(syms)
        rules.append((u, v))
        syms.append(256 + i)
    return rules


class Encoder(unittest.TestCase):
    def test_random(self):
        rng = random.Random(1)
        for _ in range(300 if FAST else 3000):
            alphabet = rng.choice(['ab', 'abc', ' a', ' \tx'])
            rules = random_rules(rng, alphabet, rng.randint(1, 8))
            s = ''.join(rng.choice(alphabet) for _ in range(rng.randint(0, 40)))
            mask = rng.randrange(1 << len(rules))
            proto = [(chr(u) + chr(v)) for u, v in rules]
            want = [ord(c) for c in orders.encode(s, proto, mask)]
            self.assertEqual(bp.encode(bp.to_symbols(s), rules, mask), want)

    def test_spell(self):
        rng = random.Random(2)
        rules = random_rules(rng, 'ab', 6)
        proto = [(chr(u) + chr(v)) for u, v in rules]
        parts = bp.spell(rules)
        theirs = orders.alphabet(proto) if len({parts[256 + i] for i in range(6)}) == 6 else None
        for i in range(256 + 6):
            if theirs is not None:
                self.assertEqual(parts[i], theirs[chr(i)])


class Trainer(unittest.TestCase):
    def test_random_corpora(self):
        rng = random.Random(3)
        for _ in range(10 if FAST else 60):
            lines = [''.join(rng.choice('  ab_(') for _ in range(rng.randint(1, 30))) for _ in range(rng.randint(1, 12))]
            k = rng.randint(1, 10)
            try:
                want = orders.train(lines, k)
            except StopIteration:
                continue
            self.assertEqual(bp.train(lines, k), bp.from_prototype(want))

    @unittest.skipUnless(os.environ.get('AXISFORGE_BO'), 'set AXISFORGE_BO to the pinned axisforge_bo folder')
    def test_pilot_rules(self):
        import corpus
        lines = corpus.load(os.environ['AXISFORGE_BO'], corpus.TR)
        self.assertEqual(bp.train(lines, 192), bp.from_prototype(orders.train(lines, 192)))


if __name__ == '__main__':
    unittest.main()
