"""Restrictions from the rest of each paragraph. USD millions."""
from levels import *
from adjust import Jackson,bracket

def diagnostics():
    O,H=group()
    after=link(O,H)
    out=[]
    def add(k,name,x,y=None):
        out.append(dict(market=k,quantity=name,low=fmt(x,9),high=fmt(y,9)))
    j=Jackson(O,H)
    assert j.check_domain()<210
    a,b,z=amounts(O['Jackson'],H['Jackson'])
    assert len(z)==4 and max(z.values())==F('305.202')
    add('Jackson','unadjusted pre',j.raw[0])
    add('Jackson','unadjusted change',j.raw[1])
    add('Jackson','fixed other first moment',j.L)
    add('Jackson','fixed other second moment',j.Q)
    for scale in (1,2):
        d0=j.d-F(scale,20)
        s0=(j.p-F(scale,20))/100
        v0=j.v-F(scale,4)
        q=(j.Q+d0*d0+v0*v0)/(F(j.end+scale,10000)-s0*s0)
        large=max(z.values())
        assert q>(large/F('.30'))**2
        add('Jackson','total at least x'+str(scale),decimal(q).sqrt())
        add('Jackson','largest rival pct at most x'+str(scale),decimal(100*large)/decimal(q).sqrt())
    k='Macon'
    r=O[k]
    p,h,end=map(F,(r['share_pct'],r['change'],r['post']))
    close=[i for i in H[k] if i['UNINUMBR']=='16231']
    assert len(close)==1 and close[0]['CITYBR']=='Highlands' and deposit(close[0])==F('34.151')
    rest=[i for i in H[k]if i not in close]
    _,a,b,c,L,Q=list(portfolios(k,r,rest,after[k][0]))[0]
    assert not c and L==F('1218.322')
    add(k,'pre after closure',10000*(a*a+b*b+Q)/L**2)
    add(k,'change after closure',20000*a*b/L**2)
    add(k,'pre stock after closure',L)
    for scale in (1,2):
        pp=p+F(scale,20)
        l,u=box(r,F(scale))
        add(k,'three firm floor x'+str(scale),pp**2+(100-pp)**2/2)
        assert pp<100/F(3) and pp**2+(100-pp)**2/2>end+scale
        max_w=(a+b-l)*100/(p-F(scale,20))-L
        add(k,'mass upper x'+str(scale),max_w)
        assert max_w<20 and (a+b-u)**2+Q+l*l>20*L and 2*u<a+b
        assert (a+b-l)*100/(p-F(scale,20)) < L+deposit(close[0])
        low,upper=F(133,2)-F(scale,4),F(133,2)+F(scale,4)
        assert low>max_w
        Y=lambda d,w:10000*((a+b-d)**2+Q+d*d+w*w)/(L+w)**2
        # H is strictly decreasing in d,w. The projection is attained
        # because the whole extreme rectangle meets both other tolerances.
        w0=bracket(lambda w:end+scale-Y(u,w),F(0),F(20))[0]
        w1=bracket(lambda w:end-scale-Y(l,w),F(0),F(20))[1]
        for d in (l,u):
            for w in (w0,w1):
                assert abs(100*(a+b-d)/(L+w)-p)<F(scale,20)
                assert abs(20000*(a-d)*(b-d)/(L+w)**2-h)<scale
        add(k,'anonymous one effective balance x'+str(scale),w0,w1)
        add(k,'stated effective balance x'+str(scale),low,upper)
        add(k,'stated balance share x'+str(scale),100*(a+b-u)/(L+upper),100*(a+b-l)/(L+low))
    k='Colusa'
    r=O[k]
    _,a,b,c,L,Q=list(portfolios(k,r,H[k],after[k][0]))[0]
    d0,d1=box(r)
    assert F('30.4')<100*a/L<=100*(a+b-d0)/L<F('30.45')
    add(k,'fixed roster share',100*(a+b-d1)/L,100*(a+b-d0)/L)
    add(k,'fixed roster pre',10000*(a*a+b*b+Q)/L**2)
    return {'diagnostics.csv':out}
if __name__=='__main__':
    for k,rows in diagnostics().items():(ROOT/'results'/k).write_bytes(export(k,rows))
