"""Office-based sensitivity analysis conditional on the linked site lists."""
from itertools import combinations
from functools import lru_cache
from remedy import F,fit,flexible,named

@lru_cache(maxsize=128)
def partitions(amounts):
    # Retain one representative for each distinct, proper subtotal.
    t=sum(w for i,w in amounts);assert t>0 and min(w for i,w in amounts)>0
    ids={}
    for n in range(1,len(amounts)):
        for p in combinations(amounts,n):
            ids.setdefault(F(sum(w for i,w in p),t),tuple(i for i,w in p))
    return tuple(sorted(ids.items()))

def sites(rows):
    return tuple(sorted((i['UNINUMBR'],int(i['DEPSUMBR']))for i in rows))

def first(m,who,second,amounts,level,limit=F(1,2),tv=F(0)):
    """Smallest historical office subtotal permitting a positive split.

    Test a closed fraction interval before descending to individual
    subsets. At tv=0, split fractions must equal historical fractions.
    At tv>0 the returned value is the first pro rata weight admitting
    some split within the total variation budget.
    """
    assert F(0)<=tv<=1 and 0<=limit<=F(1,2)
    def ok(a,b):return a<=b and fit(m,named(m,who,second,a,b),level)
    if ok(0,0):return F(0),(),F(0),F(0)
    if len(amounts)==1:return
    items=partitions(amounts)
    def visit(a,b):
        lo=max(0,items[a][0]-tv)
        hi=min(limit,items[b][0]+tv)
        if not ok(lo,hi):return
        if a==b:return items[a][0],items[a][1],lo,hi
        i=(a+b)//2
        return visit(a,i) or visit(i+1,b)
    return visit(0,len(items)-1)

def options(m,lead):
    # Distinct local incumbents and one possible first-time entrant.
    return [(i,w)for i,w in m.stock if i!=lead and w>0]+[('new',F(0))]

def local(ms,who,amounts,level,limit=F(1,2),tv=F(0)):
    v=[]
    for m in ms:
        if fit(m,flexible(m,who,0),level):
            return F(0),'',(),F(0),F(0),m.full
        if not fit(m,flexible(m,who,limit),level):continue
        for second,r in options(m,who):
            t=first(m,who,second,amounts,level,limit,tv)
            if t:
                q,ids,lo,hi=t
                v.append((q,second,ids,lo,hi,m.full))
    return min(v) if v else None
