"""Independent binary enumeration. Do not import the formula implementation."""
import csv,sys
from pathlib import Path
from itertools import product
from collections import defaultdict
from fractions import Fraction as Q

def sign(x):
    return int(x>0)-int(x<0)

def verify(folder):
    with (folder/'reverse.csv').open() as x:
        rows=list(csv.DictReader(x))
    cells={(int(r['p']),int(r['f']),int(r['d'])):r for r in rows}
    assert len(cells)==len(rows)==sum((p+1)**2 for p in range(1,9))
    patterns=0
    prefixes=0
    for p in range(1,9):
        masks=list(product((0,1),repeat=p))
        for f in range(p+1):
            possibilities=defaultdict(set)
            for b in masks:
                for i in range(p+1):
                    possibilities[b[:i]].add(sign(f-sum(b)))
            prefixes+=len(possibilities)
            times=defaultdict(list)
            for b in masks:
                decided=[len(possibilities[b[:i]])==1 for i in range(p+1)]
                t=decided.index(True)
                assert t and all(decided[t:]) and not any(decided[:t])
                # Execute the proposed rule, then compare to the earliest invariant prefix.
                pos=neg=0
                for j,flag in enumerate(b,1):
                    pos+=flag
                    neg+=1-flag
                    if pos>f or neg>p-f or j==p:break
                assert j==t
                times[sum(b)].append(t)
            for d,values in times.items():
                r=cells[p,f,d]
                assert [int(r[k]) for k in ('orders','earliest','latest')]==[len(values),min(values),max(values)]
                assert Q(r['mean'])==Q(sum(values),len(values))
                assert (min(values)==max(values)==p) if f==d else max(values)<=p
        scores=defaultdict(set)
        for a,b in product(masks,repeat=2):
            patterns+=1
            # Direct classification of the two paths. Each row changes once per path.
            both_context=both_answer=ambiguous=0
            for u,v in zip(a,b):
                if u and not v:both_context+=1
                elif v and not u:both_answer+=1
                else:ambiguous+=1
            row=cells[p,sum(a),sum(b)]
            h=Q(2*both_context+ambiguous,2*p)
            y=Q(2*both_answer+ambiguous,2*p)
            assert [Q(row[k]) for k in ('context','answer','difference')]==[h,y,h-y]
            scores[sum(a)].add(h-y)
        for f,values in scores.items():
            for d in range(p+1):
                r=cells[p,f,d]
                assert min(values)==Q(r['low']) and max(values)==Q(r['high'])
            assert 0 in values and len(values)==p+1
    assert patterns==87380
    assert [Q(cells[8,6,d]['difference']) for d in (0,6,8)]==[Q(3,4),0,Q(-1,4)]
    assert [int(cells[8,6,d]['earliest']) for d in (0,6,8)]==[3,8,7]
    print(patterns,'ordered binary F,D pairs and',prefixes,'distinct stopping prefixes verified.')
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Use Python with assertions enabled')
    verify(Path(sys.argv[1]))
