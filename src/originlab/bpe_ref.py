"""Independent byte-level BPE (ordered merges, one pass per rule).

Written from the specification, not from src/orders.py: a text is a list of
integer symbols (bytes 0..255, merges 256 + i). Rule i = (u, v) rewrites the
leftmost non-overlapping occurrences of u v, scanning left to right, unless
the orientation bit i is set and u == v, in which case the scan runs right to
left. The trainer counts overlapping adjacent pairs, breaks ties by the
code-point string of the pair, and skips pairs whose product already exists.
"""
from collections import Counter


def to_symbols(s):
    return [ord(ch) for ch in s]


def apply_rule(seq, u, v, new, right_to_left=False):
    if right_to_left:
        return apply_rule(seq[::-1], v, u, new)[::-1]
    out, i = [], 0
    while i < len(seq):
        if i + 1 < len(seq) and seq[i] == u and seq[i + 1] == v:
            out.append(new)
            i += 2
        else:
            out.append(seq[i])
            i += 1
    return out


def encode(seq, rules, mask=0):
    """rules: list of (u, v) integer pairs; returns the list of symbols."""
    seq = list(seq)
    for i, (u, v) in enumerate(rules):
        seq = apply_rule(seq, u, v, 256 + i, right_to_left=bool(mask >> i & 1) and u == v)
    return seq


def spell(rules):
    """Byte strings of every symbol (as str of latin-1 code points)."""
    parts = {i: chr(i) for i in range(256)}
    for i, (u, v) in enumerate(rules):
        parts[256 + i] = parts[u] + parts[v]
    return parts


def train(lines, k):
    seqs = [to_symbols(s) for s in lines]
    parts = {i: chr(i) for i in range(256)}
    rules = []
    for i in range(k):
        counts = Counter()
        for s in seqs:
            counts.update(zip(s, s[1:]))
        vocab = set(parts.values())
        order = sorted(counts, key=lambda p: (-counts[p], chr(p[0]) + chr(p[1])))
        pick = next(p for p in order if parts[p[0]] + parts[p[1]] not in vocab)
        rules.append(pick)
        parts[256 + i] = parts[pick[0]] + parts[pick[1]]
        seqs = [apply_rule(s, pick[0], pick[1], 256 + i) for s in seqs]
    return rules


def lengths(seq, parts):
    return [len(parts[t]) for t in seq]


def from_prototype(rules_str):
    """Convert the prototype's rules (2-char strings of code points) to int pairs."""
    return [(ord(p[0]), ord(p[1])) for p in rules_str]
