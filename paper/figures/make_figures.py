"""Figures for the manuscript (static, light surface; palette: dataviz reference slots).
Run: /home/user/.venv-origin/bin/python -B paper/figures/make_figures.py"""
import json, sys
from fractions import Fraction as F
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'src'))
from originlab import frontier as fr  # noqa: E402
from originlab.route import fast_profile  # noqa: E402

S = ['#257de0', '#f47230', '#00b894', '#f2a600', '#ee7fac']
TEXT, TEXT2, GRID = '#191919', '#666666', '#e6e6e6'
OUT = Path(__file__).parent
plt.rcParams.update({'font.size': 9, 'axes.edgecolor': TEXT2, 'axes.labelcolor': TEXT, 'xtick.color': TEXT2,
                     'ytick.color': TEXT2, 'axes.grid': True, 'grid.color': GRID, 'grid.linewidth': 0.6,
                     'axes.spines.top': False, 'axes.spines.right': False, 'legend.frameon': False,
                     'svg.fonttype': 'none', 'font.family': 'DejaVu Sans'})


def save(fig, name):
    fig.tight_layout()
    fig.savefig(OUT / f'{name}.svg')
    fig.savefig(OUT / f'{name}.png', dpi=220)
    plt.close(fig)


def profiles():
    fig, ax = plt.subplots(figsize=(4.6, 2.7))
    n, b = 512, 8
    for i, a in enumerate((F(0), F(1, 4), F(1, 2))):
        d = fast_profile(fr.edge_plan(n, b, a), fr.edge_plan(n + 1, b, a))
        ax.plot([k / n for k in range(n + 1)], [x / n for x in d], color=S[i], lw=1.0, alpha=0.55)
        t = [k / 200 for k in range(201)]
        ax.plot(t, [float(fr.edge_profile(x, a)) for x in t], color=S[i], lw=2, label=f'α = {float(a):g}')
    ax.set_xlabel('relative cursor position k / n')
    ax.set_ylabel('lost fraction D(k) / n')
    ax.legend(loc='upper center', ncol=3, fontsize=8)
    ax.set_ylim(0, 0.56)
    save(fig, 'fig_profiles')


def frontier():
    fig, ax = plt.subplots(figsize=(4.6, 2.7))
    b = 8
    cs = [F(1, 8) + F(i, 400) * F(7, 8) for i in range(401)]
    for j, M in enumerate((1, 2, 4)):
        ax.plot([float(c) for c in cs], [float(fr.asymptotic(b, c, M)['mean']) for c in cs], color=S[j], lw=2,
                label=f'lower bound, M = {M}')
    n = 4096
    pts = []
    for a in (F(0), F(1, 8), F(1, 4), F(3, 8), F(1, 2), F(5, 8), F(3, 4), F(7, 8)):
        x, y = fr.edge_plan(n, b, a), fr.edge_plan(n + 1, b, a)
        d = fast_profile(x, y)
        pts.append((len(x) / n, sum(d) / (n + 1) / n))
    ax.plot(*zip(*pts), linestyle='none', marker='o', ms=5, color=S[0], markeredgecolor='white', mew=1,
            label='edge plan, n = 4096')
    ax.set_xlabel('tokens per byte c (b = 8)')
    ax.set_ylabel('mean D / n')
    ax.legend(fontsize=8)
    save(fig, 'fig_frontier')


def sessions():
    rows = json.loads((ROOT / 'results/new/sessions/sessions.json').read_text())
    fig, ax = plt.subplots(figsize=(4.6, 2.7))
    style = {'left': (S[1], 'left greedy (canonical)'), 'center': (S[0], 'simple centre (canonical)'),
             'btree': (S[2], 'B-tree (stateful)')}
    for key, (col, lab) in style.items():
        pts = [(r['n0'], r['mean_D']) for r in rows if r['policy'] == key]
        ax.plot(*zip(*pts), color=col, lw=2, marker='o', ms=5, markeredgecolor='white', mew=1, label=lab)
    from originlab.session import interior_bound_rate
    pts = []
    for r in rows:
        if r['policy'] == 'btree':
            n = 2 * r['n0']
            pts.append((r['n0'], float(interior_bound_rate(n, round(r['final_rate'] * n)))))
    ax.plot(*zip(*pts), color=TEXT2, lw=1.2, ls='--', label='bound for any policy at the B-tree rate')
    ax.set_xscale('log', base=2)
    ax.set_yscale('log')
    ax.set_xlabel('initial run length n₀ (run grows to 2n₀)')
    ax.set_ylabel('mean D per edit (bytes)')
    ax.legend(fontsize=7.5, loc='lower right', bbox_to_anchor=(1.0, 0.11))
    save(fig, 'fig_sessions')


if __name__ == '__main__':
    profiles()
    frontier()
    sessions()
    print('figures written')
