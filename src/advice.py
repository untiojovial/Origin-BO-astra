"""Finite-menu bounds. Old and new input are unary, edits at every gap."""
from geometry import comps,rewards
from itertools import combinations
from statistics import mean

def quantizer(n,b,m):
    """Requires n divisible by 2*b*m. Insert one singleton at each center."""
    assert n%(2*b*m)==0
    x=(b,)*(n//b)
    ys=[]
    for j in range(m):
        off=(2*j+1)*len(x)//(2*m)
        ys.append(x[:off]+(1,)+x[off:])
    return x,ys

def evaluate(old,plans):
    return [min(c) for c in zip(*(rewards(old,p) for p in plans))]

def check():
    count=0
    for n in range(1,7):
        for x in comps(n,n):
            singles=x.count(1)
            for pair in combinations(comps(n+1,n+1),2):
                for i,w in enumerate(sorted(evaluate(x,pair))):
                    assert i+1<=singles+2*(2*w+1)
                count+=1
    print('two-option comparisons:',count)
    for m in (1,2,4,8):
        n=4096
        b=8
        x,y=quantizer(n,b,m)
        d=evaluate(x,y)
        assert max(d)<=n//(2*m)+b
        print(m,mean(d)/n,max(d)/n)
if __name__=='__main__':
    check()
