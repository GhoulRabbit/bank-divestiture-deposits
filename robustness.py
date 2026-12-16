"""Exact resilience to rectangular errors in both merging balances and buyer stock.
For each of two c slices the extremum occurs on a one-dimensional edge.
"""
from model import *
from itertools import product
from functools import lru_cache

@lru_cache(maxsize=30000)
def edges(A,B,C,D):
    assert A[0]>0 and B[0]>0 and C[0]>=0 and D[0]>0 and A[0]+B[0]>D[1]
    trials=set(product(A,B,C,D))
    for c in set(C):
        for a,b in product(set(A),set(B)):
            z=(a*a+b*b-c*(a+b))/(a+b+c)
            if D[0]<z<D[1]:trials.add((a,b,c,z))
        if A[0]!=A[1]:
            for b,d in product(set(B),set(D)):
                if b!=d:
                    z=b+d-2*c*d/(b-d)
                    if A[0]<z<A[1]:trials.add((z,b,c,d))
        if B[0]!=B[1]:
            for a,d in product(set(A),set(D)):
                if a!=d:
                    z=a+d-2*c*d/(a-d)
                    if B[0]<z<B[1]:trials.add((a,z,c,d))
    assert len(trials)<=40
    vals=[(ratio(a,b,d,c),(a,b,c,d))for a,b,c,d in trials]
    return min(vals),max(vals)
def price(r,rows):
    a,b,z=amounts(r,rows)
    thrift={t['CERT']for t in rows if t['BKCLASS']in ('SB','SL')}
    p,h=map(F,(r['share_pct'],r['change']))
    def data(ident):
        c=z.get(ident,F(0))
        return (a,b,(c/2,c)if ident in thrift else (c,),F(r['quoted_m']),F(r['halfwidth_m']),p,h)
    return data,z
@lru_cache(maxsize=35000)
def test(vals,radius,rel):
    a,b,cs,d,w,p,h=vals
    if not rel:
        return any(possible(a,b,d-w*radius,d+w*radius,c,p,h,radius/20,radius)for c in cs)
    count=band(p,h,radius/20,radius)
    spread=lambda x:(x*(1-rel),x*(1+rel))
    for c in cs:
        v=edges(spread(a),spread(b),spread(c),(d-w*radius,d+w*radius))
        if v[0][0]<=count[1]and v[1][0]>=count[0]:return True
    return False

@lru_cache(maxsize=8000)
def crossing(vals,kind):
    # Clamp the search at 8 display radii or 5 percent in all three balances.
    fn=lambda t:test(vals,t,F(0)) if kind=='display'else test(vals,F(1),t)
    l=F(0)
    h=F(8) if kind=='display'else F(1,20)
    if fn(l):return l,l
    if not fn(h):return h,None
    for _ in range(25):
        v=(l+h)/2
        if fn(v):h=v
        else:l=v
    assert not fn(l) and fn(h)
    return l,h
def entry(vals,kind):
    pairs=[crossing(v,kind)for v in vals]
    inside=all(t[1] is not None for t in pairs)
    i=max(range(len(pairs)),key=lambda i:pairs[i][0])
    return (pairs[i][0],max(t[1] for t in pairs)if inside else None,i)
def robust():
    O,H=group()
    K=[k for k in O if O[k]['design']=='base']
    setups={k:price(O[k],H[k])for k in K}
    records=[]
    def scope(title,keys):
        allbuyers=sorted(set.union(*[set(i for i,v in setups[k][1].items() if v)for k in keys]))
        for i in ['external']+allbuyers:
            vals=[setups[k][0](i)for k in keys]
            r=dict(scope=title,certificate=i)
            for kind in ('display','balances'):
                low,hi,j=entry(vals,kind)
                scale=1 if kind=='display'else 100
                r[kind+'_min']=fmt(low*scale,9)
                r[kind+'_max']=fmt(hi*scale,9)if hi is not None else ''
                r[kind+'_market']=keys[j]if low else ''
            r['nominal']=int(all(test(v,F(1),F(0))for v in vals))
            for bp in [1,5,10,25,50,100,200,500]:
                r['bp'+str(bp)]=int(all(test(v,F(1),F(bp,10000))for v in vals))
            records.append(r)
    for k in K:scope(k,[k])
    for order in dict.fromkeys(O[k]['order']for k in K):
        keys=[k for k in K if O[k]['order']==order]
        scope(order,keys)
    scope('NC pair',['Durham','Winston'])
    return {'robustness.csv':records}
if __name__=='__main__':
    for k,rows in robust().items():
        (ROOT/'results'/k).write_bytes(export(k,rows))
        for key in ['Columbus','Gladwin','NC pair','2018-07','2019-16','2021-07']:
            print(key)
            for v in sorted([v for v in rows if v['scope']==key and v['balances_max']],key=lambda v:float(v['balances_max']))[:4]:
                print(v['certificate'],v['display_max']or'>8',v['balances_max'],v['balances_market'])
