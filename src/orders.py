"""Ordered byte-level merges. Each token id is one Python code point."""
from collections import Counter
from itertools import product

def encode(s, rules, mask=0):
    for i, pair in enumerate(rules):
        if mask >> i & 1 and pair[0] == pair[1]:
            s = s[::-1].replace(pair, chr(256+i))[::-1]
        else:
            s = s.replace(pair, chr(256+i))
    return s

def alphabet(rules):
    parts = {chr(i): chr(i) for i in range(256)}
    for i,p in enumerate(rules):
        assert len(p)==2 and all(t in parts for t in p)
        parts[chr(256+i)] = parts[p[0]] + parts[p[1]]
    assert len(set(parts.values())) == len(parts)
    return parts

def train(lines, k):
    lines = list(lines)
    used = {chr(i): chr(i) for i in range(256)}
    rules = []
    for i in range(k):
        counts = Counter(x+y for s in lines for x,y in zip(s,s[1:]))
        pairs = sorted(counts, key=lambda x:(-counts[x],x))
        vocab = set(used.values())
        p = next(p for p in pairs if used[p[0]]+used[p[1]] not in vocab)
        rules.append(p)
        used[chr(256+i)] = used[p[0]]+used[p[1]]
        lines = [s.replace(p,chr(256+i)) for s in lines]
    return tuple(rules)

def bounds(s, parts):
    k = 0
    cuts = {0}
    for t in s:
        k += len(parts[t])
        cuts.add(k)
    return cuts

def ripple(s, a, rules, mask=0):
    parts = alphabet(rules)
    b = bounds(encode(s,rules,mask),parts)
    c = bounds(encode(a+s,rules,mask),parts)
    return min(i for i in b if i+1 in c)

def selfpairs(rules, mask=0):
    parts = alphabet(rules)
    return [i for i,p in enumerate(rules) if p[0]==p[1] and
            encode(parts[p[0]]*2, rules[:i], mask)==p]

def exp_rate(rules, mask, trans, side='prepend'):
    """Strictly positive stationary transitions, any prepend/append symbol has support."""
    from math import prod
    parts=alphabet(rules)
    rates=[]
    for i in selfpairs(rules,mask):
        if bool(mask>>i & 1) != (side=='append'):
            continue
        w=parts[rules[i][0]]
        rates.append(prod(trans[c,d] for c,d in zip(w,w[1:]+w[:1]))**(1/len(w)))
    return max(rates,default=0.)

def toy_checks():
    slow = ('aa','ab','bb')
    fast = ('aa','bb','ab')
    for n in range(1,13):
        text = [''.join(p) for p in product('ab', repeat=n+1)]
        assert sum(ripple(s,'a',slow)>=n for s in text)==2*(n+1)
        assert sum(ripple(s,'a',fast)>=n for s in text)==3
    assert ripple('aaabbbb','a',slow)==7
    assert ripple('aaabbbb','a',fast)==3
    print('Binary identities checked for n=1..12.')

if __name__=='__main__':
    toy_checks()
