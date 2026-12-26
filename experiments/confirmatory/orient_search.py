"""Equal-compute study (PROTOCOL.md section 7): orientation search on the new corpus.

prepare: score every orientation plan of the trained BPE on dev lines with the
         pilot loss J, then run random search, the one-bit-flip sweep and the
         AxisForgeBO GP with 4, 8 and 16 evaluations and 64 seeds, timing each.
confirm: score the plans chosen at 16 evaluations on confirm lines, once.
Run: /home/user/.venv-origin/bin/python -B experiments/confirmatory/orient_search.py prepare|confirm
"""
import hashlib, json, sys, time
from itertools import product
from pathlib import Path
from statistics import mean

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'experiments' / 'confirmatory'))
sys.path.insert(0, str(ROOT / 'src'))
import orders, measure, search as proto_search  # noqa: E402  (prototype, read only)
assert Path(proto_search.__file__).resolve() == ROOT / 'src' / 'search.py'
from originlab import fastbpe as fb  # noqa: E402
from analyze import corpus, load_rules, OUT, SEED, log_run  # noqa: E402

AXIS = Path('/home/user/untiojovial/axisforge3d/axisforge_bo')
MAXLINES = 20000


def sample(split):
    lines = [s for d in corpus(split).values() for s in d['lines']]
    lines.sort(key=lambda s: hashlib.sha256(s.encode('latin1')).hexdigest())
    return lines[:MAXLINES]


def plans(rules):
    idx = orders.selfpairs(rules)[:8]
    for code in product('LR', repeat=len(idx)):
        yield ''.join(code), sum(1 << j for j, z in zip(idx, code) if z == 'R'), idx


def metrics(lines, rules, mask, length):
    """Batched version of measure.metrics (same definitions)."""
    a = fb.encode_batch(lines, rules, mask)
    b = fb.encode_batch([' ' + s for s in lines], rules, mask)
    c = fb.encode_batch([s + s[-1] for s in lines], rules, mask)
    left, right, toks = [], [], 0
    for s, ea, eb, ec in zip(lines, a, b, c):
        ca, cb, cc = fb.cuts(length(ea)), fb.cuts(length(eb)), fb.cuts(length(ec))
        toks += len(ea)
        left.append(min(ca & {i - 1 for i in cb}))
        right.append(len(s) - max(ca & cc))
    rate = toks / sum(map(len, lines))
    tail = mean(r >= 8 for r in left + right)
    avg = mean(left + right)
    return dict(rate=rate, p8=tail, mean=avg, loss=rate + 0.20 * tail + 0.01 * avg)


def table(lines, rules):
    length = fb.Lengths(rules)
    out = {}
    for code, mask, idx in plans(rules):
        out[code] = metrics(lines, rules, mask, length)
    return out, idx


def run_methods(table_):
    codes = list(table_)
    y = np.array([table_[c]['loss'] for c in codes])
    k = len(codes[0])
    X = np.array([[float(z == 'R') for z in c] for c in codes])
    gp = proto_search.loadmod(AXIS, 'models')
    ei = proto_search.loadmod(AXIS, 'acquisitions').expected_improvement
    N = len(codes)
    budget = min(16, N)

    def bo(start):
        seen = list(start)
        for _ in range(len(start), budget):
            vals = y[seen]
            z = (vals - vals.mean()) / max(vals.std(), 1e-9)
            model = gp.ExactGP(gp.StationaryKernel(length_scale=1.5, kind='matern52'))
            model.fit(X[seen], z)
            mu, var = model.predict(X)
            scores = ei(mu, var, z.min())
            scores[seen] = -np.inf
            seen.append(int(scores.argmax()))
        return seen

    def flips():
        idx, order = 0, [0]
        for j in range(k - 1, -1, -1):
            t = idx ^ (1 << j)
            order.append(t)
            if y[t] < y[idx]:
                idx = t
        return order

    runs, cpu = {}, {'random': 0.0, 'gp': 0.0, 'flips': 0.0}
    for seed in range(64):
        t0 = time.process_time()
        order = [0] + list(map(int, np.random.default_rng(seed).permutation(np.arange(1, N))[:budget - 1]))
        cpu['random'] += time.process_time() - t0
        t0 = time.process_time()
        g = bo(order[:4])
        cpu['gp'] += time.process_time() - t0
        runs[seed] = dict(random=order, gp=g)
    t0 = time.process_time()
    fl = flips()
    cpu['flips'] = (time.process_time() - t0) * 64
    summary = {}
    for name in ('random', 'gp', 'flips'):
        for t in (4, 8, 16):
            picks = [(fl if name == 'flips' else v[name])[:t] for v in runs.values()]
            gaps = [float(y[p].min() - y.min()) for p in picks]
            summary[f'{name}@{t}'] = dict(mean_gap=mean(gaps), hits=sum(abs(g) < 1e-12 for g in gaps))
    chosen = {name: [codes[min((fl if name == 'flips' else v[name])[:budget], key=lambda i: y[i])] for v in runs.values()]
              for name in ('random', 'gp', 'flips')}
    return dict(k=k, plans=N, optimum=codes[int(y.argmin())], optima=int(np.sum(np.abs(y - y.min()) < 1e-12)),
                unique_scores=len(set(y.round(15))), summary=summary, cpu_s_64_seeds=cpu,
                exhaustive_evaluations=N, chosen_at_16=chosen, runs=runs, flips=fl)


def check_against_prototype(lines, rules):
    parts = orders.alphabet(rules)
    sub = lines[:300]
    for code, mask, _ in list(plans(rules))[:3]:
        want = measure.metrics(sub, rules, mask, parts)
        got = metrics(sub, rules, mask, fb.Lengths(rules))
        for key in ('rate', 'p8', 'mean', 'loss'):
            assert abs(want[key if key != 'p8' else 'p8'] - got[key]) < 1e-12, (code, key)


def prepare():
    rules = load_rules(256)
    dev = sample('dev')
    check_against_prototype(dev, rules)
    t0 = time.process_time()
    tab, idx = table(dev, rules)
    table_cpu = time.process_time() - t0
    res = run_methods(tab)
    res.update(selfpairs=[[i, orders.alphabet(rules)[rules[i][0]]] for i in idx], dev_lines=len(dev),
               table_cpu_s=table_cpu, table=tab)
    (OUT / 'search_dev.json').write_text(json.dumps(res, indent=1) + '\n')
    print(json.dumps({k: v for k, v in res.items() if k not in ('runs', 'table', 'chosen_at_16')}, indent=1))


def confirm():
    rules = load_rules(256)
    dev = json.loads((OUT / 'search_dev.json').read_text())
    lines = sample('confirm')
    tab, _ = table(lines, rules)
    best = min(v['loss'] for v in tab.values())
    out = dict(confirm_lines=len(lines), confirm_optimum=min(tab, key=lambda c: tab[c]['loss']), methods={})
    for name, codes in dev['chosen_at_16'].items():
        losses = [tab[c]['loss'] for c in codes]
        out['methods'][name] = dict(mean_confirm_J=mean(losses), mean_regret=mean(x - best for x in losses),
                                    distinct_plans=len(set(codes)))
    out['canonical_LLLLLLLL'] = tab['L' * dev['k']]
    out['table'] = tab
    (OUT / 'search_confirm.json').write_text(json.dumps(out, indent=1) + '\n')
    print(json.dumps({k: v for k, v in out.items() if k != 'table'}, indent=1))


if __name__ == '__main__':
    stage = sys.argv[1]
    try:
        prepare() if stage == 'prepare' else confirm()
        log_run('search-' + stage, 'ok')
    except Exception as e:
        log_run('search-' + stage, 'failed', dict(error=repr(e)))
        raise
