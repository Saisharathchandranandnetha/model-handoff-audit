"""Replay the three aggregate rows in the paper. No model access or external files."""
from pathlib import Path
from fractions import Fraction as Q
from itertools import combinations,product
from collections import Counter
import re, sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'src'))
import audit_math as audit

def main():
    if not __debug__:
        raise SystemExit('Do not disable assertions.')
    src=(ROOT/'paper/main.tex').read_text(encoding='utf-8')
    rows=re.findall(r'^(?:Hidden target|Two other names|Seven remaining names) & (\d+) & (\d+)/(\d+) & (\d+)/(\d+)',src,re.M)
    assert len(rows)==3
    counts=[]
    for row in rows:
        n,b,nb,t,nt=map(int,row)
        m=n//8
        assert m>0 and nb==nt==n==8*m and b==0 and 0<=t<=n and t%m==0
        counts.extend([t//m]*m)
    assert counts==[8,2,2]+[0]*7
    assert sum(x>=5 for x in counts[1:])==0 and counts[0]>=5
    assert sum(x>=1 for x in counts[1:])==2
    totals,edits=audit.panel(counts)
    a,b=totals['stop_both'],totals['defer']
    assert (a,b,totals['batch'])==(Q(354,7),Q(338,7),85)
    assert sum(x['subsets'] for x in edits)==4096
    assert not any(x['reversed'] for x in edits[:4])
    assert (edits[4]['subsets'],edits[4]['reversed'],edits[4]['first'])==(495,1,(0,2,2))
    c=audit.cells()
    def cost(method,edit):
        return sum(c[h,j][method] for h,j in zip(counts,edit+(0,)*7))
    assert cost('stop_both',(0,2,2))==48 and cost('defer',(0,2,2))==Q(338,7)
    assert min(i for i in range(9) if cost('stop_both',(i,0,0))<cost('defer',(i,0,0)))==6
    hist=Counter(audit.costs(tuple(int(i in flags) for i in range(8)),5)['stop_both'][1] for flags in combinations(range(8),2))
    assert hist=={0:6,1:12,2:10}
    print(f'Table 1 -> immediate {a}, deferred {b}, saving {float((a-b)/a):.4%}.')
    print('4,096 edit subsets checked. Only (0,2,2) reverses the ranking in four edits.')
    for p,x,y,q in product((0,1),repeat=4):
        H=Q(x-p+q-y,2)
        A=Q(y-p+q-x,2)
        assert H+A==q-p and H-A==x-y
    # For every pair of eight-bit vectors, find the first unambiguous decision.
    masks=list(product((0,1),repeat=8))
    stops=Counter()
    for xs,ys in product(masks,repeat=2):
        X=sum(xs)
        for j in range(1,9):
            if audit.sign_interval(8,X,ys[:j])[2]!='unresolved':
                stops[j]+=1
                break
    assert sum(stops.values())==65536 and stops[8]==25740
    print('Full eight grades required in 25,740 of 65,536 binary vector pairs.')
    print('Historical aggregates and logical cases only. No model inference.')

if __name__=='__main__':
    main()
