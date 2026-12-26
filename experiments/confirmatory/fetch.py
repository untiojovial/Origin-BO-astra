"""Download the confirmation corpus as fixed by PROTOCOL.md section 2.

Archives are untrusted data: they are only read as bytes, never executed. They
are cached in ORIGIN_CACHE (default /home/user/origin-cache), outside the
repository. Writes results/confirmatory/manifest.json and files.jsonl.gz.
Run: /home/user/.venv-origin/bin/python -B experiments/confirmatory/fetch.py
"""
import gzip, hashlib, io, json, os, sys, tarfile, time, urllib.request
from pathlib import Path, PurePosixPath

from packaging.version import Version, InvalidVersion

ROOT = Path(__file__).resolve().parents[2]
CACHE = Path(os.environ.get('ORIGIN_CACHE', '/home/user/origin-cache'))
CUTOFF = '2026-12-26T00:00:00'
SALT = 'origin-2026-12-26:'
UA = {'User-Agent': 'origin-research-client (non-commercial research; low rate)'}
OUT = ROOT / 'results' / 'confirmatory'
EXCLUDE_PARTS = ('vendor', '_vendor', 'third_party', 'thirdparty', 'node_modules', 'site-packages', '.git')
KINDS = {'.py': 'code-python', '.rs': 'code-rust', '.md': 'text', '.rst': 'text', '.txt': 'text',
         '.json': 'structured', '.yaml': 'structured', '.yml': 'structured', '.toml': 'structured', '.po': 'po'}
MAX_BYTES = 512 * 1024
MAX_CODE_FILES = 200


def get(url, binary=False, tries=4):
    for t in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                data = r.read()
            return data if binary else json.loads(data)
        except Exception as e:  # network: retry with backoff
            if t == tries - 1:
                raise
            time.sleep(2 ** t)


def stable(v):
    try:
        x = Version(v)
    except InvalidVersion:
        return None
    return None if (x.is_prerelease or x.is_devrelease) else x


def pick_pypi(name):
    meta = get(f'https://pypi.org/pypi/{name}/json')
    best = None
    for v, files in meta['releases'].items():
        x = stable(v)
        if x is None:
            continue
        for f in files:
            if f['packagetype'] == 'sdist' and f['upload_time_iso_8601'][:19] < CUTOFF and not f.get('yanked'):
                if best is None or x > best[0]:
                    best = (x, v, f)
    if best is None:
        raise ValueError('no sdist before cutoff')
    _, v, f = best
    info = meta['info']
    lic = info.get('license_expression') or info.get('license') or ''
    if not lic:
        lic = '; '.join(c for c in info.get('classifiers', []) if c.startswith('License'))
    return dict(version=v, url=f['url'], sha256=f['digests']['sha256'], uploaded=f['upload_time_iso_8601'],
                license=lic[:200])


def pick_crate(name):
    meta = get(f'https://crates.io/api/v1/crates/{name}/versions')
    time.sleep(1.0)                                   # crates.io crawler policy: 1 request/s
    best = None
    for r in meta['versions']:
        x = stable(r['num'])
        if x is None or r['yanked'] or r['created_at'][:19] >= CUTOFF:
            continue
        if best is None or x > best[0]:
            best = (x, r)
    if best is None:
        raise ValueError('no version before cutoff')
    r = best[1]
    return dict(version=r['num'], url=f"https://static.crates.io/crates/{name}/{name}-{r['num']}.crate",
                sha256=r['checksum'], uploaded=r['created_at'], license=(r.get('license') or '')[:200])


def splits(families):
    out = {}
    for eco, fams in families.items():
        order = sorted(fams, key=lambda f: hashlib.sha256((SALT + f).encode()).hexdigest())
        n = len(order)
        a, b = int(0.3 * n), int(0.3 * n) + int(0.2 * n)
        for i, f in enumerate(order):
            out[(eco, f)] = 'train' if i < a else ('dev' if i < b else 'confirm')
    return out


def kind_of(path):
    p = PurePosixPath(path)
    k = KINDS.get(p.suffix.lower())
    if k == 'po':
        low = path.lower()
        if not ('/locale/es' in low or '/es/lc_messages' in low or '/es_' in low and 'lc_messages' in low):
            return None
    return k


def main():
    projects = json.loads((ROOT / 'experiments/confirmatory/projects.json').read_text())
    split = splits(projects)
    manifest, rows, seen = [], [], set()
    (CACHE / 'archives').mkdir(parents=True, exist_ok=True)
    order = sorted(((eco, fam, name) for eco, fams in projects.items() for fam, names in fams.items() for name in names),
                   key=lambda t: (['train', 'dev', 'confirm'].index(split[(t[0], t[1])]), t[0], t[1], t[2]))
    for eco, fam, name in order:
        entry = dict(ecosystem=eco, family=fam, project=name, split=split[(eco, fam)])
        try:
            pick = pick_pypi(name) if eco == 'pypi' else pick_crate(name)
            entry.update(pick)
            dest = CACHE / 'archives' / f"{eco}-{name}-{pick['version']}.tar.gz"
            if not dest.exists():
                data = get(pick['url'], binary=True)
                dest.write_bytes(data)
            data = dest.read_bytes()
            if hashlib.sha256(data).hexdigest() != pick['sha256']:
                raise ValueError('archive checksum mismatch')
            entry['archive_bytes'] = len(data)
            kept = dict(code=0, other=0)
            excl = {}
            members = []
            with tarfile.open(fileobj=io.BytesIO(data), mode='r:gz') as tar:
                for m in tar.getmembers():
                    if not m.isfile():
                        continue
                    path = m.name
                    k = kind_of(path)
                    if k is None:
                        continue
                    if k.startswith('code') and k != ('code-python' if eco == 'pypi' else 'code-rust'):
                        k = 'code-other'
                    reason = None
                    low = path.lower()
                    if any(part in PurePosixPath(low).parts or f'/{part}/' in low for part in EXCLUDE_PARTS):
                        reason = 'excluded-path'
                    elif m.size > MAX_BYTES:
                        reason = 'too-large'
                    members.append((hashlib.sha256(path.encode()).hexdigest(), path, k, m, reason))
                # read in archive order (a gzip stream cannot seek back cheaply), then sort
                blobs = {m.name: tar.extractfile(m).read() for _, _, _, m, reason in members if reason is None}
                members.sort()
                code_count = 0
                for _, path, k, m, reason in members:
                    raw = blobs.get(m.name, b'').replace(b'\r\n', b'\n')
                    if reason is None and b'\x00' in raw:
                        reason = 'binary'
                    lines = [x for x in raw.split(b'\n') if x]
                    if reason is None and lines and sum(map(len, lines)) / len(lines) > 200:
                        reason = 'long-lines'
                    if reason is None and k in ('code-python', 'code-rust'):
                        if code_count >= MAX_CODE_FILES:
                            reason = 'cap'
                        else:
                            code_count += 1
                    h = hashlib.sha256(raw).hexdigest()
                    if reason is None and h in seen:
                        reason = 'duplicate'
                    if reason is None:
                        seen.add(h)
                        store = CACHE / 'files' / h[:2] / h
                        store.parent.mkdir(parents=True, exist_ok=True)
                        if not store.exists():
                            store.write_bytes(raw)
                        kept['code' if k in ('code-python', 'code-rust') else 'other'] += 1
                    else:
                        excl[reason] = excl.get(reason, 0) + 1
                    rows.append(dict(project=name, ecosystem=eco, split=entry['split'], path=path, kind=k,
                                     sha256=h, bytes=len(raw), lines=len(lines), excluded=reason))
            entry.update(kept_code_files=kept['code'], kept_other_files=kept['other'], excluded=excl)
        except Exception as e:
            entry['error'] = f'{type(e).__name__}: {e}'
        manifest.append(entry)
        print(entry['split'], eco, name, entry.get('version'), entry.get('kept_code_files'), entry.get('error', ''), flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / 'manifest.json').write_text(json.dumps(dict(cutoff=CUTOFF, salt=SALT, projects=manifest), indent=1) + '\n')
    with gzip.open(OUT / 'files.jsonl.gz', 'wt') as fh:
        for r in rows:
            fh.write(json.dumps(r) + '\n')


if __name__ == '__main__':
    main()
