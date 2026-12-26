"""Exploratory audit on nine files. Measures affected spans in bytes."""
from orders import encode,alphabet,train,selfpairs,bounds
from corpus import load,TR,DV,TE
from pathlib import Path
import hashlib, json, statistics, sys, itertools
from collections import Counter

def metrics(lines, rules, mask, parts):
    lengths = []
    left, right = [], []
    for s in lines:
        n = len(s)
        a = encode(s, rules, mask)
        b = encode(' '+s, rules, mask)
        c = encode(s+s[-1], rules, mask)
        lengths.append(len(a))
        cuts = bounds(a,parts)
        left.append(min(cuts & {i-1 for i in bounds(b,parts)}))
        right.append(n-max(cuts & bounds(c,parts)))
    rate=sum(lengths)/sum(map(len,lines))
    tail=statistics.mean(r>=8 for r in left+right)
    mean=statistics.mean(left+right)
    return dict(lines=len(lines),total_bytes=sum(map(len, lines)),tokens=sum(lengths),
                rate=rate,p8=tail,mean=mean,pre_mean=statistics.mean(left),
                post_mean=statistics.mean(right),pre8=sum(x>=8 for x in left),
                post8=sum(x>=8 for x in right),maxpre=max(left),maxpost=max(right),
                loss=rate+0.20*tail+0.01*mean)

def plans(rules):
    idx=selfpairs(rules)
    for code in itertools.product('LR',repeat=len(idx)):
        mask=sum(1<<j for j,z in zip(idx,code) if z=='R')
        yield ''.join(code), mask

def main(root, dest):
    root, dest=Path(root),Path(dest)
    dest.mkdir(exist_ok=True,parents=True)
    lines=load(root,TR)
    rules=train(lines,192)
    parts=alphabet(rules)
    idx=selfpairs(rules)
    assert len(idx)==8
    manifest={'train':TR,'dev':DV,'audit':TE,'n_train':len(lines),
        'bytes_train':sum(map(len,lines)), 'merges':len(rules),
        'self':[(i,parts[rules[i][0]]) for i in idx],
        'normalized_sha256':{k:hashlib.sha256((root/(k+'.py')).read_bytes().rstrip()+b'\n').hexdigest() for k in TR+DV+TE}}
    (dest/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    dev=load(root,DV)
    scores={}
    for code,mask in plans(rules):
        assert selfpairs(rules,mask)==idx
        scores[code]=metrics(dev,rules,mask,parts)
    (dest/'development.json').write_text(json.dumps(scores,indent=2)+'\n')
    pick=min(scores,key=lambda a:scores[a]['loss'])
    compact=min(scores,key=lambda a:scores[a]['rate'])
    audit=load(root,TE)
    report={'selection':{'J':pick,'compression':compact},'audit':{}}
    for code,mask in plans(rules):
        if code in {pick,compact,'L'*len(idx),'R'*len(idx),'RRRRLLLL'}:
            report['audit'][code]=metrics(audit,rules,mask,parts)
    (dest/'audit.json').write_text(json.dumps(report,indent=2)+'\n')
    print(manifest['self'],report)

if __name__=='__main__':
    main(*sys.argv[1:])
