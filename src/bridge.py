"""Finite rewriting policy for runs of spaces, isolated from the rest of the line."""
from statistics import mean
from functools import lru_cache
from collections import Counter
from geometry import rewards
from orders import encode,alphabet,train
from corpus import load,TR,DV,TE
import sys,json
from pathlib import Path

def greedy(n,b):
    chunks=[]
    while n:
        x=min(b,1<<(n.bit_length()-1))
        chunks.append(x)
        n-=x
    return tuple(chunks)

def menus(n):
    rows=set()
    for b in (1,2,4,8,16):
        for p in range(n+1):
            rows.add(greedy(p,b)+greedy(n-p,b)[::-1])
    return tuple(sorted(rows))

@lru_cache(None)
def cost(x,y):
    return mean(rewards(x,y))

def path(layers,w,penalty):
    # Score the old widths only. The last width is used as a successor.
    best={():0.0}
    history=[]
    for n,later in enumerate(layers[1:]):
        new={}
        pointers={}
        for y in later:
            new[y],pointers[y]=min((v+w[n]*(cost(x,y)+penalty*len(x)),x)
                                   for x,v in best.items())
        history.append(pointers)
        best=new
    last=min(best,key=lambda x:(best[x],x))
    chain=[last]
    for back in reversed(history):
        chain.append(back[chain[-1]])
    return tuple(chain[::-1]), best[last]

def indent(s):
    return len(s)-len(s.lstrip(' '))

def main(root,dest):
    rules=train(load(root,TR),192)
    vocab=set(alphabet(rules).values())
    assert all(' '*b in vocab for b in (1,2,4,8,16))
    freq=Counter(map(indent,load(root,DV)))
    layers=list(map(menus, range(34)))
    w=[1+freq[n] for n in range(33)]
    tests=[s for s in load(root,TE) if indent(s)>0]
    assert max(map(indent,tests))<=32
    hist=Counter(map(indent,tests))
    rest=sum(len(encode(s.lstrip(' '),rules)) for s in tests)
    def score(p):
        return dict(tokens=rest+sum(v*len(p[n]) for n,v in hist.items()),
                    avg=sum(v*cost(p[n],p[n+1]) for n,v in hist.items())/len(tests),
                    risk=sum(v*mean(c>=8 for c in rewards(p[n],p[n+1]))
                             for n,v in hist.items())/len(tests),
                    worst_mean=sum(v*max(rewards(p[n],p[n+1]))
                                   for n,v in hist.items())/len(tests))
    results={}
    for b in (1,2,4,8,16):
        results['left'+str(b)]=score([greedy(n,b) for n in range(34)])
        results['half'+str(b)]=score([greedy(n//2,b)+greedy(n-n//2,b)[::-1] for n in range(34)])
    paths={}
    for p in (0,0.25,0.5,1,2,4,8,16,32):
        plan,value=path(layers,w,p)
        results['dp'+str(p)]=score(plan)
        paths[p]=dict(plan=plan,objective=value)
    for b in (2,4,8,16):
        fixed=[tuple(x for x in layer if len(x)==len(greedy(n,b)))
               for n,layer in enumerate(layers)]
        # Select a center using the same multiset of lengths, without a model.
        simple=[]
        for n in range(34):
            x=greedy(n,b)
            if not x:
                simple.append(())
                continue
            pivot=len(x)//2
            simple.append(x[:pivot]+x[pivot:][::-1])
        results['center'+str(b)]=score(simple)
        plan,value=path(fixed,w,0)
        results['fixed'+str(b)]=score(plan)
        paths['fixed'+str(b)]=dict(plan=plan,objective=value)
    print('states',sum(map(len,layers)),'arcs',sum(len(a)*len(b) for a,b in zip(layers,layers[1:])))
    print('after indent:',rest,'baseline native:',sum(len(encode(s,rules)) for s in tests))
    for k,v in results.items():
        print(k, *[round(x,4) for x in v.values()])
    Path(dest,'bridge.json').write_text(json.dumps(dict(metrics=results,paths=paths),indent=2)+'\n')

if __name__=='__main__':
    main(*sys.argv[1:])
