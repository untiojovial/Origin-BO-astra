"""Page 8 oracle: best segmentation of a fixed new run given the old segmentation.

For a fixed old segmentation P of a^n and a law of the gap K, a candidate token
J = [i, j) of the new run a^(n+1) is a valid image of
  * the old token [i, j) when K >= j (no shift), and
  * the old token [i - 1, j - 1) when K <= i - 1 (shift).
The expected number of preserved bytes is additive over the tokens of the new
segmentation, so an interval dynamic program is exact. This is a relaxation:
it may pick a different segmentation for every old segmentation, so it does
not define a consistent policy across lengths.
"""
from fractions import Fraction as F


def interval_rewards(old, prob):
    """reward[(i, j)] = (j - i) * Pr[J = [i, j) is a valid image]."""
    n = sum(old)
    cdf, acc = [], F(0)
    for pk in prob:
        acc += pk
        cdf.append(acc)                       # cdf[k] = Pr[K <= k]
    toks, a = set(), 0
    for m in old:
        toks.add((a, a + m))
        a += m
    reward = {}
    for (a, b) in toks:
        # unshifted image [a, b) valid when K >= b
        reward[(a, b)] = reward.get((a, b), F(0)) + (b - a) * (1 - (cdf[b - 1] if b >= 1 else 0))
        # shifted image [a + 1, b + 1) valid when K <= a
        reward[(a + 1, b + 1)] = reward.get((a + 1, b + 1), F(0)) + (b - a) * cdf[a]
    return reward


def best_new(old, prob, parts, tokens=None, lam=F(0)):
    """Maximise E[preserved bytes] - lam * |Q| over Q, a composition of n + 1.

    parts: allowed token lengths. tokens: optional exact token count.
    Returns (expected D, Q).
    """
    n = sum(old)
    N = n + 1
    reward = interval_rewards(old, prob)
    parts = sorted(set(parts))
    NEG = None
    # V[j][t] = best value of a segmentation of [0, j) with t tokens
    maxt = N if tokens is None else tokens
    V = [dict() for _ in range(N + 1)]
    V[0][0] = (F(0), ())
    for j in range(1, N + 1):
        for L in parts:
            i = j - L
            if i < 0:
                continue
            gain = reward.get((i, j), F(0)) - F(lam)
            for t, (v, plan) in V[i].items():
                if t + 1 > maxt:
                    continue
                cand = (v + gain, plan + (L,))
                cur = V[j].get(t + 1)
                if cur is None or cand[0] > cur[0] or (cand[0] == cur[0] and cand[1] < cur[1]):
                    V[j][t + 1] = cand
    if tokens is None:
        if not V[N]:
            raise ValueError('no segmentation with these parts')
        t = max(V[N], key=lambda t: (V[N][t][0], -t))
    else:
        if tokens not in V[N]:
            raise ValueError('no segmentation with this token count')
        t = tokens
    value, plan = V[N][t]
    preserved = value + F(lam) * t
    return n - preserved, plan


def best_new_free(old, prob, parts):
    """min over every composition Q of n + 1 (parts allowed) of E[D]; no token count."""
    n = sum(old)
    N = n + 1
    reward = interval_rewards(old, prob)
    V = [None] * (N + 1)
    V[0] = F(0)
    for j in range(1, N + 1):
        best = None
        for L in parts:
            i = j - L
            if i < 0 or V[i] is None:
                continue
            v = V[i] + reward.get((i, j), F(0))
            if best is None or v > best:
                best = v
        V[j] = best
    return n - V[N]
