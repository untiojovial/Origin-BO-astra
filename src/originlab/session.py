"""Many successive insertions: canonical, advised and stateful segmentations.

Single transition versus a session. The bounds of pages 4-7 concern one
insertion with the old segmentation fixed. In a session the old segmentation of
step t + 1 is whatever step t produced. Three regimes are compared:

* canonical: the segmentation is a function of the text (stateless);
* advised: a selector that knows k picks one of M segmentations, then the
  system either keeps it (stateful) or returns to the canonical form;
* stateful: the system keeps any segmentation it likes (full information).
"""
import random
from fractions import Fraction as F

from .route import fast_profile


def interior_bound(old):
    """Any policy, any information: E_uniform[D] >= sum l(l-1) / (n+1).

    An insertion strictly inside a token always destroys it.
    """
    n = sum(old)
    return F(sum(m * (m - 1) for m in old), n + 1)


def interior_bound_rate(n, T):
    """Convexity version: sum l(l-1) >= n^2/T - n, so E[D] >= (n^2/T - n)/(n+1)."""
    return max(F(0), F(n * n, T) - n) / (n + 1)


def relabel_loss(a, b):
    """Bytes of segmentation a (same text) whose token is not a token of b."""
    if sum(a) != sum(b):
        raise ValueError('same length required')
    tb, i = set(), 0
    for m in b:
        tb.add((i, i + m))
        i += m
    lost, i = 0, 0
    for m in a:
        if (i, i + m) not in tb:
            lost += m
        i += m
    return lost


def locate(state, k):
    """Index of the token hit by gap k and whether k is strictly inside it."""
    pos = 0
    for idx, m in enumerate(state):
        if pos < k < pos + m:
            return idx, True
        if k == pos + m:
            return idx, False            # gap at the right end of token idx
        pos += m
    return 0, False                       # k == 0


def btree_insert(state, k, b):
    """Stateful policy with token lengths in [ceil(b/2), b] (B-tree style).

    The byte joins the token that contains the gap (or its left neighbour, or
    the first token when k = 0). If that token would exceed b it splits in two
    halves. Only that token can be lost, so D <= b; it survives when a half
    reproduces it at the right place (for instance b = 2, gap at its end).
    """
    if not state:
        return (1,), 0
    idx, _ = locate(state, k)
    m = state[idx] + 1
    repl = (m,) if m <= b else ((m + 1) // 2, m // 2)
    new = state[:idx] + repl + state[idx + 1:]
    return new, fast_profile(state, new)[k]


def unit_insert(state, k):
    """Stateful, never re-merges: D = interior token only, rate drifts to 1."""
    idx, inside = locate(state, k) if state else (0, False)
    if not state:
        return (1,), 0
    if inside:
        pos = sum(state[:idx])
        left, right = k - pos, pos + state[idx] - k
        new = state[:idx] + (left, 1, right) + state[idx + 1:]
        return new, state[idx]
    pos = sum(state[:idx + 1]) if k else 0
    cut = idx + 1 if k else 0
    return state[:cut] + (1,) + state[cut:], 0


def run_session(n0, steps, seed, mode, policy=None, b=8, M=1, options=None):
    """Simulate `steps` uniform insertions into a run that starts at n0 bytes.

    mode: 'canonical' (policy n -> segmentation), 'btree', 'units'.
    Returns per-step D and token counts.
    """
    rng = random.Random(seed)
    n = n0
    state = policy(n0) if policy else (b,) * (n0 // b) + (1,) * (n0 % b)
    out = []
    for _ in range(steps):
        k = rng.randrange(n + 1)
        if mode == 'canonical':
            new = policy(n + 1)
            d = fast_profile(state, new)[k]
        elif mode == 'btree':
            new, d = btree_insert(state, k, b)
        elif mode == 'units':
            new, d = unit_insert(state, k)
        else:
            raise ValueError(mode)
        out.append((n, k, d, len(new)))
        state, n = new, n + 1
    return out
