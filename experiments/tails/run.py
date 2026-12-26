"""Page 14 extra test: minimal recurrences of the exact tails S(n) = Pr[R >= n].

For small ordered dictionaries over {a, b}, S(n) is computed with exact
rational arithmetic by src/tails.py (no sampling). Berlekamp-Massey over Q gives
the minimal linear recurrence; its characteristic polynomial is the reduced
denominator of G(z) = sum S(n) z^n. The dominant root modulus is compared with
the page-15 prediction max lambda(t) over effective self-pairs, and the
multiplicity of the dominant root with the polynomial factor.
Run: /home/user/.venv-origin/bin/python -B experiments/tails/run.py  (needs numpy)
"""
import json, sys, time
from fractions import Fraction as F
from itertools import permutations
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'src'))
import tails, orders  # noqa: E402  (prototype modules, read only)

N = int(sys.argv[1]) if len(sys.argv) > 1 else 64


def berlekamp_massey(s):
    """Minimal connection polynomial C (C[0] = 1) with sum_i C[i] s[n - i] = 0."""
    C, B = [F(1)], [F(1)]
    L, m, b = 0, 1, F(1)
    for n in range(len(s)):
        d = s[n] + sum(C[i] * s[n - i] for i in range(1, L + 1))
        if d == 0:
            m += 1
            continue
        coef = d / b
        T = C[:]
        C = C + [F(0)] * max(0, len(B) + m - len(C))
        for i, x in enumerate(B):
            C[i + m] -= coef * x
        if 2 * L <= n:
            L, B, b, m = n + 1 - L, T, d, 1
        else:
            m += 1
    return C[:L + 1], L


def dominant(C):
    """Roots of x^L + C1 x^(L-1) + ... + CL: largest modulus, how many roots share it
    (several roots of one modulus = periodic residues), and the largest multiplicity
    of a single root on that circle (repeated root = polynomial factor)."""
    if len(C) == 1:
        return None, 0, 0, []
    roots = np.roots([float(c) for c in C])
    mods = np.abs(roots)
    top = mods.max()
    on = [r for r in roots if abs(abs(r) - top) < 1e-5]
    mult = max(sum(abs(r - q) < 1e-4 for q in on) for r in on)
    return float(top), len(on), int(mult), sorted(((float(r.real), float(r.imag)) for r in roots), key=lambda t: -abs(complex(*t)))


def effective_rate(rules, P):
    trans = {(c, d): float(P[c, d]) for c, d in P}
    return orders.exp_rate(rules, 0, trans, side='prepend')


def cases():
    unif = {(c, d): F(1, 2) for c in 'ab' for d in 'ab'}
    mark = {('a', 'a'): F(1, 3), ('a', 'b'): F(2, 3), ('b', 'a'): F(3, 5), ('b', 'b'): F(2, 5)}
    for m in (1, 2, 3, 4):
        for rules in permutations(('aa', 'ab', 'ba', 'bb'), m):
            yield 'uniform', rules, unif
    # nested rules: a merge of a merge
    nested = [('ab', chr(256) * 2, 'bb'), ('aa', chr(256) * 2), ('aa', 'bb', chr(256) + chr(257)),
              ('ab', 'ba', chr(256) + chr(257)), ('aa', chr(256) + 'a'), ('aa', 'a' + chr(256), chr(256) * 2)]
    for rules in nested:
        yield 'uniform', rules, unif
        yield 'markov', rules, mark
    for rules in (('aa', 'ab', 'bb'), ('aa', 'bb', 'ab'), ('bb', 'aa'), ('aa',)):
        yield 'markov', rules, mark


def main():
    out = []
    t0 = time.time()
    for name, rules, P in cases():
        for a in 'ab':
            init = {c: F(1, 2) for c in 'ab'} if name == 'uniform' else None
            if name == 'markov':
                # stationary law of the chain
                pa = P['b', 'a'] / (P['a', 'b'] + P['b', 'a'])
                init = {'a': pa, 'b': 1 - pa}
            try:
                S = tails.exact(rules, 'ab', a, N, P, init)
            except ValueError as e:
                out.append(dict(source=name, rules=list(rules), a=a, error=str(e)))
                continue
            C, L = berlekamp_massey(S)
            ok = 2 * L + 4 <= N and all(sum(C[i] * S[n - i] for i in range(L + 1)) == 0 for n in range(L, N))
            rho, ncircle, mult, roots = dominant(C)
            pred = effective_rate(rules, P)
            row = dict(source=name, rules=[r.encode('unicode_escape').decode() for r in rules], a=a,
                       order=L, recurrence_verified=ok, denominator=[str(c) for c in C],
                       dominant_modulus=rho, roots_on_circle=ncircle, multiplicity=mult, dominant_roots=roots[:max(ncircle, 1)], predicted_rate=pred,
                       finite_radius=all(x == 0 for x in S[-8:]),
                       match=(rho is None and pred == 0) or (rho is not None and abs(rho - pred) < 1e-9),
                       S_first=[str(x) for x in S[:8]])
            out.append(row)
    dest = ROOT / 'results' / 'new' / 'tails'
    (dest / 'recurrences.json').write_text(json.dumps(out, indent=1) + '\n')
    good = [r for r in out if 'error' not in r]
    lines = ['# Exact tails: minimal recurrences against the page-15 prediction', '',
             f'N = {N} terms per case, exact rationals; {len(good)} cases ({time.time() - t0:.0f} s).', '',
             f"- recurrence verified on all remaining terms (2L + 4 <= N): {sum(r['recurrence_verified'] for r in good)}/{len(good)}",
             f"- dominant modulus equals max lambda(t) over effective self-pairs: {sum(r['match'] for r in good)}/{len(good)}",
             f"- cases with S(n) = 0 eventually (finite radius): {sum(r['finite_radius'] for r in good)}",
             f"- dominant root repeated (polynomial factor), per letter: {sum(r['multiplicity'] > 1 and (r['dominant_modulus'] or 0) > 0 for r in good)}", '',
             '| source | rules | a | order | modulus | mult. | predicted | match |', '|---|---|---|---|---|---|---|---|']
    for r in good:
        mod = '—' if r['dominant_modulus'] is None else f"{r['dominant_modulus']:.6f}"
        lines.append(f"| {r['source']} | {' '.join(r['rules'])} | {r['a']} | {r['order']} | {mod} | {r['multiplicity']} | {r['predicted_rate']:.6f} | {'yes' if r['match'] else 'NO'} |")
    # Page 15 draws the prepended letter with full support: the rate is the max over letters.
    by = {}
    for r in good:
        by.setdefault((r['source'], tuple(r['rules'])), []).append(r)
    agg = []
    for (src, rules), rows in by.items():
        mods = [r['dominant_modulus'] or 0.0 for r in rows]
        top = max(mods)
        mult = max((r['multiplicity'] for r in rows if (r['dominant_modulus'] or 0.0) == top and top > 0), default=0)
        circ = max((r['roots_on_circle'] for r in rows if (r['dominant_modulus'] or 0.0) == top and top > 0), default=0)
        pred = rows[0]['predicted_rate']
        agg.append(dict(source=src, rules=list(rules), rate=top, multiplicity=mult, roots_on_circle=circ, predicted=pred,
                        match=abs(top - pred) < 1e-9))
    (dest / 'by_dictionary.json').write_text(json.dumps(agg, indent=1) + '\n')
    lines[7:7] = ['', f"Letter drawn with full support (max over the prepended letter): "
                  f"{sum(r['match'] for r in agg)}/{len(agg)} dictionaries match the predicted rate; "
                  f"{sum(r['multiplicity'] > 1 for r in agg)} have a repeated dominant root (polynomial factor) and "
                  f"{sum(r['roots_on_circle'] > r['multiplicity'] for r in agg)} have several distinct roots on the dominant circle.", '']
    for r in agg:
        if not r['match']:
            lines.insert(10, f"- MISMATCH {r['source']} {' '.join(r['rules'])}: rate {r['rate']:.6f}, predicted {r['predicted']:.6f}")
    (dest / 'summary.md').write_text('\n'.join(lines) + '\n')
    print('\n'.join(lines[:14]))
    for r in good:
        if not r['match'] or not r['recurrence_verified']:
            print('CHECK', r['source'], r['rules'], r['a'], r['order'], r['dominant_modulus'], r['multiplicity'], r['predicted_rate'])


if __name__ == '__main__':
    main()
