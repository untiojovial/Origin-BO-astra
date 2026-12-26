"""Independent slow reference for the origin loss D under one insertion.

The prototype (geometry.rewards, geometry.brute) decides survival with interval
arithmetic. This module does not: it follows every old byte. An insertion
after k bytes sends old position p to p if p < k and to p + 1 otherwise. An old
token survives when the set of new positions of its bytes is, as a set, exactly
one token of the new segmentation. D(k) is the number of old bytes in tokens
that do not survive. Positions are zero based and gaps are 0..n.
"""
from collections import Counter


def spans(lengths):
    """Half-open intervals of a segmentation given by token lengths."""
    out, i = [], 0
    for m in lengths:
        if m <= 0:
            raise ValueError('token lengths must be positive')
        out.append((i, i + m))
        i += m
    return out


def move(p, k):
    """New position of old byte p after inserting one byte after k bytes."""
    return p if p < k else p + 1


def survivors(old, new, k):
    """Return a list of booleans, one per old token, for the insertion at gap k."""
    n = sum(old)
    if sum(new) != n + 1:
        raise ValueError('new segmentation must cover n + 1 bytes')
    if not 0 <= k <= n:
        raise ValueError('gap out of range')
    targets = {frozenset(range(a, b)) for a, b in spans(new)}
    return [frozenset(move(p, k) for p in range(a, b)) in targets
            for a, b in spans(old)]


def loss(old, new, k, region=None):
    """D(k): old bytes whose token does not survive.

    region=(lo, hi) restricts the count to old byte positions lo <= p < hi, as
    for a repeated run inside fixed text. Tokens may extend outside the region.
    """
    lo, hi = region if region is not None else (0, sum(old))
    lost = 0
    for (a, b), ok in zip(spans(old), survivors(old, new, k)):
        if not ok:
            lost += max(0, min(b, hi) - max(a, lo))
    return lost


def profile(old, new, region=None, gaps=None):
    """D(k) for every gap k (or for the given gaps)."""
    n = sum(old)
    gaps = range(n + 1) if gaps is None else gaps
    return [loss(old, new, k, region) for k in gaps]


def breakdown(old, new, k, region=None):
    """Lost bytes by token category for one insertion.

    interior: the gap lies strictly inside the token (always lost);
    touch: the token starts or ends exactly at the gap;
    away: every other token of length at least two;
    unit: tokens of length one that do not touch the gap;
    border: tokens that contain bytes inside and outside the region.
    A token counts in one of the first four categories and, independently,
    in 'border' when the region cuts it.
    """
    lo, hi = region if region is not None else (0, sum(old))
    out = Counter()
    for (a, b), ok in zip(spans(old), survivors(old, new, k)):
        if ok:
            continue
        inside = max(0, min(b, hi) - max(a, lo))
        if not inside:
            continue
        if a < k < b:
            out['interior'] += inside
        elif a == k or b == k:
            out['touch'] += inside
        elif b - a == 1:
            out['unit'] += inside
        else:
            out['away'] += inside
        if a < lo < b or a < hi < b:
            out['border'] += inside
    return dict(out)


def text_loss(x, k, c, old_tokens, new_tokens, region=None):
    """D for text: tokens are strings that must spell x and x[:k] + c + x[k:]."""
    if ''.join(old_tokens) != x:
        raise ValueError('old tokens do not spell x')
    if ''.join(new_tokens) != x[:k] + c + x[k:]:
        raise ValueError('new tokens do not spell the edited text')
    if len(c) != 1:
        raise ValueError('one inserted symbol')
    return loss([len(t) for t in old_tokens], [len(t) for t in new_tokens], k, region)


def id_edit_distance(a, b):
    """Levenshtein distance between two ID sequences.

    Kept only to show that it is not a substitute for D: two histories that
    end in the same text have the same ID distance but different D.
    """
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (x != y)))
        prev = cur
    return prev[-1]


def block_loss(old, new, k, L, region=None):
    """D(k) for an insertion of L identical bytes after k bytes (slow reference).

    Old byte p moves to p + L when p >= k. new must cover n + L bytes.
    """
    n = sum(old)
    if sum(new) != n + L:
        raise ValueError('new segmentation must cover n + L bytes')
    lo, hi = region if region is not None else (0, n)
    targets = {frozenset(range(a, b)) for a, b in spans(new)}
    lost = 0
    for a, b in spans(old):
        image = frozenset(p if p < k else p + L for p in range(a, b))
        if image not in targets:
            lost += max(0, min(b, hi) - max(a, lo))
    return lost
