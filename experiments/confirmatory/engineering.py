"""Engineering measurements (PROTOCOL.md section 8), on confirm-split code files.

For each document and tokenizer (native BPE 256, isolated simple centre b = 4)
the same random edits (seed 20261226) are applied to an index that keeps line
starts in a Fenwick tree, to one that rewrites offsets eagerly, and to a full
re-tokenization. Pass 1 checks every edit against a full reconstruction. Pass 2
times the edits. Pass 3 measures memory with tracemalloc. Also: the cost of
building the route table against applying it.
Run: /home/user/.venv-origin/bin/python -B experiments/confirmatory/engineering.py
"""
import hashlib, json, random, sys, time, tracemalloc
from pathlib import Path
from statistics import mean, quantiles

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'src'))
sys.path.insert(0, str(ROOT / 'experiments' / 'confirmatory'))
import bridge  # noqa: E402
from originlab import fastbpe as fb, index as ix, policies as po  # noqa: E402
from originlab.linecodec import lead  # noqa: E402
from analyze import rows, read_lines, load_rules, OUT, SEED, log_run  # noqa: E402

DOCS, EDITS, CHECKED = 20, 300, 300


def tokenizers(rules):
    L = fb.Lengths(rules)

    def native(lines):
        return [[(ord(c), L.table[ord(c)]) for c in e] for e in fb.encode_batch(lines, rules)]

    def centre4(lines):
        widths = [lead(s) for s in lines]
        encs = fb.encode_batch([s[w:] for s, w in zip(lines, widths)], rules)
        return [[(-m, m) for m in po.center(w, 4)] + [(ord(c), L.table[ord(c)]) for c in e]
                for w, e in zip(widths, encs)]
    return {'native256': native, 'centre4': centre4}


def documents():
    files = [r for r in rows() if r['split'] == 'confirm' and r['excluded'] is None
             and r['kind'] in ('code-python', 'code-rust') and 200 <= r['lines'] <= 3000]
    files.sort(key=lambda r: hashlib.sha256(r['path'].encode()).hexdigest())
    return [(r['project'], r['path'], read_lines(r['sha256'])) for r in files[:DOCS]]


def make_edits(lines, rng):
    """Half run edits (spaces in a leading run), half anywhere (duplicate a byte)."""
    cur = list(lines)
    edits = []
    for _ in range(EDITS):
        i = rng.randrange(len(cur))
        s = cur[i]
        if rng.random() < 0.5 and lead(s) > 0:
            col, text = rng.randint(0, lead(s)), ' '
        else:
            col = rng.randint(0, len(s))
            text = s[col - 1] if col else ' '
        edits.append((i, col, text))
        cur[i] = s[:col] + text + s[col:]
    return edits


def apply(idx, edits, timed=False):
    out = []
    for i, col, text in edits:
        off = idx.line_start(i) + col
        if timed:
            w0, c0 = time.perf_counter(), time.process_time()
            r = idx.insert(off, text)
            r['wall_us'] = (time.perf_counter() - w0) * 1e6
            r['cpu_us'] = (time.process_time() - c0) * 1e6
        else:
            r = idx.insert(off, text)
        out.append(r)
    return out


def pct(xs):
    q = quantiles(xs, n=100, method='inclusive')
    return dict(p50=q[49], p95=q[94], p99=q[98], mean=mean(xs))


def main():
    rules = load_rules(256)
    toks = tokenizers(rules)
    docs = documents()
    rng = random.Random(SEED)
    plan = [(p, path, lines, make_edits(lines, rng)) for p, path, lines in docs]
    res = dict(documents=[dict(project=p, path=path, lines=len(lines)) for p, path, lines, _ in plan],
               edits_per_document=EDITS, check={}, timing={}, memory={}, provenance={})
    for tname, tok in toks.items():
        for mode in ('fenwick', 'eager'):
            ok = bad = 0
            for _, _, lines, edits in plan:
                idx = ix.TokenIndex(lines, tok, mode)
                for e in edits[:CHECKED]:
                    idx.insert(idx.line_start(e[0]) + e[1], e[2])
                    if idx.check():
                        ok += 1
                    else:
                        bad += 1
            res['check'][f'{tname}/{mode}'] = dict(edits_checked=ok + bad, mismatches=bad)
            print('check', tname, mode, ok, bad, flush=True)
        for mode in ('fenwick', 'eager', 'full'):
            per = []
            for _, _, lines, edits in plan:
                idx = ix.TokenIndex(lines, tok, mode)
                per.extend(apply(idx, edits, timed=True))
            res['timing'][f'{tname}/{mode}'] = dict(
                wall_us=pct([r['wall_us'] for r in per]), cpu_us=pct([r['cpu_us'] for r in per]),
                reread_bytes=pct([r['reread'] for r in per]), writes=pct([r['writes'] for r in per]))
            if mode == 'fenwick':
                res['provenance'][tname] = dict(
                    D=pct([r['D'] for r in per]), fragments=pct([r['fragments'] for r in per]),
                    window=pct([r['window'] for r in per]),
                    share_two_or_more_fragments=mean(r['fragments'] >= 2 for r in per),
                    window_minus_D=pct([r['window'] - r['D'] for r in per]))
            print('timing', tname, mode, res['timing'][f'{tname}/{mode}']['wall_us'], flush=True)
            tracemalloc.start()
            peaks, blocks = [], []
            for _, _, lines, edits in plan[:5]:
                idx = ix.TokenIndex(lines, tok, mode)
                tracemalloc.reset_peak()
                base = tracemalloc.get_traced_memory()[0]
                snap0 = tracemalloc.take_snapshot()
                apply(idx, edits[:100])
                peaks.append(tracemalloc.get_traced_memory()[1] - base)
                snap1 = tracemalloc.take_snapshot()
                blocks.append(sum(max(0, s.count_diff) for s in snap1.compare_to(snap0, 'filename')))
            tracemalloc.stop()
            res['memory'][f'{tname}/{mode}'] = dict(peak_extra_bytes_mean=mean(peaks), net_new_blocks_mean=mean(blocks))
    # policy table: build once versus apply
    plans = json.loads((OUT / 'route_plans.json').read_text())
    t0 = time.process_time()
    layers = [bridge.menus(n) for n in range(34)]
    fixed = [tuple(x for x in layer if len(x) == len(bridge.greedy(n, 8))) for n, layer in enumerate(layers)]
    bridge.path(fixed, plans['weights'], 0)
    build = time.process_time() - t0
    table = [tuple(x) for x in plans['plans']['8']]
    t0 = time.perf_counter()
    for _ in range(100000):
        table[17]
    lookup = (time.perf_counter() - t0) / 100000 * 1e6
    t0 = time.perf_counter()
    for _ in range(100000):
        po.center(17, 8)
    centre = (time.perf_counter() - t0) / 100000 * 1e6
    res['policy_cost'] = dict(route8_build_cpu_s=build, route8_lookup_us=lookup, centre8_compute_us=centre,
                              route_table_entries=len(table), route_table_tokens=sum(map(len, table)))
    (OUT / 'engineering.json').write_text(json.dumps(res, indent=1) + '\n')
    print(json.dumps(res['policy_cost'], indent=1))


if __name__ == '__main__':
    try:
        main()
        log_run('engineering', 'ok')
    except Exception as e:
        log_run('engineering', 'failed', dict(error=repr(e)))
        raise
