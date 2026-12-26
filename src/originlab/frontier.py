"""Bounds of pages 4, 5, 7 and 8 and the constructions that attain them.

All finite bounds are exact integers or fractions. Notation: an old
segmentation P of a^n has s single-byte tokens and m = n - s grouped bytes.
u(k) counts grouped bytes before gap k. M is the number of candidate new
segmentations available to a selector that knows k (M = 1: canonical).
"""
from fractions import Fraction as F
from math import ceil, floor


def u_coordinate(old):
    """u(k) for k = 0..n: grouped bytes (tokens of length >= 2) before gap k."""
    u = [0]
    for m in old:
        step = 1 if m >= 2 else 0
        for _ in range(m):
            u.append(u[-1] + step)
    return u


def singles(old):
    return sum(1 for m in old if m == 1)


def count_bound(n, s, r, M=1):
    """Upper bound on #{k : D(k) <= r} (pages 4 and 7)."""
    return min(n + 1, s + M * (2 * r + 1))


def tail_bound(n, s, r, M=1):
    """Lower bound on Pr[D(K) > r], K uniform on the n + 1 gaps."""
    return F(max(0, n + 1 - count_bound(n, s, r, M)), n + 1)


def mean_bound(n, s, M=1):
    """Lower bound on E[D(K)]: sum over r >= 0 of the tail bound."""
    total, r = F(0), 0
    while True:
        t = tail_bound(n, s, r, M)
        if t == 0:
            return total
        total += t
        r += 1


def mean_bound_closed(n, s):
    """Closed form for M = 1: floor((m + 1)^2 / 4) / (n + 1)."""
    m = n - s
    return F((m + 1) ** 2 // 4, n + 1)


def worst_bound(n, s, M=1):
    """Smallest r with s + M(2r + 1) >= n + 1. For M = 1 it is ceil(m / 2)."""
    return max(0, ceil(F(n + 1 - s - M, 2 * M)))


def quantile_bound(n, s, q, M=1):
    """Lower bound on the q-quantile min{r : Pr[D <= r] >= q}."""
    r = 0
    while F(count_bound(n, s, r, M), n + 1) < q:
        r += 1
    return r


# Asymptotic budget of page 5 -------------------------------------------------

def alpha(b, c):
    """Largest asymptotic fraction of single-byte tokens at rate c tokens/byte."""
    c = F(c)
    if not F(1, b) <= c <= 1:
        raise ValueError('need 1/b <= c <= 1')
    return (b * c - 1) / F(b - 1)


def asymptotic(b, c, M=1, q=F(95, 100), t=F(1, 5)):
    """Limits of the normalized lower bounds (page 5, extended to M options)."""
    a = alpha(b, c)
    return dict(alpha=a,
                mean=(1 - a) ** 2 / (4 * M),
                worst=(1 - a) / (2 * M),
                quantile=max(F(0), F(q) - a) / (2 * M),
                tail=max(F(0), 1 - a - 2 * M * F(t)))


# Constructions ----------------------------------------------------------------

def edge_plan(n, b, a):
    """Page 6: h = b * floor((1 - a) n / (2b)) bytes of b-blocks at each end.

    a is a Fraction (or anything Fraction accepts) to avoid float rounding.
    """
    a = F(a)
    q = floor((1 - a) * n / (2 * b))
    return (b,) * q + (1,) * (n - 2 * q * b) + (b,) * q


def edge_profile(t, a):
    """Limit profile d(t) = max{0, (1 - a)/2 - t, t - (1 + a)/2}."""
    a, t = F(a), F(t)
    return max(F(0), (1 - a) / 2 - t, t - (1 + a) / 2)


def quantizer(n, b, M):
    """Page 7: old = b-blocks; option j inserts a single byte at the j-th cell centre."""
    if n % (2 * b * M):
        raise ValueError('n must be a multiple of 2bM')
    x = (b,) * (n // b)
    options = []
    for j in range(M):
        off = (2 * j + 1) * len(x) // (2 * M)
        options.append(x[:off] + (1,) + x[off:])
    return x, options


def quantizer_general(n, b, M, s):
    """Extension to s > 0: centres placed by quantile of the u coordinate.

    Old: b-blocks with one run of s single bytes. All s + 1 gaps of that run
    share one value of u, so the run must sit at a quantization centre: it is
    placed at u = m / (2M), the first centre (m = n - s, a multiple of 2bM).
    Option j inserts a single byte at u = (2j + 1) m / (2M).
    """
    m = n - s
    if m % (2 * b * M) or m < 0:
        raise ValueError('n - s must be a non-negative multiple of 2bM')
    half = m // (2 * M * b)
    x = (b,) * half + (1,) * s + (b,) * (m // b - half)
    options = []
    for j in range(M):
        target = (2 * j + 1) * m // (2 * M)          # grouped bytes before the cut
        blocks = target // b
        if blocks <= half:
            off = blocks
        else:
            off = blocks + s
        options.append(x[:off] + (1,) + x[off:])
    return x, options


# Weighted bound of page 8 ------------------------------------------------------

def weighted_bound(old, cdf):
    """E[D(K)] >= sum over grouped bytes i of min(F(i), 1 - F(i)), F(i) = Pr[K <= i]."""
    total, p = F(0), 0
    for m in old:
        for i in range(p, p + m):
            if m >= 2:
                total += min(cdf[i], 1 - cdf[i])
        p += m
    return total


def weighted_bound_s(n, s, cdf):
    """Version that knows only s: drop the s largest weights."""
    w = sorted((min(cdf[i], 1 - cdf[i]) for i in range(n)), reverse=True)
    return sum(w[s:], F(0))
