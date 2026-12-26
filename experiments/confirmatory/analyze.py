"""Confirmatory analysis (PROTOCOL.md). Two stages, run in this order:

  prepare  train split -> BPE vocabularies; dev split -> route weights and plans,
           dev metrics, power analysis, orientation search (equal compute).
  confirm  confirmation split, once: H1, S1 and every descriptive result.

Run: /home/user/.venv-origin/bin/python -B experiments/confirmatory/analyze.py prepare
     /home/user/.venv-origin/bin/python -B experiments/confirmatory/analyze.py confirm
Every stage appends its command, seed, environment and exit status to
results/confirmatory/runs.jsonl.
"""
import gzip, hashlib, json, math, os, platform, random, sys, time, traceback
from collections import Counter, defaultdict
from fractions import Fraction as F
from pathlib import Path
from statistics import mean, stdev

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'src'))
import bridge  # noqa: E402  (prototype, read only)
from originlab import fastbpe as fb, linecodec as lc, policies as po, route as rt, oracle as orc  # noqa: E402

CACHE = Path(os.environ.get('ORIGIN_CACHE', '/home/user/origin-cache'))
OUT = ROOT / 'results' / 'confirmatory'
SEED = 20261226
DELTA = 0.25
BS = (2, 4, 8, 16)
LAWS = ('uniform', 'start', 'end', 'edges')
MAXW = 32
PARTS = (1, 2, 4, 8, 16)


# ---------------------------------------------------------------- data -------

def rows():
    with gzip.open(OUT / 'files.jsonl.gz', 'rt') as fh:
        for line in fh:
            yield json.loads(line)


def read_lines(sha):
    raw = (CACHE / 'files' / sha[:2] / sha).read_bytes()
    return [x.decode('latin1') for x in raw.split(b'\n') if x]


def corpus(split, kinds=('code-python', 'code-rust')):
    """{project: {'eco':..., 'family':..., 'lines': [...] }} for one split."""
    man = {p['project'] + '@' + p['ecosystem']: p for p in json.loads((OUT / 'manifest.json').read_text())['projects']}
    out = {}
    for r in rows():
        if r['split'] != split or r['excluded'] is not None or r['kind'] not in kinds:
            continue
        key = r['project'] + '@' + r['ecosystem']
        d = out.setdefault(key, dict(eco=r['ecosystem'], family=man[key]['family'], lines=[], files=0))
        d['lines'].extend(read_lines(r['sha256']))
        d['files'] += 1
    return out


def log_run(stage, status, extra=None):
    OUT.mkdir(parents=True, exist_ok=True)
    rec = dict(stage=stage, status=status, time=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
               python=platform.python_version(), seed=SEED, argv=sys.argv)
    rec.update(extra or {})
    with open(OUT / 'runs.jsonl', 'a') as fh:
        fh.write(json.dumps(rec) + '\n')


# ------------------------------------------------------------- policies ------

def gap_law(name, w):
    if name == 'uniform':
        return [F(1, w + 1)] * (w + 1)
    if name == 'start':
        return [F(1)] + [F(0)] * w
    if name == 'end':
        return [F(0)] * w + [F(1)]
    if name == 'edges':
        return rt.edges(w)
    raise ValueError(name)


LAWF = {law: [None] + [[float(x) for x in gap_law(law, w)] for w in range(1, MAXW + 1)] for law in LAWS}


def run_tables(plans):
    """Segmentation of every width 0..MAXW+1 for every run policy."""
    tab = {'units': [po.units(n) for n in range(MAXW + 2)]}
    for b in BS:
        tab[f'left{b}'] = [po.left(n, b) for n in range(MAXW + 2)]
        tab[f'right{b}'] = [po.right(n, b) for n in range(MAXW + 2)]
        tab[f'centre{b}'] = [po.center(n, b) for n in range(MAXW + 2)]
        tab[f'route{b}'] = [tuple(x) for x in plans[str(b)]]
    return tab


def run_costs(tab):
    """cost[policy][law][w] = (E[D], Pr[D >= 8], max D) for the transition w -> w+1."""
    out = {}
    for name, seg in tab.items():
        out[name] = {}
        for law in LAWS:
            row = [None]
            for w in range(1, MAXW + 1):
                d = rt.fast_profile(seg[w], seg[w + 1])
                p = gap_law(law, w)
                row.append((float(sum(pk * x for pk, x in zip(p, d))),
                            float(sum(pk for pk, x in zip(p, d) if x >= 8)), max(d)))
            out[name][law] = row
    return out


def best_costs():
    """Per-transition oracle with the left_b token counts (bound, not a policy)."""
    out = {}
    for b in (4, 8, 16):
        out[f'best{b}'] = {}
        for law in LAWS:
            row = [None]
            for w in range(1, MAXW + 1):
                p = gap_law(law, w)
                Tn, Tn1 = len(po.left(w, b)), len(po.left(w + 1, b))
                best = None
                for x in po.compositions_k(w, Tn, PARTS):
                    try:
                        v, _ = orc.best_new(x, p, PARTS, tokens=Tn1)
                    except ValueError:
                        continue
                    best = v if best is None or v < best else best
                row.append((float(best), None, None))
            out[f'best{b}'][law] = row
    return out


# ------------------------------------------------------------ prepare --------

def train_tokenizers():
    sample = {}
    for r in rows():
        if r['split'] == 'train' and r['excluded'] is None and r['kind'] in ('code-python', 'code-rust'):
            sample.setdefault(r['kind'], []).append((hashlib.sha256(r['path'].encode()).hexdigest(), r['sha256']))
    lines, used = [], {}
    for kind, files in sorted(sample.items()):
        total = 0
        for _, sha in sorted(files):
            ls = read_lines(sha)
            size = sum(map(len, ls))
            if total + size > 1_500_000:
                break
            lines.extend(ls)
            total += size
        used[kind] = total
    out = {}
    for k in (256, 1024):
        t0 = time.process_time()
        rules = fb.train(lines, k)
        out[k] = rules
        (OUT / f'tokenizer_{k}.json').write_text(json.dumps(dict(
            merges=k, sample_bytes=used, cpu_s=time.process_time() - t0,
            rules=[[ord(c) for c in p] for p in rules])) + '\n')
        print('trained', k, 'merges in', round(time.process_time() - t0, 1), 's', flush=True)
    return out


def load_rules(k):
    return tuple(''.join(map(chr, p)) for p in json.loads((OUT / f'tokenizer_{k}.json').read_text())['rules'])


def route_plans(dev):
    freq = Counter(lc.lead(s) for d in dev.values() for s in d['lines'])
    w = [1 + freq[n] for n in range(MAXW + 1)]
    layers = [bridge.menus(n) for n in range(MAXW + 2)]
    plans = {}
    for b in BS:
        fixed = [tuple(x for x in layer if len(x) == len(bridge.greedy(n, b))) for n, layer in enumerate(layers)]
        plan, value = bridge.path(fixed, w, 0)
        plans[str(b)] = [list(x) for x in plan]
    (OUT / 'route_plans.json').write_text(json.dumps(dict(weights=w, plans=plans), indent=1) + '\n')
    return plans


def project_metrics(lines, eco, costs, rules256, rules1024, rng, full=True):
    """All per-project metrics. Lines are code lines of one project."""
    ind = [s for s in lines if 1 <= lc.lead(s) <= MAXW and len(s) > lc.lead(s)]
    hist = Counter(lc.lead(s) for s in ind)
    res = dict(eco=eco, lines=len(lines), indented=len(ind), bytes=sum(map(len, lines)),
               lead_bytes=sum(lc.lead(s) for s in lines), width_hist={str(k): v for k, v in sorted(hist.items())})
    if not ind:
        return res
    n = len(ind)
    # isolated run policies (depend on the width only)
    iso = {}
    for name, laws in costs.items():
        iso[name] = {}
        for law, row in laws.items():
            iso[name][law] = dict(
                meanD=sum(c * row[w][0] for w, c in hist.items()) / n,
                p8=None if row[1][1] is None else sum(c * row[w][1] for w, c in hist.items()) / n,
                worst=None if row[1][2] is None else sum(c * row[w][2] for w, c in hist.items()) / n)
    res['isolated'] = iso
    par = {}
    for parity in (0, 1):
        sub = {w: c for w, c in hist.items() if w % 2 == parity}
        m = sum(sub.values())
        par['even' if parity == 0 else 'odd'] = dict(lines=m, **{
            name: sum(c * costs[name]['uniform'][w][0] for w, c in sub.items()) / m if m else None
            for name in ('left4', 'centre4', 'route4', 'left8', 'centre8', 'route8', 'units')})
    res['parity'] = par
    res['w9'] = hist.get(9, 0)
    if not full:
        return res
    # native BPE on whole lines, unit insertion anywhere in the run (same edited text)
    for tag, rules in (('native256', rules256), ('native1024', rules1024)):
        codec = lc.Native(rules)
        olds = codec.batch(ind)
        news = codec.batch([' ' + s for s in ind])
        acc = defaultdict(float)
        for s, old, new in zip(ind, olds, news):
            w = lc.lead(s)
            prof = rt.fast_profile(old, new)[:w + 1]
            for law in LAWS:
                p = LAWF[law][w]
                acc[law] += sum(pk * x for pk, x in zip(p, prof))
                acc[law + '_p8'] += sum(pk for pk, x in zip(p, prof) if x >= 8)
            acc['worst'] += max(prof)
            fr = [lc.edit_loss(old, new, k)[1:] for k in range(w + 1)]
            acc['frags'] += mean(f for f, _ in fr)
            acc['window'] += mean(x for _, x in fr)
        res[tag] = {k: v / n for k, v in acc.items()}
        res[tag + '_tokens'] = sum(len(x) for x in codec.batch(lines))
    # tokens under isolation (rest of the line by BPE 256)
    rest = sum(len(x) for x in lc.Native(rules256).batch([s[lc.lead(s):] for s in lines if len(s) > lc.lead(s)]))
    res['isolated_tokens'] = {f'{name}': rest + sum(len(po.left(lc.lead(s), b)) if name.startswith(('left', 'centre', 'right', 'route')) else lc.lead(s)
                                                     for s in lines if len(s) > lc.lead(s))
                              for name, b in (('left4', 4), ('left8', 8), ('left16', 16), ('units', 1))}
    # soft tab: four spaces at aligned gaps, widths multiple of 4 up to 28 (tables end at 33)
    st = [s for s in ind if lc.lead(s) % 4 == 0 and lc.lead(s) <= MAXW - 4]
    if st:
        soft = {}
        for name in ('left4', 'centre4', 'route4', 'left8', 'centre8', 'route8', 'units'):
            seg = costs_tab[name]
            soft[name] = mean(mean(rt.block_profile(seg[lc.lead(s)], seg[lc.lead(s) + 4], 4)[k]
                                   for k in range(0, lc.lead(s) + 1, 4)) for s in st)
        codec = lc.Native(rules256)
        olds, news = codec.batch(st), codec.batch(['    ' + s for s in st])
        soft['native256'] = mean(mean(rt.block_profile(o, nw, 4)[k] for k in range(0, lc.lead(s) + 1, 4))
                                 for s, o, nw in zip(st, olds, news))
        res['soft_tab'] = dict(lines=len(st), **soft)
    # outside and global edits: one sampled gap per line
    for model in ('outside', 'global'):
        edits = []
        for s in lines:
            w = lc.lead(s)
            if model == 'outside':
                if len(s) <= w:
                    continue
                k = rng.randint(w + 1, len(s))
            else:
                k = rng.randint(0, len(s))
            c = s[k - 1] if k else ' '
            edits.append((s, k, c, k <= w and c == ' '))
        out = {}
        for tag, codec in (('native256', lc.Native(rules256)),
                           ('centre4', lc.Isolated(rules256, lambda w: po.center(w, 4), 'centre4')),
                           ('left4', lc.Isolated(rules256, lambda w: po.left(w, 4), 'left4'))):
            olds = codec.batch([e[0] for e in edits])
            news = codec.batch([s[:k] + c + s[k:] for s, k, c, _ in edits])
            ds = [lc.edit_loss(o, nw, k)[0] for (s, k, c, _), o, nw in zip(edits, olds, news)]
            inrun = [d for d, e in zip(ds, edits) if e[3]]
            out[tag] = dict(meanD=mean(ds), runD=sum(inrun) / max(1, sum(ds)) if sum(ds) else 0.0)
        out['edits'] = len(edits)
        out['in_run_share'] = sum(e[3] for e in edits) / max(1, len(edits))
        res[model] = out
    return res


costs_tab = {}


def summarize_projects(metrics, b_route=8):
    deltas, ratios = [], []
    for key, m in metrics.items():
        if 'isolated' not in m:
            continue
        r = m['isolated'][f'route{b_route}']['uniform']['meanD']
        c = m['isolated'][f'centre{b_route}']['uniform']['meanD']
        deltas.append(r - c)
        l4 = m['isolated']['left4']['uniform']['meanD']
        c4 = m['isolated']['centre4']['uniform']['meanD']
        if l4 > 0:
            ratios.append(1 - c4 / l4)
    return deltas, ratios


def t_quantile(p, df):
    """Student t quantile (scipy)."""
    from scipy.stats import t
    return float(t.ppf(p, df))


def interval(xs, level):
    n = len(xs)
    m = mean(xs)
    if n < 2:
        return m, None, None
    se = stdev(xs) / math.sqrt(n)
    q = t_quantile(1 - (1 - level) / 2, n - 1)
    return m, m - q * se, m + q * se


def bootstrap(xs, reps=10000, seed=SEED, level=0.95):
    rng = random.Random(seed)
    n = len(xs)
    ms = sorted(mean(rng.choice(xs) for _ in range(n)) for _ in range(reps))
    a = (1 - level) / 2
    return ms[int(a * reps)], ms[int((1 - a) * reps) - 1]


def one_sided_p(xs):
    from scipy.stats import t
    n = len(xs)
    se = stdev(xs) / math.sqrt(n)
    if se == 0:
        return 0.0 if mean(xs) < 0 else 1.0
    return float(t.cdf(mean(xs) / se, n - 1))


def prepare():
    OUT.mkdir(parents=True, exist_ok=True)
    rules = train_tokenizers()
    dev = corpus('dev')
    plans = route_plans(dev)
    tab = run_tables(plans)
    costs_tab.update(tab)
    costs = run_costs(tab)
    rng = random.Random(SEED)
    devm = {k: project_metrics(d['lines'], d['eco'], costs, rules[256], rules[1024], rng, full=False) for k, d in dev.items()}
    (OUT / 'dev_projects.json').write_text(json.dumps(devm, indent=1) + '\n')
    deltas, ratios = summarize_projects(devm)
    from scipy.stats import norm
    sigma = stdev(deltas) if len(deltas) > 1 else float('nan')
    mu = mean(deltas) if deltas else float('nan')
    za, zb = norm.ppf(0.95), norm.ppf(0.90)
    if abs(mu) < DELTA and sigma == sigma:
        need = math.ceil(2 * (za + zb) ** 2 * sigma ** 2 / (DELTA - abs(mu)) ** 2)   # PROTOCOL.md section 6
    else:
        need = None
    n_confirm = sum(1 for p in json.loads((OUT / 'manifest.json').read_text())['projects']
                    if p['split'] == 'confirm' and 'error' not in p and p.get('kept_code_files'))
    power = dict(dev_projects=len(deltas), dev_mean_delta=mu, dev_sd_delta=sigma, margin=DELTA,
                 alpha=0.05, power=0.8, required_projects=need, confirm_projects_available=n_confirm,
                 underpowered=None if need is None else n_confirm < need,
                 dev_mean_ratio_centre_vs_left4=mean(ratios) if ratios else None,
                 formula='n = 2 (z_0.95 + z_0.90)^2 sd^2 / (delta - |mean|)^2 (PROTOCOL.md section 6)')
    (OUT / 'power.json').write_text(json.dumps(power, indent=1) + '\n')
    print(json.dumps(power, indent=1))
    return power


def confirm():
    rules = {256: load_rules(256), 1024: load_rules(1024)}
    plans = json.loads((OUT / 'route_plans.json').read_text())['plans']
    tab = run_tables(plans)
    costs_tab.update(tab)
    costs = run_costs(tab)
    t0 = time.process_time()
    costs.update(best_costs())
    best_cpu = time.process_time() - t0
    conf = corpus('confirm')
    rng = random.Random(SEED)
    metrics = {}
    with open(OUT / 'confirm_projects.jsonl', 'w') as fh:
        for key in sorted(conf):
            d = conf[key]
            m = project_metrics(d['lines'], d['eco'], costs, rules[256], rules[1024], rng)
            m.update(project=key, family=d['family'], files=d['files'])
            metrics[key] = m
            fh.write(json.dumps(m) + '\n')
            print('confirm', key, m['indented'], flush=True)
    deltas, ratios = summarize_projects(metrics)
    keys = [k for k, m in metrics.items() if 'isolated' in m]
    res = dict(projects=len(keys), python=sum(metrics[k]['eco'] == 'pypi' for k in keys),
               rust=sum(metrics[k]['eco'] == 'crates' for k in keys), best_cpu_s=best_cpu)
    m, lo90, hi90 = interval(deltas, 0.90)
    _, lo95, hi95 = interval(deltas, 0.95)
    res['H1'] = dict(outcome='route8 - centre8, mean D, unit-uniform', mean=m, ci90=[lo90, hi90], ci95=[lo95, hi95],
                     bootstrap95=bootstrap(deltas), p_superiority=one_sided_p(deltas), margin=DELTA,
                     equivalent=(lo90 is not None and -DELTA < lo90 and hi90 < DELTA),
                     materially_superior=(hi95 is not None and hi95 < 0 and m <= -DELTA),
                     sd=stdev(deltas) if len(deltas) > 1 else None, zero_differences=sum(1 for x in deltas if x == 0))
    m1, lo, hi = interval(ratios, 0.95)
    from scipy.stats import t as tdist
    se = stdev(ratios) / math.sqrt(len(ratios))
    res['S1'] = dict(outcome='1 - centre4/left4, mean D, unit-uniform', projects=len(ratios), mean=m1, ci95=[lo, hi],
                     bootstrap95=bootstrap(ratios), p_greater_than_0=float(1 - tdist.cdf(m1 / se, len(ratios) - 1)))
    for eco in ('pypi', 'crates'):
        dsub = [metrics[k]['isolated']['route8']['uniform']['meanD'] - metrics[k]['isolated']['centre8']['uniform']['meanD']
                for k in keys if metrics[k]['eco'] == eco]
        rsub = [1 - metrics[k]['isolated']['centre4']['uniform']['meanD'] / metrics[k]['isolated']['left4']['uniform']['meanD']
                for k in keys if metrics[k]['eco'] == eco and metrics[k]['isolated']['left4']['uniform']['meanD'] > 0]
        res[f'H1_{eco}'] = dict(zip(('mean', 'lo95', 'hi95'), interval(dsub, 0.95))) if len(dsub) > 1 else None
        res[f'S1_{eco}'] = dict(zip(('mean', 'lo95', 'hi95'), interval(rsub, 0.95))) if len(rsub) > 1 else None
    (OUT / 'primary.json').write_text(json.dumps(res, indent=1) + '\n')
    print(json.dumps(res, indent=1))


if __name__ == '__main__':
    stage = sys.argv[1]
    try:
        if stage == 'prepare':
            extra = prepare()
        elif stage == 'confirm':
            extra = confirm()
        else:
            raise SystemExit(f'unknown stage {stage}')
        log_run(stage, 'ok')
    except Exception:
        log_run(stage, 'failed', dict(error=traceback.format_exc()[-2000:]))
        raise
