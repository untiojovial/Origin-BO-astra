"""Exhaustive minimum of sum_k D(k) over all (P, Q) for n <= 8, against the mean bound.
Writes results/new/theory/tightness.json."""
import json, sys
from fractions import Fraction as F
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'src'))
from originlab import frontier as fr  # noqa: E402
from originlab.policies import compositions  # noqa: E402
from originlab.route import fast_profile  # noqa: E402

rows = []
for n in range(1, 9):
    best = {}
    for old in compositions(n, tuple(range(1, n + 1))):
        s = fr.singles(old)
        for new in compositions(n + 1, tuple(range(1, n + 2))):
            tot = sum(fast_profile(old, new))
            if s not in best or tot < best[s][0]:
                best[s] = (tot, old, new)
    for s, (tot, old, new) in sorted(best.items()):
        bound = fr.mean_bound(n, s) * (n + 1)
        rows.append(dict(n=n, s=s, min_sum_D=tot, bound_sum=str(bound), slack_bytes=str(tot - bound),
                         argmin_old=old, argmin_new=new))
(ROOT / 'results/new/theory').mkdir(parents=True, exist_ok=True)
(ROOT / 'results/new/theory/tightness.json').write_text(json.dumps(rows, indent=1) + '\n')
print('max slack (bytes summed over gaps):', max(F(r['slack_bytes']) for r in rows))
