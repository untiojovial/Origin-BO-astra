"""Loss counts old bytes whose entire old token does not survive in place."""
from itertools import product
from statistics import mean

def intervals(lengths):
    i=0
    for m in lengths:
        assert m>0
        yield i, i+m
        i+=m

def rewards(old, new):
    # Return all losses in O(n+#tokens) by range additions.
    n=sum(old)
    assert sum(new)==n+1
    target=set(intervals(new))
    delta=[0]*(n+2)
    for i,j in intervals(old):
        if (i,j) in target:  # no shift for k >= j
            delta[j]+=j-i
        if (i+1,j+1) in target:  # shift for k <= i
            delta[0]+=j-i
            delta[i+1]-=j-i
    carry=0
    for d in delta[:-1]:
        carry+=d
        yield n-carry

def edge_plan(n,b,alpha=0):
    # q full b-blocks on each side, literal middle
    q=int((1-alpha)*n//(2*b))
    return (b,)*q+(1,)*(n-2*q*b)+(b,)*q

def brute(old,new,k):
    targets=set(intervals(new))
    kept=0
    for a,z in intervals(old):
        if z<=k and (a,z) in targets:
            kept+=z-a
        elif k<=a and (a+1,z+1) in targets:
            kept+=z-a
    return sum(old)-kept

def comps(n,b):
    if n==0:
        yield ()
    for i in range(1,min(n,b)+1):
        for rest in comps(n-i,b):
            yield (i,)+rest

def check(max_n=8):
    count=0
    for n in range(1,max_n+1):
        for x in comps(n,n):
            ell=x.count(1)
            for y in comps(n+1,n+1):
                d=list(rewards(x,y))
                assert d==[brute(x,y,k) for k in range(n+1)]
                for i,j in product(range(n+1),repeat=2):
                    assert d[i]+d[j]>=abs(i-j)-ell
                for m,w in enumerate(sorted(d)):
                    assert m<=2*w+ell
                count+=1
    print('pairs of segmentations:',count)
    cases=0
    for b in (2,3,4,8,16):
        for a in (0,0.125,0.25,0.5,0.75,1):
            for n in range(1,513):
                old=edge_plan(n,b,a)
                new=edge_plan(n+1,b,a)
                d=list(rewards(old,new))
                assert max(abs(w-max(0,(1-a)*n/2-k,k-(1+a)*n/2))
                           for k,w in enumerate(d))<=4*b
                cases+=1
    print('seam plans:',cases)
    for a in (0,0.25,0.5,0.75,1):
        b=8
        n=4096
        x,y=(edge_plan(z,b,a) for z in (n,n+1))
        w=sorted(rewards(x,y))
        print(a,len(x)/n,mean(w)/n,w[-1]/n,w[(95*(n+1)-1)//100]/n)
if __name__=='__main__':
    check()
