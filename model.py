"""One recipient, common market and fixed weights. Monetary units are USD millions.
Membership is exact over rational input boxes. Decimal is used only for display
of algebraic endpoints, including square roots and sensitivity boundaries.
"""
from decimal import Decimal as D, getcontext, localcontext
from fractions import Fraction as F
from collections import defaultdict,Counter
from extract import DATA,ROOT,read,encode,region
getcontext().prec=55
def decimal(x):
    return D(x.numerator)/x.denominator if isinstance(x,F) else D(x)
def fmt(x,digits=6):
    if x is None:return ''
    with localcontext() as ctx:
        ctx.prec=55
        ans=f'{decimal(x):.{digits}f}'
    return ans[1:] if ans.startswith('-') and not D(ans) else ans
def deposit(t):return F(int(t['DEPSUMBR']),1000)
def group():
    orders={r['market']:r for r in read('markets.csv')}
    assert len(orders)==33
    hist=defaultdict(list)
    for i in read('snapshot.csv'):
        assert region(orders[i['market']],i)
        hist[i['market']].append(i)
    return orders,hist
def amounts(r,rows):
    z=defaultdict(F)
    for x in rows:z[x['CERT']]+=deposit(x)
    a=z.pop(r['other_cert'])
    b=z.pop(r['selling_cert'])
    return a,b,z
def link(orders,hist):
    # Follow-up is opened only after constructing the candidate sets.
    ids={}
    for j in read('follow.csv'):
        k=(j['market'],j['UNINUMBR'])
        assert k not in ids and orders[k[0]]['link_year']==j['YEAR']
        ids[k]=j
    out={}
    for k,r in orders.items():
        omit={r['selling_cert'],r['other_cert'],''}
        switched=[]
        for i in hist[k]:
            if i['CERT']!=r['selling_cert']:continue
            j=ids.pop((k,i['UNINUMBR']))
            assert i['STALPBR']==j['STALPBR']
            if j['CERT']not in omit:switched.append((i,j))
        cs={j['CERT']for i,j in switched if deposit(i)>0}
        assert len(cs)==1,(k,cs)
        cert=next(iter(cs))
        lines=[i for i,j in switched if deposit(i)>0 and j['CERT']==cert]
        assert len(lines)==int(r['offices']),k
        out[k]=(cert,sum(map(deposit,lines)),lines,switched[0][1]['NAMEFULL'])
    assert not ids
    return out
def box(r,mult=F(1),site=None):
    d=F(r['quoted_m']) if site is None else site
    dr=F(r['halfwidth_m'])*mult if site is None else F(0)
    return d-dr,d+dr
def ratio(a,b,d,c):
    assert 0<d<a+b
    return ((a-d)*(b-d)+d*c)/(a+b-d)**2
def delta(a,b,d,c,p):
    return 2*p*p*ratio(a,b,d,c)
def band(p,h,ep=F(1,20),eh=F(1)):
    r=[(h+i*eh)/(2*(p+j*ep)**2)for i in (-1,1)for j in (-1,1)]
    return min(r),max(r)
def possible(a,b,d1,d2,c,p,h,ep=F(1,20),eh=F(1)):
    assert 0<d1<=d2<a+b and c>=0 and p>ep
    low,high=band(p,h,ep,eh)
    turn=(a*a+b*b-c*(a+b))/(a+b+c)
    ds=[d1,d2]+([turn]if d1<turn<d2 else [])
    v=[ratio(a,b,t,c)for t in ds]
    return min(v)<=high and max(v)>=low
def stock(a,b,d1,d2,p,h,ep=F(1,20),eh=F(1)):
    low,high=band(p,h,ep,eh)
    def values(k):
        B=a+b
        def value(d):return (k*(B-d)**2-(a-d)*(b-d))/d
        y=[decimal(value(d))for d in (d1,d2)]
        num=k*B**2-a*b
        if k!=1 and d1*d1<num/(k-1)<d2*d2:
            t=decimal(num/(k-1)).sqrt()
            y.append(decimal((1-2*k)*B)+2*decimal(k-1)*t)
        return y
    return min(values(low)),max(values(high))
def candidates(r,rows,mult=F(1),ep=F(1,20),eh=F(1)):
    a,b,z=amounts(r,rows)
    l,u=box(r,mult)
    p,h=F(r['share_pct']),F(r['change'])
    assert 0<l<=u<a+b
    noncomm={x['CERT']for x in rows if x['BKCLASS'] in ('SB','SL')}
    kept=set()
    for i,c in z.items():
        weights=(F(1),F(1,2)) if i in noncomm else (F(1),)
        if c>0 and any(possible(a,b,l,u,c*w,p,h,ep,eh)for w in weights):
            kept.add(i)
    empty=possible(a,b,l,u,F(0),p,h,ep,eh)
    return kept,empty
def common(keys,orders,hist,pre):
    # A single recipient certificate across markets. An absent incumbent has zero stock.
    scope=set()
    for k in keys:
        r=orders[k]
        scope.update(amounts(r,hist[k])[2])
    out=[]
    for i in sorted(scope):
        if all((i in pre[k][0] if amounts(orders[k],hist[k])[2].get(i,F(0))>0
                else pre[k][1])for k in keys):
            out.append(i)
    return out,all(pre[k][1]for k in keys)
def compatible_fixed_total(a,b,d1,d2,c,p,h,site,ep,eh):
    # Infer the denominator from the order, keep it unchanged for the site counterfactual.
    top=(a-site)*(b-site)+site*c
    qs=[2*top*((p+i*ep)/(a+b-d))**2 for d in (d1,d2)for i in (-1,1)]
    return min(qs)<=h+eh and max(qs)>=h-eh
def fit(k,r,rows,future,ep=F(1,20),eh=F(1),mult=F(1),cap=False):
    a,b,z=amounts(r,rows)
    d,p,h=map(F,(r['quoted_m'],r['share_pct'],r['change']))
    l,u=box(r,mult)
    cert,site,lines,name=future
    c=z.get(cert,F(0))
    if cap:u=min(b,u)
    quoted=l<=u and possible(a,b,l,u,c,p,h,ep,eh)
    office=possible(a,b,site,site,c,p,h,ep,eh)
    fixed=l<=u and compatible_fixed_total(a,b,l,u,c,p,h,site,ep,eh)
    return tuple(map(int,(quoted,office,fixed)))
def roots(a,b,c,k):
    # Physical transfer solutions before restricting the seller's inventory.
    B=a+b
    v=(1-2*k)*B-c
    dr=v**2-4*(1-k)*(a*b-k*B**2)
    assert dr>=0 and k<1
    return tuple((decimal(v)+i*decimal(dr).sqrt())/decimal(2*(1-k))for i in (-1,1))
def transfers(a,b,c,p,h,ep=F(1,20),eh=F(1)):
    l,u=band(p,h,ep,eh)
    # All empirical cases have k<1. A connected inverse around a
    # turning point would have to be split there before using this routine.
    assert u<1 and (a*a+b*b-c*(a+b))/(a+b+c)>0
    v=(a*a+b*b-c*(a+b))/(a+b+c)
    assert 0<v<a+b and ratio(a,b,v,c)<l
    x,y=roots(a,b,c,l)
    z,w=roots(a,b,c,u)
    assert z<=x<y<=w
    return (z,x),(y,w)
def export(name,records):
    assert records
    return encode(records,list(records[0]))
