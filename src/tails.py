"""Finite-state exact tails for small left-to-right merge lists. No Monte Carlo."""
from fractions import Fraction as F
from collections import defaultdict, deque
from itertools import product
from orders import alphabet, ripple

def machine(rules, letters, a, transition, initial, cap=10000):
    """X is a Markov suffix with initial law independent of the fixed prepend a.
    Each pass holds either its left operand or nothing. State stores unpaired
    boundaries by age, pruned using the total delay bound B.
    """
    parts=alphabet(rules)
    B=sum(len(parts[p[0]]) for p in rules)
    def feed(mask, c):
        out=[c]
        for i,pair in enumerate(rules):
            u,v=pair
            step=[]
            bit=1<<i
            for z in out:
                if mask&bit:
                    mask^=bit
                    if z==v:
                        step.append(chr(256+i))
                        continue
                    step.append(u)
                if z==u: mask|=bit
                else: step.append(z)
            out=step
        lag=sum(len(parts[p[0]]) for i,p in enumerate(rules) if mask>>i&1)
        ends=set()
        for z in reversed(out):
            ends.add(lag)
            lag+=len(parts[z])
        return mask,ends
    def advance(st,c):
        l,r,x,y,_=st
        l,A=feed(l,c)
        r,C=feed(r,c)
        A.update(i+1 for i in x if i<B)
        C.update(i+1 for i in y if i<B)
        common=A&C
        if common:
            return None,max(common)
        return (l,r,tuple(sorted(A)),tuple(sorted(C)),c),None
    r,C=feed(0,a)
    if 0 in C:
        return [],[],B
    start=(0,r,(0,),(),None)
    todo=deque([start])
    index={start:0}
    live=[]
    dead=[]
    while todo:
        s=todo.popleft()
        row=defaultdict(F)
        kills=defaultdict(F)
        for c in letters:
            p=initial[c] if s[-1] is None else transition[s[-1],c]
            if not p: continue
            t,d=advance(s,c)
            if t is None:
                kills[d]+=p
            else:
                if t not in index:
                    if len(index)>=cap: raise ValueError('state budget reached')
                    index[t]=len(index)
                    todo.append(t)
                row[index[t]]+=p
        assert sum(row.values())+sum(kills.values())==1
        live.append(dict(row))
        dead.append(dict(kills))
    return live,dead,B

def exact(rules,letters,a,N,transition=None,initial=None,cap=10000):
    p=F(1,len(letters))
    initial=initial or dict.fromkeys(letters,p)
    transition=transition or dict.fromkeys(product(letters,repeat=2),p)
    Q,kill,B=machine(rules,letters,a,transition,initial,cap)
    # g(s) = probability of a shared cut at or before the current input
    # position, revealed later by the delayed emitters.
    g=[F(0)]*len(Q)
    for k in range(B,0,-1):
        g=[sum((p for delay,p in stop.items() if delay>=k),F(0))+
           sum((p*g[j] for j,p in row.items()),F(0))
           for row,stop in zip(Q,kill)]
    v=[1-x for x in g]
    tails=[]
    for _ in range(N):
        tails.append(v[0] if v else F(0))
        v=[sum((p*v[j] for j,p in row.items()),F(0)) for row in Q]
    return tails

def check():
    for rules in [('aa','ab','bb'),('aa','bb','ab')]:
        for n,s in enumerate(exact(rules,'ab','a',128),1):
            goal=F(n+1,2**n) if rules[1]=='ab' else F(3,2**(n+1))
            assert s==goal
    # Check every ordered nonempty subset of binary bigram types, both prefixes.
    from itertools import permutations
    count=0
    for m in (1,2,3,4):
        for rules in permutations(('aa','ab','ba','bb'),m):
            for a in 'ab':
                vals=exact(rules,'ab',a,4)
                den=2**(4+m)
                r=[ripple(''.join(x),a,rules) for x in product('ab',repeat=4+m)]
                for n,p in enumerate(vals,1):
                    assert p==F(sum(v>=n for v in r),den)
                    count+=1
    # Independent exhaustive enumeration for a nested rule and correlated source.
    rules=('ab',chr(256)*2,'bb')
    P={('a','a'):F(1,3),('a','b'):F(2,3),('b','a'):F(3,5),('b','b'):F(2,5)}
    vals=exact(rules,'ab','a',6,P)
    B=sum(len(alphabet(rules)[p[0]]) for p in rules)
    test=[F(0)]*6
    for s in product('ab',repeat=B+6):
        w=F(1,2)
        for c,d in zip(s,s[1:]): w*=P[c,d]
        for j in range(min(6,ripple(''.join(s),'a',rules))): test[j]+=w
    assert vals==test
    print('tail identities through 128, exhaustive checks:',count,'+ 6 Markov values')
if __name__=='__main__':
    check()
