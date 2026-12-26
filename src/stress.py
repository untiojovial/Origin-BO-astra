from orders import encode,alphabet,train
from corpus import load,TR,TE
from measure import plans
from geometry import rewards
from statistics import mean
import sys, json
from pathlib import Path

def main(root,dest):
    rules=train(load(root,TR),192)
    parts=alphabet(rules)
    lines=load(root,TE)
    out={}
    for code,mask in plans(rules):
        if code not in {"LLLLLLLL","RLLLLLLL","RRRLLLLL","RRRRLLLL","RRRRRRRR"}:
            continue
        def enc(s):
            return [len(parts[c]) for c in encode(s,rules,mask)]
        rows=[]
        for i,s in enumerate(lines):
            n=len(s)-len(s.lstrip(' '))
            if n==0:
                continue
            d=list(rewards(enc(s),enc(' '+s)))[:n+1]
            rows.append((i,n,d))
        print(code,len(rows),sum(n%2 for _,n,d in rows))
        summary={}
        for name,f in [('left',lambda d:d[0]),('right',lambda d:d[-1]),
                       ('uniform',mean),('worst',max)]:
            summary[name]=mean(f(d) for i,n,d in rows)
        summary['exceed8']=mean(mean(w>=8 for w in d) for i,n,d in rows)
        out[code]=summary
        print(summary)
    for n in (16,17):
        for mask in (0,1):
            print(n,mask,list(rewards(enc(' '*n),enc(' '*(n+1)))))
    Path(dest,'stress.json').write_text(json.dumps(out,indent=2)+'\n')

if __name__=='__main__':
    main(*sys.argv[1:])
