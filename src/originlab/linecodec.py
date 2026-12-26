"""Line tokenizers with an isolated indentation run, and the loss of one edit.

A line is a str of Latin-1 code points (one per byte). The native tokenizer
encodes the whole line with BPE. The isolated tokenizer splits the leading run
of spaces (or tabs), segments it with a run policy and encodes the rest with
BPE. Losses are measured on the whole line with the position map of an
insertion of L bytes after k bytes.
"""
from .fastbpe import encode_batch, Lengths


def lead(s, ch=' '):
    return len(s) - len(s.lstrip(ch))


def edit_loss(old, new, k, L=1):
    """D, invalidated fragments and contiguous window for one insertion.

    old, new: token lengths of the line before and after inserting L bytes at k.
    A fragment is a maximal group of consecutive lost old tokens; the window is
    the old byte span from the first to the last lost token.
    """
    toks, i = set(), 0
    for m in new:
        toks.add((i, i + m))
        i += m
    lost_bytes, frags, prev_lost = 0, 0, False
    first = last = None
    a = 0
    for m in old:
        b = a + m
        if b <= k:
            ok = (a, b) in toks
        elif a >= k:
            ok = (a + L, b + L) in toks
        else:
            ok = False
        if not ok:
            lost_bytes += m
            if not prev_lost:
                frags += 1
            if first is None:
                first = a
            last = b
        prev_lost = not ok
        a = b
    window = 0 if first is None else last - first
    return lost_bytes, frags, window


class Native:
    """Whole-line BPE."""
    name = 'native'

    def __init__(self, rules, mask=0):
        self.rules, self.mask = rules, mask
        self.length = Lengths(rules)

    def batch(self, lines):
        return [self.length(e) for e in encode_batch(lines, self.rules, self.mask)]


class Isolated:
    """Leading run of `ch` segmented by `policy(width)`, the rest by BPE."""

    def __init__(self, rules, policy, name, ch=' '):
        self.rules, self.policy, self.name, self.ch = rules, policy, name, ch
        self.length = Lengths(rules)

    def batch(self, lines):
        widths = [lead(s, self.ch) for s in lines]
        rests = [s[w:] for s, w in zip(lines, widths)]
        encs = encode_batch(rests, self.rules)
        return [list(self.policy(w)) + self.length(e) for w, e in zip(widths, encs)]
