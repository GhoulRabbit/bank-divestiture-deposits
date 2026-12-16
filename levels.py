"""Exact box screen with the final level, fixed bank roster and anonymous CU weights.
Witnesses and exclusions use rational bounds. No timeout is treated as a negative.
"""
from model import *

COUNTS={'Ash':4, 'Columbus':1, 'Greensburg':1, 'Shore':2, 'Martinsville':2,
 'Boston':3, 'Lumpkin':0, 'Wayne':2, 'Winston':5, 'Durham':4, 'Macon':1,
 'Bay City':14, 'Cadillac':4, 'Gaylord':4, 'Gladwin':4, 'Roscommon':2,
 'Colusa':0, 'Glenn':1, 'Hood':2, 'Lincoln':2, 'Dalles':2, 'Tillamook':1}
def portfolios(k,r,rows,owner):
    a,b,z=amounts(r,rows)
    savings={i['CERT']for i in rows if i['BKCLASS']in('SB','SL')}
    assert owner not in savings
    full=sorted(savings)if k in ('Ash','Durham')else ['']
    assert full
    for f in full:
        u={j:t/2 if j in savings and j!=f else t for j,t in z.items()}
        yield (f,a,b,u.get(owner,F(0)),a+b+sum(u.values()),sum(t*t for t in u.values()))

def interval(a,b,c,l,u):
    # Range of the unscaled half-change; the varying part of the
    # level numerator is twice this same quadratic, by subtraction.
    g=lambda d:(a-d)*(b-d)+c*d
    center=(a+b-c)/2
    return g(min(u,max(l,center))),max(g(l),g(u))
def exact(d,t,a,b,c,L,Q,n,p,h,end,rad):
    if t<L or (n==0 and t!=L):return
    x=a+b-d
    y=(a-d)*(b-d)+c*d
    s=100*x/t
    g=20000*y/t**2
    if abs(s-p)>rad/20 or abs(g-h)>rad:return
    w=t-L
    top=x*x+Q+2*c*d+d*d
    low=10000*(top+w*w/max(1,n))/t**2
    high=10000*(top+w*w)/t**2
    if low>end+rad or high<end-rad:return
    return d,t,w,max(low,end-rad),s,g
def screen(a,b,c,L,Q,n,p,h,end,l,u,rad):
    # Priority-free subdivision. The only finite stopping rules are a
    # witness, certified exclusion, or an explicit error.
    pmin,pmax=p-rad/20,p+rad/20
    v=max(L,100*(a+b-u)/pmax)
    w=100*(a+b-l)/pmin if n else L
    jobs=[(l,u,v,w,0)]
    visits=0
    while jobs:
        l,u,v,w,depth=jobs.pop()
        visits+=1
        if depth>90 or visits>50000:raise ArithmeticError('Unresolved boundary')
        v=max(v,100*(a+b-u)/pmax)
        w=min(w,100*(a+b-l)/pmin)
        if v>w:continue
        l=max(l,a+b-w*pmax/100)
        u=min(u,a+b-v*pmin/100)
        if l>u:continue
        g0,g1=interval(a,b,c,l,u)
        if 20000*g0>max((h+rad)*v*v,(h+rad)*w*w):continue
        if 20000*g1<min((h-rad)*v*v,(h-rad)*w*w):continue
        base=a*a+b*b+Q
        if 10000*(base+2*g0+(v-L)**2/max(1,n))>(end+rad)*w*w:continue
        if 10000*(base+2*g1+(w-L)**2)<(end-rad)*v*v:continue
        # The same pair must also deliver the difference between the two HHI figures.
        if 10000*(base+(v-L)**2/max(1,n))>(end-h+2*rad)*w*w:continue
        if 10000*(base+(w-L)**2)<(end-h-2*rad)*v*v:continue
        for d in dict.fromkeys(((l+u)/2,l,u)):
            lo=max(v,100*(a+b-d)/pmax)
            hi=min(w,100*(a+b-d)/pmin)
            if lo>hi:continue
            for t in dict.fromkeys(((lo+hi)/2,lo,hi)):
                z=exact(d,t,a,b,c,L,Q,n,p,h,end,rad)
                if z is not None:return z,visits
        if (u-l)*100>(w-v)*p:
            m=(l+u)/2
            jobs.extend([(l,m,v,w,depth+1),(m,u,v,w,depth+1)])
        else:
            m=(v+w)/2
            jobs.extend([(l,u,v,m,depth+1),(l,u,m,w,depth+1)])
    return None,visits
def levels():
    O,H=group()
    assert list(COUNTS)==[k for k,r in O.items()if r['design']=='base']
    links=link(O,H)
    rows=[]
    for k,n in COUNTS.items():
        r=O[k]
        owner,site,_,_=links[k]
        p,h,end=[F(r[j])for j in ('share_pct','change','post')]
        for rad in map(F,[1,2]):
            for tag,t in [('quote',None),('office',site)]:
                l,u=box(r,rad,site=t)
                seen=0
                witness=None
                for f,a,b,c,L,Q in portfolios(k,r,H[k],owner):
                    check,visits=screen(a,b,c,L,Q,n,p,h,end,l,u,rad)
                    seen+=visits
                    if check:
                        witness=check
                        break
                red=possible(a,b,l,u,c,p,h,rad/20,rad)
                assert not witness or red
                d,T,W,Y,S,G=witness or ['']*6
                rows.append(dict(market=k,source=tag,radius=str(rad),unions=n,
                  reduced=int(red),level_fit=int(bool(witness)),boxes=seen,
                  full_thrift=f if witness else '',d=str(d),T=str(T),W=str(W),
                  final_H=str(Y),share=str(S),change=str(G)))
    return {'levels.csv':rows}
if __name__=='__main__':
    for k,rows in levels().items():
        (ROOT/'results'/k).write_bytes(export(k,rows))
        for rad in ('1','2'):
            for src in ('quote','office'):
                y=[t for t in rows if t['radius']==rad and t['source']==src]
                print(rad,src,sum(t['level_fit']for t in y),max(t['boxes']for t in y),
                    'lost',[t['market']for t in y if t['reduced'] and not t['level_fit']])
