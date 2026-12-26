"""Deterministic segmentations of a run of n identical bytes.

A policy maps the run length n to a composition of n (token lengths, left to
right). Everything here is written independently of src/bridge.py; the tests
compare both.
"""
from functools import lru_cache
from itertools import product


def pow2_floor(n):
    return 1 << (n.bit_length() - 1)


def left(n, b):
    """Left greedy: largest power of two <= remaining, capped by b."""
    out = []
    while n:
        x = min(b, pow2_floor(n))
        out.append(x)
        n -= x
    return tuple(out)


def right(n, b):
    return left(n, b)[::-1]


def center(n, b):
    """Simple centre: same multiset as left(n, b), second half reversed."""
    x = left(n, b)
    p = len(x) // 2
    return x[:p] + x[p:][::-1]


def half(n, b):
    """Split the run in two halves, left greedy on the left, mirrored on the right."""
    return left(n // 2, b) + left(n - n // 2, b)[::-1]


def units(n):
    return (1,) * n


def menu(n, caps=(1, 2, 4, 8, 16)):
    """The pilot menu: for each cap and cut p, left(p) + reversed(left(n - p))."""
    rows = set()
    for b in caps:
        for p in range(n + 1):
            rows.add(left(p, b) + left(n - p, b)[::-1])
    return tuple(sorted(rows))


@lru_cache(None)
def compositions(n, parts):
    """All compositions of n with parts in the tuple `parts` (sorted)."""
    if n == 0:
        return ((),)
    out = []
    for x in parts:
        if x <= n:
            for rest in compositions(n - x, parts):
                out.append((x,) + rest)
    return tuple(out)


def compositions_k(n, k, parts):
    """Compositions of n into exactly k parts from `parts`, generated lazily."""
    parts = tuple(sorted(parts))
    lo, hi = parts[0], parts[-1]

    def rec(n, k):
        if k == 0:
            if n == 0:
                yield ()
            return
        if n < k * lo or n > k * hi:
            return
        for x in parts:
            if x > n:
                break
            for rest in rec(n - x, k - 1):
                yield (x,) + rest
    return rec(n, k)


POLICIES = {
    'left': left,
    'right': right,
    'center': center,
    'half': half,
}
