"""Exact sensitivity to missing reverse grades. Logical labels only."""
from fractions import Fraction as Q
from pathlib import Path
from math import comb
import csv
import sys

def shape(p,f,d):
    if not (1<=p<=8 and 0<=f<=p and 0<=d<=p):
        raise ValueError('Require a nonempty set and compatible margins')
    # A=0,C=1. Average the change over both orders of swapping the two factors.
    context=Q(f+p-d,2*p)
    answer=Q(p-f+d,2*p)
    if d>f:
        count,marked=f+1,d
    elif d<f:
        count,marked=p-f+1,p-d
    else:
        count,marked=p,p
    return dict(p=p,f=f,d=d,orders=comb(p,d),context=context,answer=answer,
                difference=context-answer,low=Q(f-p,p),high=Q(f,p),
                earliest=count,latest=p-marked+count,
                mean=Q(count*(p+1),marked+1))

def write(out):
    rows=[shape(p,f,d) for p in range(1,9) for f in range(p+1) for d in range(p+1)]
    with (out/'reverse.csv').open('w',newline='') as x:
        w=csv.DictWriter(x,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    print(len(rows),'nonempty reverse-grade margin triples. No model observations.')
if __name__=='__main__':
    write(Path(sys.argv[1]))
