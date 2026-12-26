"""Replay on precomputed scores. Pass the pinned axisforge_bo source folder."""
import importlib.util
import sys,json
from pathlib import Path
import numpy as np

def loadmod(root, name):
    s=importlib.util.spec_from_file_location(name,Path(root)/(name+'.py'))
    m=importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m

def main(root,dest):
    gp=loadmod(root,'models')
    ei=loadmod(root,'acquisitions').expected_improvement
    table=json.loads(Path(dest,'development.json').read_text())
    X=np.array([[float(a=='R') for a in code] for code in table])
    y=np.array([v['loss'] for v in table.values()])
    assert X.shape==(256,8)
    def bo(start):
        seen=list(start)
        for t in range(4,16):
            vals=y[seen]
            z=(vals-vals.mean())/max(vals.std(),1.e-9)
            model=gp.ExactGP(gp.StationaryKernel(length_scale=1.5,kind="matern52"))
            model.fit(X[seen],z)
            mu,var=model.predict(X)
            scores=ei(mu,var,z.min())
            scores[seen]=-np.inf
            seen.append(int(scores.argmax()))
        return seen
    def hill():
        # One sweep of single flips from the current best
        idx=0
        order=[idx]
        for j in range(7,-1,-1):
            t=idx^(1<<j)
            order.append(t)
            if y[t]<y[idx]:idx=t
        return order
    report={}
    for seed in range(64):
        order=[0]+list(map(int,np.random.default_rng(seed).permutation(np.arange(1,256))[:15]))
        report[seed]=dict(random=order,axis=bo(order[:4]))
    for policy in ['random','axis','flips']:
        for t in [4,8,16]:
            gaps=[y[(v[policy] if policy!='flips' else hill())[:t]].min()-y.min()
                  for v in report.values()]
            print(policy,t,np.mean(gaps),sum(abs(g)<1.e-12 for g in gaps))
    print('flips',hill(),'optima',sum(abs(y-y.min())<1.e-12),'unique scores',len(set(y)))
    Path(dest,'search.json').write_text(json.dumps({'flips':hill(),'runs':report},indent=1)+'\n')

if __name__=='__main__':
    main(*sys.argv[1:])
