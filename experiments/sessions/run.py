"""Many successive insertions into one run (synthetic, uniform gaps).

Compares stateless canonical policies (left, simple centre, edge plan with
alpha = 0) with stateful policies that keep their own segmentation (B-tree
lengths in [b/2, b]; units only). Reports mean D per edit and the final
tokens per byte, with the interior bound sum l(l-1)/(n+1) that binds every
policy, stateful or not. Writes results/new/sessions/sessions.json.
"""
import json, sys
from fractions import Fraction as F
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'src'))
from originlab import session as se, policies as po, frontier as fr  # noqa: E402

B = 8
SEEDS = range(8)
out = []
for n0 in (64, 256, 1024):
    steps = n0                          # the run doubles
    pols = {'left': lambda n: po.left(n, B), 'center': lambda n: po.center(n, B),
            'edge': lambda n: fr.edge_plan(n, B, 0)}
    for name, pol in pols.items():
        runs = [se.run_session(n0, steps, s, 'canonical', policy=pol) for s in SEEDS]
        out.append(dict(n0=n0, policy=name, state='canonical', mean_D=mean(d for r in runs for _, _, d, _ in r),
                        mean_D_over_n=mean(d / (n + 0.0) for r in runs for n, _, d, _ in r),
                        final_rate=mean(r[-1][3] / (n0 + steps) for r in runs)))
    for name in ('btree', 'units'):
        runs = [se.run_session(n0, steps, s, name, b=B) for s in SEEDS]
        out.append(dict(n0=n0, policy=name, state='stateful', mean_D=mean(d for r in runs for _, _, d, _ in r),
                        mean_D_over_n=mean(d / (n + 0.0) for r in runs for n, _, d, _ in r),
                        final_rate=mean(r[-1][3] / (n0 + steps) for r in runs)))
    T = (n0 + steps) // B
    out.append(dict(n0=n0, policy='interior bound at rate 1/b', state='any',
                    mean_D=float(se.interior_bound_rate(n0 + steps, T)), final_rate=1 / B))
dest = ROOT / 'results' / 'new' / 'sessions'
(dest / 'sessions.json').write_text(json.dumps(out, indent=1) + '\n')
print('| n0 -> 2 n0 | policy | state | mean D per edit | D / n | final tokens/byte |')
print('|---|---|---|---|---|---|')
for r in out:
    print(f"| {r['n0']} | {r['policy']} | {r['state']} | {r['mean_D']:.2f} | {r.get('mean_D_over_n', float('nan')):.3f} | {r['final_rate']:.3f} |")
