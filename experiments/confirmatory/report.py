"""Summary tables and figure for the confirmatory study.
Reads results/confirmatory/*.json(l); writes results/confirmatory/summary.md and
paper/figures/fig_confirm.{svg,png}.
Run: /home/user/.venv-origin/bin/python -B experiments/confirmatory/report.py
"""
import json
from pathlib import Path
from statistics import mean, median

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'results' / 'confirmatory'
FIG = ROOT / 'paper' / 'figures'
S = ['#257de0', '#f47230', '#00b894']
TEXT2, GRID = '#666666', '#e6e6e6'
plt.rcParams.update({'font.size': 9, 'axes.edgecolor': TEXT2, 'xtick.color': TEXT2, 'ytick.color': TEXT2,
                     'axes.grid': True, 'grid.color': GRID, 'grid.linewidth': 0.6, 'axes.spines.top': False,
                     'axes.spines.right': False, 'svg.fonttype': 'none', 'font.family': 'DejaVu Sans'})


def load():
    prim = json.loads((OUT / 'primary.json').read_text())
    projs = [json.loads(l) for l in (OUT / 'confirm_projects.jsonl').read_text().splitlines()]
    projs = [p for p in projs if 'isolated' in p]
    return prim, projs


def f(x, d=3):
    return '—' if x is None else f'{x:.{d}f}'


def pooled(projs, getter):
    vals = [getter(p) for p in projs]
    vals = [v for v in vals if v is not None]
    return mean(vals) if vals else None


def iso(p, name, law='uniform', key='meanD'):
    return p['isolated'][name][law][key]


def tables(prim, projs):
    L = ['# Confirmatory study: results', '',
         f"Projects analysed: {prim['projects']} ({prim['python']} Python, {prim['rust']} Rust). "
         'Unit insertion of one space at a uniform gap of the leading indentation (widths 1-32), '
         'mean over lines per project, then over projects.', '']
    h = prim['H1']
    L += ['## Primary hypothesis H1 (route8 − centre8, equal tokens)', '',
          f"- mean difference {f(h['mean'])} bytes per edit; 90% CI [{f(h['ci90'][0])}, {f(h['ci90'][1])}]; "
          f"95% CI [{f(h['ci95'][0])}, {f(h['ci95'][1])}]; bootstrap 95% [{f(h['bootstrap95'][0])}, {f(h['bootstrap95'][1])}]",
          f"- SD {f(h['sd'])}; projects with exactly zero difference: {h['zero_differences']}",
          f"- one-sided p (route better): {h['p_superiority']:.3g}; margin ±{h['margin']}",
          f"- equivalent (90% CI inside ±δ): **{h['equivalent']}**; materially superior: **{h['materially_superior']}**",
          f"- Python: {json.dumps(prim['H1_pypi'])}; Rust: {json.dumps(prim['H1_crates'])}", '']
    s = prim['S1']
    L += ['## Key secondary S1 (1 − centre4/left4)', '',
          f"- projects {s['projects']}; mean relative reduction {f(s['mean'])}; 95% CI [{f(s['ci95'][0])}, {f(s['ci95'][1])}]; "
          f"bootstrap [{f(s['bootstrap95'][0])}, {f(s['bootstrap95'][1])}]; one-sided p {s['p_greater_than_0']:.3g}",
          f"- Python: {json.dumps(prim['S1_pypi'])}; Rust: {json.dumps(prim['S1_crates'])}", '']
    # frontier table: tokens vs D, all policies, uniform law
    L += ['## Descriptive: all policies (mean over projects)', '',
          '| policy | mean D (uniform) | start | end | edges | Pr[D≥8] | mean worst |', '|---|---|---|---|---|---|---|']
    names = ['units'] + [f'{n}{b}' for b in (2, 4, 8, 16) for n in ('left', 'right', 'centre', 'route')] + ['best4', 'best8', 'best16']
    for n in names:
        row = [pooled(projs, lambda p, law=law: iso(p, n, law)) for law in ('uniform', 'start', 'end', 'edges')]
        p8 = pooled(projs, lambda p: iso(p, n, 'uniform', 'p8'))
        wr = pooled(projs, lambda p: iso(p, n, 'uniform', 'worst'))
        L.append(f'| {n} | ' + ' | '.join(f(x) for x in row) + f' | {f(p8)} | {f(wr)} |')
    for tag in ('native256', 'native1024'):
        row = [pooled(projs, lambda p, law=law: p[tag][law]) for law in ('uniform', 'start', 'end', 'edges')]
        L.append(f'| {tag} (whole line) | ' + ' | '.join(f(x) for x in row) +
                 f" | {f(pooled(projs, lambda p: p[tag]['uniform_p8']))} | {f(pooled(projs, lambda p: p[tag]['worst']))} |")
    L += ['', '## Tokens (sum over confirm projects, per byte of code)', '']
    tb = sum(p['bytes'] for p in projs)
    L.append(f"- native BPE 256: {sum(p['native256_tokens'] for p in projs) / tb:.4f}; native BPE 1024: {sum(p['native1024_tokens'] for p in projs) / tb:.4f}")
    for k in ('left4', 'left8', 'left16', 'units'):
        L.append(f"- isolated indentation with {k} (+ BPE 256 on the rest): {sum(p['isolated_tokens'][k] for p in projs) / tb:.4f}")
    L.append(f"- share of code bytes in leading spaces: {sum(p['lead_bytes'] for p in projs) / tb:.4f}")
    L += ['', '## Fragments and contiguous window (native BPE 256, run edits, uniform gaps)', '',
          f"- mean invalidated fragments {f(pooled(projs, lambda p: p['native256']['frags']))}; mean window {f(pooled(projs, lambda p: p['native256']['window']))} bytes", '']
    st = [p for p in projs if 'soft_tab' in p]
    L += ['## Soft tab (4 spaces at aligned gaps)', '', '| policy | mean D |', '|---|---|']
    for k in ('left4', 'centre4', 'route4', 'left8', 'centre8', 'route8', 'units', 'native256'):
        L.append(f"| {k} | {f(mean(p['soft_tab'][k] for p in st))} |")
    L += ['', '## Parity of the old width (uniform gaps)', '', '| policy | even widths | odd widths |', '|---|---|---|']
    for k in ('left4', 'centre4', 'route4', 'left8', 'centre8', 'route8'):
        ev = pooled(projs, lambda p: p['parity']['even'][k])
        od = pooled(projs, lambda p: p['parity']['odd'][k])
        L.append(f'| {k} | {f(ev)} | {f(od)} |')
    L.append(f"\nLines with odd width: {sum(p['parity']['odd']['lines'] for p in projs)} of {sum(p['indented'] for p in projs)}; width 9 (transition 9 → 10): {sum(p['w9'] for p in projs)} lines.")
    L += ['', '## Global and outside edits (one sampled gap per line)', '', '| model | tokenizer | mean D | share of D from run edits |', '|---|---|---|---|']
    for model in ('global', 'outside'):
        for tag in ('native256', 'centre4', 'left4'):
            L.append(f"| {model} | {tag} | {f(mean(p[model][tag]['meanD'] for p in projs))} | {f(mean(p[model][tag]['runD'] for p in projs))} |")
    L.append(f"\nShare of `global` edits that fall in a leading run: {f(mean(p['global']['in_run_share'] for p in projs))}.")
    return L


def search_section():
    p = OUT / 'search_confirm.json'
    d = json.loads((OUT / 'search_dev.json').read_text())
    L = ['', '## Equal compute: orientation search (16 evaluations, 64 seeds)', '',
         f"Dev table: {d['plans']} plans, {d['unique_scores']} distinct losses, optimum {d['optimum']}. CPU for 64 seeds: "
         + ', '.join(f'{k} {v:.3f} s' for k, v in d['cpu_s_64_seeds'].items()) + f"; full table {d['table_cpu_s']:.0f} s.", '',
         '| method | dev gap @4 | @8 | @16 | hits @16 |', '|---|---|---|---|---|']
    for m in ('random', 'gp', 'flips'):
        s = d['summary']
        L.append(f"| {m} | {s[m + '@4']['mean_gap']:.5f} | {s[m + '@8']['mean_gap']:.5f} | {s[m + '@16']['mean_gap']:.5f} | {s[m + '@16']['hits']}/64 |")
    if p.exists():
        c = json.loads(p.read_text())
        L += ['', f"Confirm ({c['confirm_lines']} lines): optimum {c['confirm_optimum']}.", '', '| method | mean confirm J | mean regret | distinct plans |', '|---|---|---|---|']
        for m, v in c['methods'].items():
            L.append(f"| {m} | {v['mean_confirm_J']:.5f} | {v['mean_regret']:.5f} | {v['distinct_plans']} |")
    return L


def engineering_section():
    p = OUT / 'engineering.json'
    if not p.exists():
        return []
    e = json.loads(p.read_text())
    L = ['', '## Engineering (incremental index)', '',
         f"Documents: {len(e['documents'])}; edits per document: {e['edits_per_document']}. Verification against full reconstruction: "
         + '; '.join(f"{k}: {v['edits_checked']} edits, {v['mismatches']} mismatches" for k, v in e['check'].items()), '',
         '| tokenizer / mode | wall p50 µs | p95 | p99 | CPU p50 µs | bytes re-read p50 | writes p50 | peak extra memory (B) |', '|---|---|---|---|---|---|---|---|']
    for k, v in e['timing'].items():
        L.append(f"| {k} | {v['wall_us']['p50']:.0f} | {v['wall_us']['p95']:.0f} | {v['wall_us']['p99']:.0f} | {v['cpu_us']['p50']:.0f} | "
                 f"{v['reread_bytes']['p50']:.0f} | {v['writes']['p50']:.0f} | {e['memory'][k]['peak_extra_bytes_mean']:.0f} |")
    L += ['', '| tokenizer | mean D | mean fragments | share with ≥ 2 fragments | mean window | mean window − D |', '|---|---|---|---|---|---|']
    for k, v in e['provenance'].items():
        L.append(f"| {k} | {v['D']['mean']:.2f} | {v['fragments']['mean']:.3f} | {v['share_two_or_more_fragments']:.3f} | {v['window']['mean']:.2f} | {v['window_minus_D']['mean']:.2f} |")
    pc = e['policy_cost']
    L += ['', f"Route table (b = 8): build {pc['route8_build_cpu_s']:.2f} s CPU once; lookup {pc['route8_lookup_us']:.3f} µs; simple centre computed on the fly {pc['centre8_compute_us']:.2f} µs; table of {pc['route_table_entries']} widths and {pc['route_table_tokens']} tokens."]
    return L


def figure(prim, projs):
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 2.7))
    ax = axes[0]
    for j, eco in enumerate(('pypi', 'crates')):
        xs = [iso(p, 'route8') - iso(p, 'centre8') for p in projs if p['eco'] == eco]
        ax.scatter(xs, [j + (i % 7 - 3) * 0.05 for i in range(len(xs))], s=14, color=S[j], edgecolor='white', linewidth=0.5,
                   label='Python' if eco == 'pypi' else 'Rust')
    h = prim['H1']
    ax.errorbar([h['mean']], [2], xerr=[[h['mean'] - h['ci95'][0]], [h['ci95'][1] - h['mean']]], fmt='o', color='#191919', ms=4, capsize=3)
    for x in (-0.25, 0.25):
        ax.axvline(x, color=TEXT2, lw=1, ls='--')
    ax.text(0.25, 2.25, 'margin ±0.25', ha='right', va='bottom', fontsize=7.5, color=TEXT2)
    ax.axvline(0, color=TEXT2, lw=0.8)
    ax.set_yticks([0, 1, 2], ['Python', 'Rust', 'mean ± 95% CI'])
    ax.set_ylim(-0.5, 2.6)
    ax.set_xlabel('route8 − centre8 (bytes per edit)')
    ax.grid(axis='y', visible=False)
    ax = axes[1]
    for j, eco in enumerate(('pypi', 'crates')):
        xs = [1 - iso(p, 'centre4') / iso(p, 'left4') for p in projs if p['eco'] == eco and iso(p, 'left4') > 0]
        ax.scatter(xs, [j + (i % 7 - 3) * 0.05 for i in range(len(xs))], s=14, color=S[j], edgecolor='white', linewidth=0.5)
    s = prim['S1']
    ax.errorbar([s['mean']], [2], xerr=[[s['mean'] - s['ci95'][0]], [s['ci95'][1] - s['mean']]], fmt='o', color='#191919', ms=4, capsize=3)
    ax.axvline(0, color=TEXT2, lw=0.8)
    ax.set_yticks([0, 1, 2], ['', '', ''])
    ax.set_ylim(-0.5, 2.6)
    ax.set_xlabel('1 − centre4 / left4')
    ax.grid(axis='y', visible=False)
    fig.tight_layout()
    fig.savefig(FIG / 'fig_confirm.svg')
    fig.savefig(FIG / 'fig_confirm.png', dpi=220)


def main():
    prim, projs = load()
    L = tables(prim, projs) + search_section() + engineering_section()
    (OUT / 'summary.md').write_text('\n'.join(L) + '\n')
    figure(prim, projs)
    print('\n'.join(L))


if __name__ == '__main__':
    main()
