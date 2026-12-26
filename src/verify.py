"""Reproduce the core tests and compare the archived pilot. Run with Python 3.12."""
from pathlib import Path
from statistics import mean
from itertools import product
from tempfile import TemporaryDirectory
import hashlib, json, math, sys
import orders, geometry, tails, bridge, advice

BASE=Path(__file__).resolve().parents[1]
def data(key,folder=BASE/'results'):
    return json.loads((folder/(key+'.json')).read_text())

def archived():
    scores=data('development')
    vals=list(scores.values())
    assert len(scores)==256
    assert min(scores,key=lambda a:scores[a]['loss'])=='RLLLLLLL'
    assert len({v['loss'] for v in vals})==16
    search=data('search')
    for policy in ('axis','random'):
        for t in (4,8,16):
            losses=[min(vals[i]['loss'] for i in item[policy][:t]) for item in search['runs'].values()]
            opt=min(v['loss'] for v in vals)
            print(policy,t,mean(losses)-opt,sum(abs(v-opt)<1e-12 for v in losses))
    rows=data('bridge')['metrics']
    # Audit aggregate using widths only, with an independent slow overlap test
    for b in (2,4,8,16):
        for label in ('left','fixed','center'):
            w,tot=[],3830
            name=label+str(b)
            plan=data('bridge')['paths']['fixed'+str(b)]['plan']
            for n,mult in [(4,25),(8,85),(12,55),(16,14),(20,1)]:
                def make(l):
                    x=bridge.greedy(l,b)
                    if label=='fixed':return plan[l]
                    if label=='center':return x[:len(x)//2]+x[len(x)//2:][::-1]
                    return x
                x,y=make(n),make(n+1)
                tot+=len(x)*mult
                d=[geometry.brute(x,y,i) for i in range(n+1)]
                w.extend([mean(d)]*mult)
            assert tot==rows[name]['tokens'] and math.isclose(mean(w),rows[name]['avg'])
    print('Archived metrics verified.')
    # Independent exhaustive enumeration verifies the small layered minimization
    layers=[bridge.menus(i) for i in range(7)]
    weights=[1,3,4,2,1,1]
    plan,v=bridge.path(layers,weights,0.7)
    def score(p):
        return sum(t*(mean(geometry.brute(x,y,k) for k in range(i+1))+0.7*len(x))
                   for i,(t,x,y) in enumerate(zip(weights,p,p[1:])))
    assert math.isclose(v,min(map(score,product(*layers))))
    print('Small dynamic program verified.')

def replay(root):
    root=Path(root).resolve()
    for stem,value in data('source')['blobs'].items():
        raw=(root/(stem+'.py')).read_bytes().replace(b'\r\n',b'\n')
        h=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
        if h!=value: raise ValueError(f'Unexpected file {stem}.py. Use the pinned commit.')
    # Normalize line endings for byte-exact replay on Windows as well.
    import measure,stress,search
    with TemporaryDirectory() as tmp:
        folder=Path(tmp)
        local=folder/'inputs'
        local.mkdir()
        for stem in data('source')['blobs']:
            f=stem+'.py'
            (local/f).write_bytes((root/f).read_bytes().replace(b'\r\n',b'\n'))
        for step in (measure,stress,bridge,search):
            step.main(local,folder)
        for key in ('manifest','development','audit','stress','bridge','search'):
            if data(key,folder)!=data(key):
                print('Check numerical or platform differences:',key)
                raise AssertionError(key)
    print('Full replay matches the six result files.')

if __name__=='__main__':
    if not __debug__: raise RuntimeError('Assertions must be enabled.')
    orders.toy_checks()
    tails.check()
    geometry.check()
    advice.check()
    archived()
    if len(sys.argv)>1: replay(sys.argv[1])
