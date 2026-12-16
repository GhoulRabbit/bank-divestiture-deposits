"""Buffalo. Combine initial and adjusted HHI pairs without imposing the reconstructed
outside bank vector. The proof uses monotonicity and directed rational brackets.
"""
from model import *
from adjust import bracket
from levels import screen

def level(t,u,z,H0,m):
    # u = initial total, t = final total, z = thrift increment, m = 9 or 1
    return (H0*u*u+10000*(3*z*z+(t-u-z)**2/m))/t**2
def buffalo():
    O,H=group()
    a,b,others=amounts(O['Buffalo'],H['Buffalo'])
    assert a==F('3634.233') and b==F('10423.244')
    assert sum(x['CERT']==O['Buffalo']['selling_cert']for x in H['Buffalo'])==55
    thrifts={x['CERT']for x in H['Buffalo']if x['BKCLASS']in('SB','SL')}
    assert thrifts=={'28178','30530','30547'}
    weights={i:others[i]/2 for i in sorted(thrifts)}
    q=weights['28178'];p=F('29.1');h=F(190)
    S=sum(weights.values());SS=sum(t*t for t in weights.values())
    # Raw balances are one diagnostic only, not used to infer the sufficient moments.
    nsets=defaultdict(F)
    for i in H['Buffalo']:
        ident=i['RSSDHCR'] if i['RSSDHCR'] and int(i['RSSDHCR'])>0 else 'c'+i['CERT']
        nsets[ident]+=deposit(i)/(2 if i['CERT']in thrifts else 1)
    Traw=sum(nsets.values())
    raw0=10000*sum(t*t for t in nsets.values())/Traw**2
    rawg=20000*a*b/Traw**2
    out=[]
    def record(what,v,u=None):
        out.append(dict(quantity=what,low=fmt(v,9),high=fmt(u,9)))
    record('SOD initial HHI by holding company',raw0)
    record('SOD initial change',rawg)
    record('SOD initial total',Traw)
    B=a+b
    # Root enclosures. For subsequent decimal output an interval shorter than 1e-15 suffices.
    lo,hi=bracket(lambda u:435*u*u-20000*a*b,F(41732),F(41733))
    record('maximum initial total',lo,hi)
    assert 437*41637**2<20000*a*b<435*41733**2
    # Initial published shares and raw post HHI are also feasible on the path.
    for u in (F(41655),hi):
        assert abs(100*a/u-F('8.7'))<F('.05') and abs(100*b/u-25)<F('.05')
        assert abs(100*B/u-F('33.7'))<F('.05')
    assert F(436)<20000*a*b/41655**2<437
    assert (3603-1)<3166+20000*a*b/41655**2<3603+1
    # Initial anonymous bank feasibility, throughout the wider box.
    rem0,rem1=41637-B-S,41780-B-S
    sq0=F(3166,10000)*41637**2-a*a-b*b-SS
    sq1=F(3168,10000)*41780**2-a*a-b*b-SS
    assert rem1*rem1/2<sq0<sq1<rem0*rem0
    # The small roots are all on a strictly decreasing segment.
    def N(d,c):return (a-d)*(b-d)+c*d
    for c in [0,q,2*q]:
        assert 1750<(a*a+b*b-c*B)/(B+c)<B
        assert delta(a,b,1648,c,p-F('.05'))>191
        assert delta(a,b,1750,c,p+F('.05'))<189
        assert delta(a,b,10000,c,p-F('.05'))<189
    assert 100*(B-10000)/(p-F('.05'))<B
    assert 42200<100*(B-1750)/(p+F('.05'))
    assert 100*(B-1648)/(p-F('.05'))<43000
    assert 3166*41637>10000*1400 and 3166*41637**2>10000*1400*43000
    # Maximize the final level for the alternatives, even allowing h and T
    # to attain different extremes. T is bounded below by a rational cut.
    for c,cap in [(F(0),F('1686.087')),(q,F('1715.408'))]:
        assert delta(a,b,cap,c,p+F('.05'))<189
        mT=100*(B-cap)/(p+F('.05'))
        mx=max(191+level(mT,hi,z,3168,1)for z in weights.values()if not c or z!=q)
        assert mx<3271
        record('level ceiling at stock '+fmt(c,3),mx)
    # Both ends of the attainable full-stock interval.
    def upper_t(umax):
        return bracket(lambda t:3271-191-level(t,umax,q,3168,1),F(42335),F(42336))
    u0,u1=upper_t(lo)[0],upper_t(hi)[1]
    record('maximum adjusted total',u0,u1)
    def lower_d(U):
        return bracket(lambda d:191*U*U-20000*N(d,2*q),F(1720),F(1721))
    d0,d1=lower_d(u1)[0],lower_d(u0)[1]
    d2,d3=bracket(lambda d:189-delta(a,b,d,2*q,p+F('.05')),F(1745),F(1746))
    assert d1-d0<F('1e-15') and d3-d2<F('1e-15')
    record('identified amount',d0,d3)
    assert p-F('.05')<100*(B-d1)/u1<100*(B-d0)/u0<p+F('.05')
    assert 42234<100*(B-d3)/(p+F('.05'))
    assert delta(a,b,1722,2*q,p+F('.05'))>191
    assert 100*(B-1722)/(p+F('.05'))<42318
    assert 189+level(F(42318),lo,q,3168,1)>3271
    assert 191+level(F(42234),F(41655),q,3166,9)<3273
    # At twice the error allowances, all three buyer stocks have explicit witnesses.
    witnesses=[]
    for c,z,d,pp in [(F(0),q,1682,F('29.20')),(q,weights['30530'],1686,F('29.18')),
                      (2*q,q,1708,F('29.13'))]:
        u=F(41780);t=100*(B-d)/pp
        H0=F(3168); g0=20000*a*b/u**2
        g=20000*N(d,c)/t**2
        y0=g+level(t,u,z,H0,9);y1=g+level(t,u,z,H0,1)
        assert t>u+z and 188<=g<=192 and y0<=3274 and y1>=3270
        assert abs(g0-436)<2 and abs(g0+H0-3603)<2
        assert all(abs(100*v/u-w)<=F('.1') for v,w in [(a,F('8.7')),(b,F(25)),(B,F('33.7'))])
        witnesses.append(dict(c=fmt(c),increment=fmt(z),amount=d,p=fmt(pp),T0=str(u),T=str(t),
          start=3168,raw_change=fmt(g0),change=fmt(g),bottom=fmt(y0),top=fmt(y1)))
    return {'buffalo.csv':out,'buffalo_wide.csv':witnesses}

def examples():
    O,H=group()
    output=[]
    for k in ('Greene','Mena'):
        r=O[k]
        a,b,z=amounts(r,H[k])
        L=a+b+sum(z.values())
        Q=sum(t*t for t in z.values())
        p,h,end=map(F,[r[j] for j in ('share_pct','change','post')])
        for kind,c in [('absent',F(0))]+([('predecessor',z['57169'])]if k=='Greene'else []):
            for j,(x,y) in enumerate(transfers(a,b,c,p,h),1):
                l=max(F(0),F(x)-F('.001'));u=min(b,F(y)+F('.001'))
                witness=None
                if l<=u:
                    witness,_=screen(a,b,c,L,Q,2 if k=='Greene' else 0,p,h,end,l,u,F(1))
                assert bool(witness)==((k=='Greene'and not c and j==1)or(k=='Mena'and j==2))
                output.append(dict(market=k,case=kind,stock=fmt(c),root=j,d_low=fmt(x),d_high=fmt(y),
                   level_fit=int(bool(witness)),witness_d=str(witness[0])if witness else '',
                   total=str(witness[1])if witness else '',at_site=fmt(delta(a,b,link(O,H)[k][1],c,p))))
    return {'other_inverse.csv':output}
if __name__=='__main__':
    for k,rows in {**buffalo(),**examples()}.items():(ROOT/'results'/k).write_bytes(export(k,rows))
