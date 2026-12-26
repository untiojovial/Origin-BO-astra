"""Adversarial comparison (task 4): left, simple centre, pilot menu route, the
complete policy space and per-transition oracles, under three gap laws.

Exploratory. E1 uses the pilot audit widths, which are already observed; it
asks how much any policy with the same tokens per width could gain over the
simple centre on those widths. E2 and E3 use synthetic consecutive widths.
Writes results/new/adversarial/{e1,e2,e3}.json and summary.md.
Run: python3 -B experiments/adversarial/run.py [--quick]
"""
import json, sys, time
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'src'))
from originlab import policies as po, route as rt, oracle as orc  # noqa: E402

PARTS = (1, 2, 4, 8, 16)                  # pilot vocabulary of space runs
HIST = {4: 25, 8: 85, 12: 55, 16: 14, 20: 1}
QUICK = '--quick' in sys.argv
OUT = ROOT / 'results' / 'new' / 'adversarial'


def cost(x, y, dist):
    return rt.expected_cost(tuple(x), tuple(y), dist)


def full_pair(n, Tn, Tn1, dist):
    """min over x (n, Tn tokens) and y (n+1, Tn1 tokens) of E[D], via the oracle."""
    p = rt.GAPS[dist](n)
    best = None
    for x in po.compositions_k(n, Tn, PARTS):
        try:
            v, y = orc.best_new(x, p, PARTS, tokens=Tn1)
        except ValueError:
            continue
        if best is None or v < best[0]:
            best = (v, x, y)
    return float(best[0]), best[1], best[2]


def e1():
    bridge = json.loads((ROOT / 'results' / 'bridge.json').read_text())
    out = {}
    for b in (2, 4, 8, 16):
        T = lambda n: len(po.left(n, b))
        fixed = [tuple(x) for x in bridge['paths']['fixed' + str(b)]['plan']]
        for dist in rt.GAPS:
            row = {k: 0.0 for k in ('left', 'center', 'pilot_route', 'menu_pair', 'full_pair')}
            detail = {}
            for n, c in HIST.items():
                menu_x = [x for x in po.menu(n) if len(x) == T(n)]
                menu_y = [y for y in po.menu(n + 1) if len(y) == T(n + 1)]
                vals = dict(left=cost(po.left(n, b), po.left(n + 1, b), dist),
                            center=cost(po.center(n, b), po.center(n + 1, b), dist),
                            pilot_route=cost(fixed[n], fixed[n + 1], dist),
                            menu_pair=min(cost(x, y, dist) for x in menu_x for y in menu_y))
                vals['full_pair'], bx, by = full_pair(n, T(n), T(n + 1), dist)
                for k, v in vals.items():
                    row[k] += c * v / sum(HIST.values())
                detail[n] = dict(vals, full_pair_plan=[bx, by], center_plan=[po.center(n, b), po.center(n + 1, b)])
            out[f'b{b}_{dist}'] = dict(mean_D=row, per_width=detail)
    return out


def e2():
    out = {}
    for b in (2, 4, 8):
        W = 12 if (b == 2 or QUICK) else 20
        T = lambda n: len(po.left(n, b))
        widths = list(range(0, W + 1))
        full = [tuple(po.compositions_k(n, T(n), PARTS)) for n in widths]
        menu = [tuple(x for x in po.menu(n) if len(x) == T(n)) for n in widths]
        w = [0] + [1] * (W - 1)          # transitions n -> n+1 for n = 1..W-1
        for dist in rt.GAPS:
            score = lambda plan: sum(wi * cost(x, y, dist) for wi, x, y in zip(w, plan, plan[1:])) / sum(w)
            res = dict(left=score([po.left(n, b) for n in widths]),
                       center=score([po.center(n, b) for n in widths]))
            t0 = time.process_time()
            plan_m, v_m = rt.layered(menu, w, 0, dist)
            res['menu_route'] = v_m / sum(w)
            plan_f, v_f = rt.layered(full, w, 0, dist)
            res['full_route'] = v_f / sum(w)
            res['pairwise_bound'] = sum(full_pair(n, T(n), T(n + 1), dist)[0] for n in range(1, W)) / sum(w)
            res['cpu_s'] = time.process_time() - t0
            res['full_route_plan'] = plan_f
            res['states_full'] = sum(map(len, full))
            out[f'b{b}_{dist}_W{W}'] = res
    return out


def e3():
    W = 12 if QUICK else 16
    widths = list(range(0, W + 1))
    w = [0] + [1] * (W - 1)
    out = {'policies': {}, 'menu_route': {}, 'bound': {}}
    for dist in rt.GAPS:
        def score(plan):
            d = sum(wi * cost(x, y, dist) for wi, x, y in zip(w, plan, plan[1:])) / sum(w)
            t = sum(wi * len(x) for wi, x in zip(w, plan)) / sum(w)
            return dict(tokens_per_line=t, mean_D=d)
        pol = {}
        for b in (2, 4, 8, 16):
            for name, f in (('left', po.left), ('center', po.center), ('half', po.half)):
                pol[f'{name}{b}'] = score([f(n, b) for n in widths])
        pol['units'] = score([po.units(n) for n in widths])
        out['policies'][dist] = pol
        menus = [po.menu(n) for n in widths]
        route = {}
        for lam in (0, 0.25, 0.5, 0.75, 1, 1.5, 2, 3, 4, 8):
            plan, _ = rt.layered(menus, w, lam, dist)
            route[str(lam)] = score(plan)
        out['menu_route'][dist] = route
        # lower bound for every consistent policy: sum_n min_x [lam |x| + min_y E D(x, y)]
        g = {}
        for n in range(1, W):
            p = rt.GAPS[dist](n)
            g[n] = [(len(x), float(orc.best_new_free(x, p, PARTS))) for x in po.compositions(n, PARTS)]
        bound = {}
        for lam in (0, 0.25, 0.5, 0.75, 1, 1.5, 2, 3, 4, 8):
            picks = [min(g[n], key=lambda t: lam * t[0] + t[1]) for n in range(1, W)]
            bound[str(lam)] = dict(tokens_per_line=sum(t for t, _ in picks) / (W - 1),
                                   mean_D=sum(d for _, d in picks) / (W - 1))
        out['bound'][dist] = bound
    return out


def fmt(x):
    return f'{x:.3f}'


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    r1 = e1(); (OUT / 'e1_pilot_widths.json').write_text(json.dumps(r1, indent=1, default=list) + '\n')
    r2 = e2(); (OUT / 'e2_consecutive.json').write_text(json.dumps(r2, indent=1, default=list) + '\n')
    r3 = e3(); (OUT / 'e3_tradeoff.json').write_text(json.dumps(r3, indent=1, default=list) + '\n')
    lines = ['# Adversarial comparison (exploratory)', '',
             f'Generated by `experiments/adversarial/run.py{" --quick" if QUICK else ""}` in {time.time() - t0:.0f} s.', '',
             '## E1 · pilot audit widths, equal tokens per width', '',
             'Mean D per indented line (bytes). `full_pair` is the best pair of segmentations with the same',
             'token counts among all compositions with parts {1,2,4,8,16}; widths 4, 8, 12, 16, 20 are not',
             'adjacent, so it is also the best consistent policy for this evaluation set.', '',
             '| b | gaps | left | centre | pilot route | best menu pair | best of all |', '|---|---|---|---|---|---|---|']
    for key, v in r1.items():
        b, dist = key.split('_')
        m = v['mean_D']
        lines.append(f"| {b[1:]} | {dist} | {fmt(m['left'])} | {fmt(m['center'])} | {fmt(m['pilot_route'])} | {fmt(m['menu_pair'])} | {fmt(m['full_pair'])} |")
    lines += ['', '## E2 · consecutive widths 1..W, equal tokens, consistent policies', '',
              '| setting | left | centre | menu route | full route | pairwise bound |', '|---|---|---|---|---|---|']
    for key, v in r2.items():
        lines.append(f"| {key} | {fmt(v['left'])} | {fmt(v['center'])} | {fmt(v['menu_route'])} | {fmt(v['full_route'])} | {fmt(v['pairwise_bound'])} |")
    lines += ['', '## E3 · tokens against D, widths 1..16 (uniform weights)', '',
              'See e3_tradeoff.json: fixed policies, the menu route for a sweep of the token price, and a',
              'lower envelope valid for every consistent policy (per-transition oracle).', '']
    for dist in r3['bound']:
        lines.append(f'### gaps: {dist}')
        lines.append('')
        lines.append('| λ | route tokens | route D | bound tokens | bound D |')
        lines.append('|---|---|---|---|---|')
        for lam, rv in r3['menu_route'][dist].items():
            bv = r3['bound'][dist][lam]
            lines.append(f"| {lam} | {fmt(rv['tokens_per_line'])} | {fmt(rv['mean_D'])} | {fmt(bv['tokens_per_line'])} | {fmt(bv['mean_D'])} |")
        lines.append('')
    (OUT / 'summary.md').write_text('\n'.join(lines) + '\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
