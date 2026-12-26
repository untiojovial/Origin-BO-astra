"""Fast loss profiles, gap distributions, the layered route and exhaustive checks."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product

from .policies import compositions


def fast_profile(old, new):
    """D(k) for k = 0..n in O(n + tokens) with difference arrays.

    Token [a, b) survives for gaps k >= b if [a, b) is new, and for gaps
    k <= a if [a + 1, b + 1) is new.
    """
    n = sum(old)
    starts, ends, i = set(), set(), 0
    for m in new:
        starts.add((i, i + m))
        i += m
    if i != n + 1:
        raise ValueError('new segmentation must cover n + 1 bytes')
    kept = [0] * (n + 2)
    a = 0
    for m in old:
        b = a + m
        if (a, b) in starts:            # survives without shift for k in [b, n]
            kept[b] += m
            kept[n + 1] -= m
        if (a + 1, b + 1) in starts:    # survives shifted for k in [0, a]
            kept[0] += m
            kept[a + 1] -= m
        a = b
    out, run = [], 0
    for k in range(n + 1):
        run += kept[k]
        out.append(n - run)
    return out


# Gap distributions: functions n -> list of n + 1 probabilities (Fractions) -----

def uniform(n):
    return [F(1, n + 1)] * (n + 1)


def edges(n, mass=F(1, 2)):
    """Half the mass on the two extreme gaps, the rest uniform."""
    if n == 0:
        return [F(1)]
    base = (1 - F(mass)) / (n + 1)
    p = [base] * (n + 1)
    p[0] += F(mass) / 2
    p[-1] += F(mass) / 2
    return p


def end_only(n):
    """Typing at the end of the run (the editor appends after the indentation)."""
    return [F(0)] * n + [F(1)]


GAPS = {'uniform': uniform, 'edges': edges, 'end': end_only}


@lru_cache(maxsize=None)
def expected_cost(old, new, dist='uniform'):
    p = GAPS[dist](sum(old))
    return float(sum(pk * d for pk, d in zip(p, fast_profile(old, new))))


def layered(layers, weights, penalty=0.0, dist='uniform'):
    """Minimise sum_n w[n] (E[D(x_n -> x_{n+1})] + penalty |x_n|) over x_n in layers[n].

    Same objective as bridge.path; written independently (forward pass with
    explicit back pointers and deterministic tie-breaking on the plan).
    """
    best = {x: (0.0, (x,)) for x in layers[0]}
    for n in range(len(layers) - 1):
        nxt = {}
        for y in layers[n + 1]:
            cand = min(((v + weights[n] * (expected_cost(x, y, dist) + penalty * len(x)), plan)
                        for x, (v, plan) in best.items()), key=lambda t: (t[0], t[1]))
            nxt[y] = (cand[0], cand[1] + (y,))
        best = nxt
    value, plan = min(best.values(), key=lambda t: (t[0], t[1]))
    return plan, value


def exhaustive(layers, weights, penalty=0.0, dist='uniform'):
    """Brute force over every complete plan (tiny cases only)."""
    def score(plan):
        return sum(w * (expected_cost(x, y, dist) + penalty * len(x))
                   for w, x, y in zip(weights, plan, plan[1:]))
    return min(((score(p), p) for p in product(*layers)), key=lambda t: (t[0], t[1]))


def all_layers(widths, parts, tokens=None):
    """Every composition of each width with parts in `parts`.

    tokens: optional function n -> required number of tokens (equal-token filter).
    """
    parts = tuple(sorted(parts))
    out = []
    for n in widths:
        rows = compositions(n, parts)
        if tokens is not None:
            rows = tuple(x for x in rows if len(x) == tokens(n))
        out.append(rows)
    return out


def score_plan(plan, hist, dist='uniform'):
    """Pilot metrics of a policy given a histogram {width: count} of old widths.

    plan[n] is the segmentation of width n; plan must cover max(width) + 1.
    """
    total = sum(hist.values())
    avg = sum(c * expected_cost(plan[n], plan[n + 1], dist) for n, c in hist.items()) / total
    p = {n: GAPS[dist](n) for n in hist}
    risk = sum(c * float(sum(pk for pk, d in zip(p[n], fast_profile(plan[n], plan[n + 1])) if d >= 8))
               for n, c in hist.items()) / total
    worst = sum(c * max(fast_profile(plan[n], plan[n + 1])) for n, c in hist.items()) / total
    tokens = sum(c * len(plan[n]) for n, c in hist.items())
    return dict(avg=avg, risk=risk, worst_mean=worst, tokens=tokens)


def block_profile(old, new, L):
    """D(k), k = 0..n, for an insertion of L bytes (difference arrays)."""
    n = sum(old)
    toks, i = set(), 0
    for m in new:
        toks.add((i, i + m))
        i += m
    if i != n + L:
        raise ValueError('new segmentation must cover n + L bytes')
    kept = [0] * (n + 2)
    a = 0
    for m in old:
        b = a + m
        if (a, b) in toks:
            kept[b] += m
            kept[n + 1] -= m
        if (a + L, b + L) in toks:
            kept[0] += m
            kept[a + 1] -= m
        a = b
    out, run = [], 0
    for k in range(n + 1):
        run += kept[k]
        out.append(n - run)
    return out
