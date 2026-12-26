"""Fast BPE with exactly the semantics of src/orders.py (checked by tests).

Training counts adjacent pairs with Counter over zip (C speed) and rewrites with
str.replace. Encoding joins many lines with a separator that no rule contains
(NUL: lines never contain it), applies each rule once to the whole batch and
splits again; one pass per rule on a joined string equals one pass per rule
on every line because no occurrence can cross the separator.
"""
from collections import Counter
from itertools import accumulate

SEP = '\x00'


def train(lines, k):
    """Same rules as orders.train(lines, k)."""
    lines = [s for s in lines]
    if any(SEP in s for s in lines):
        raise ValueError('lines must not contain NUL')
    used = {chr(i): chr(i) for i in range(256)}
    rules = []
    text = SEP.join(lines)
    for i in range(k):
        counts = Counter(zip(text, text[1:]))
        for key in [p for p in counts if SEP in p]:
            del counts[key]
        vocab = set(used.values())
        best = None
        for p, c in counts.items():
            if used[p[0]] + used[p[1]] in vocab:
                continue
            key = (-c, p[0] + p[1])
            if best is None or key < best[0]:
                best = (key, p)
        if best is None:
            break
        p = best[1][0] + best[1][1]
        rules.append(p)
        used[chr(256 + i)] = used[p[0]] + used[p[1]]
        text = text.replace(p, chr(256 + i))
    return tuple(rules)


def alphabet(rules):
    parts = {chr(i): chr(i) for i in range(256)}
    for i, p in enumerate(rules):
        parts[chr(256 + i)] = parts[p[0]] + parts[p[1]]
    return parts


def encode_text(text, rules, mask=0):
    for i, pair in enumerate(rules):
        if mask >> i & 1 and pair[0] == pair[1]:
            text = text[::-1].replace(pair, chr(256 + i))[::-1]
        else:
            text = text.replace(pair, chr(256 + i))
    return text


def encode_batch(lines, rules, mask=0):
    """List of encoded strings (one char per token), one per line."""
    if not lines:
        return []
    return encode_text(SEP.join(lines), rules, mask).split(SEP)


class Lengths:
    """Map encoded strings to token lengths quickly."""

    def __init__(self, rules):
        parts = alphabet(rules)
        self.table = {ord(t): len(v) for t, v in parts.items()}

    def __call__(self, enc):
        t = self.table
        return [t[ord(c)] for c in enc]


def cuts(lengths):
    return set(accumulate(lengths, initial=0))
