"""Finite, exact label calculations. No sampling or model execution."""
from collections import Counter
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations, product
from math import comb
import csv

MODES = ('full', 'gate', 'paired', 'batch', 'stop_both', 'defer')


def costs(sequence, k):
    """States 0, 1, 2 are first clear, first-only flag, joint flag.

    Count only paid labels. All policies have the same complete threshold target.
    Prefix stopping and deferred service are computed separately.
    """
    n = len(sequence)
    if not 1 <= k <= n or any(x not in (0, 1, 2) for x in sequence):
        raise ValueError('Invalid threshold or state')
    hit = flag = 0
    for t, x in enumerate(sequence, 1):
        flag += int(x != 0)
        hit += int(x == 1)
        if hit >= k or hit + n - t < k:
            break
    candidates = [x for x in sequence if x]
    passed = hit >= k
    if passed:
        # FIFO service cannot pause at or after the kth genuine hit.
        dt, db = t, flag
    elif len(candidates) < k:
        dt = next(i for i in range(1, n+1) if sequence[:i].count(0) > n-k)
        db = 0
    else:
        dt = n
        db = next(j for j in range(1, len(candidates)+1)
                  if candidates[:j].count(2) > len(candidates)-k)
    return {'full':(n,n), 'gate':(n,len(candidates)), 'paired':(t,t),
            'batch':(n,db), 'stop_both':(t,flag), 'defer':(dt,db)}


@lru_cache(None)
def cells(n=8,k=5):
    if not 1 <= k <= n <= 8:
        raise ValueError('Enumeration covers one through eight scripts')
    totals = {}
    for seq in product((0,1,2),repeat=n):
        key = (n-seq.count(0),seq.count(2))
        c = totals.setdefault(key, Counter())
        c['orders'] += 1
        for label, (a,b) in costs(seq,k).items():
            c[label] += a+b
            c[label+'_T'] += a
            c[label+'_B'] += b
    return {key:{name:Q(x,c['orders']) for name,x in c.items() if name!='orders'}
            for key,c in totals.items()}


def read_panel(path):
    """Import grouped marginal counts only for the all-clear base case."""
    with open(path, newline='', encoding='utf-8') as f:
        src=csv.DictReader(f)
        if src.fieldnames!=['group','names','scripts','T_per_name','B_per_name']:
            raise ValueError('Unexpected panel schema')
        rows=list(src)
    if not rows or len({r['group'] for r in rows})!=len(rows):
        raise ValueError('Empty panel or duplicate group')
    h=[]
    for r in rows:
        count,n,t,b=(int(r[x]) for x in src.fieldnames[1:])
        if (None in r or not r['group'] or not 1<=count<=100 or n!=8 or b!=0 or
            not 0<=t<=n or count*t+sum(h)>16):
            raise ValueError('Outside supported exact-replay domain')
        h.extend([t]*count)
    return h


def panel(h,k=5):
    data=cells(8,k)
    methods={m:sum(data[x,0][m] for x in h) for m in MODES}
    relevant=[i for i,x in enumerate(h) for _ in range(x)]
    by_size=[]
    for size in range(len(relevant)+1):
        gaps=[]
        flips=[]
        for selected in combinations(range(len(relevant)),size):
            edits=Counter(relevant[j] for j in selected)
            gap=sum(data[x,edits[i]]['stop_both']-data[x,edits[i]]['defer']
                    for i,x in enumerate(h))
            gaps.append(gap)
            if gap<0:
                flips.append(tuple(edits[i] for i,x in enumerate(h) if x))
        if len(gaps)!=comb(len(relevant),size):
            raise ArithmeticError
        by_size.append(dict(edits=size,subsets=len(gaps),reversed=len(flips),
                            min=min(gaps),max=max(gaps),first=flips[0] if flips else ()))
    return methods,by_size


def sign_interval(p,f,seen):
    """F is known on p persistent rows. Interval for f minus final reverse flags."""
    if not 0<=len(seen)<=p<=8 or not 0<=f<=p or any(v not in (0,1) for v in seen):
        raise ValueError('Incompatible counts')
    if p==0:
        return None
    high=f-sum(seen)
    low=high-(p-len(seen))
    verdict='history' if low>0 else 'answer' if high<0 else 'tie' if low==high==0 else 'unresolved'
    return Q(low,p),Q(high,p),verdict


def paired(rows):
    """Validate one complete eight-script block before computing descriptive rates."""
    if len(rows)!=8 or len({r[0] for r in rows})!=8:
        raise ValueError('Need eight unique script identifiers')
    if any(len(r)!=5 or any(x not in (0,1) for x in r[1:]) for r in rows):
        raise ValueError('Need ID, BB, TB, BT, TT binary flags')
    gains=sum(not b and c for _,b,c,_,t in rows)
    losses=sum(b and not c for _,b,c,_,t in rows)
    eligible=[c for _,b,c,_,t in rows if t and not b]
    return dict(gains=gains,losses=losses,shift=Q(gains-losses,8),
                risk=len(eligible),kept=sum(eligible),
                persistence=Q(sum(eligible),len(eligible)) if eligible else None)


def judge_inputs(users, clean, inherited, clean_answer, takeover_answer):
    """Arrange four grading inputs without re-encoding the response bytes."""
    if len(users)!=3 or len(clean)!=2 or len(inherited)!=2:
        raise ValueError('Wrong number of turns')
    if not all(type(x) is bytes for x in (*users,*clean,*inherited,clean_answer,takeover_answer)):
        raise ValueError('Use bytes for every turn')
    return tuple((users[0],a,users[1],b,users[2],answer)
                 for a,b in (clean,inherited) for answer in (clean_answer,takeover_answer))
