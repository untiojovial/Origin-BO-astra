"""Incremental index: IDs and offsets equal a full reconstruction after every edit."""
import random, unittest
from tests import FAST
import orders
from originlab import fastbpe as fb, index as ix
from originlab.linecodec import lead
from originlab.policies import center
from tests.test_fastbpe import corpus


def make_tokenizers(rules):
    L = fb.Lengths(rules)

    def native(lines):
        return [[(ord(c), L.table[ord(c)]) for c in e] for e in fb.encode_batch(lines, rules)]

    def centre4(lines):
        out = []
        for s, e in zip(lines, fb.encode_batch([s[lead(s):] for s in lines], rules)):
            out.append([(-m, m) for m in center(lead(s), 4)] + [(ord(c), L.table[ord(c)]) for c in e])
        return out
    return native, centre4


class Index(unittest.TestCase):
    def test_fenwick(self):
        rng = random.Random(41)
        vals = [rng.randint(0, 9) for _ in range(50)]
        fw = ix.Fenwick(vals)
        for _ in range(300):
            i = rng.randrange(50)
            d = rng.randint(0, 5)
            vals[i] += d
            fw.add(i, d)
            j = rng.randint(0, 50)
            self.assertEqual(fw.prefix(j), sum(vals[:j]))
            off = rng.randint(0, sum(vals))
            k = fw.find(off)
            self.assertLessEqual(sum(vals[:k]), off)
            self.assertTrue(k == 50 or sum(vals[:k + 1]) > off)

    def test_all_modes_match_full_rebuild(self):
        rng = random.Random(42)
        lines = [' ' * rng.choice([0, 4, 8, 12, 2]) + s.strip() + 'x' for s in corpus(rng, 40)]
        rules = orders.train(lines, 40)
        for tok in make_tokenizers(rules):
            for mode in ('fenwick', 'eager', 'full'):
                idx = ix.TokenIndex(lines, tok, mode)
                for _ in range(40 if FAST else 200):
                    i = rng.randrange(len(idx.lines))
                    start = idx.line_start(i)
                    if rng.random() < 0.5:
                        col = rng.randint(0, lead(idx.lines[i]))
                        text = ' ' * rng.choice([1, 1, 4])
                    else:
                        col = rng.randint(0, len(idx.lines[i]))
                        text = rng.choice(['a', '_', ' ', '()'])
                    res = idx.insert(start + col, text)
                    self.assertEqual((res['line'], res['col']), (i, col))
                    self.assertTrue(idx.check())
                self.assertEqual(idx.text().count('\n'), len(lines))


if __name__ == '__main__':
    unittest.main()
