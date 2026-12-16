"""Identification under the three disclosed stock adjustments and one rebooking.
All sign and path checks for the level restriction use exact fractions.
"""
from model import *

def removed(a,b,d,p,h):
    # a loses the excluded stock, b is fixed. The observed buyer opens at zero.
    K=h/(2*p*p)
    u=b-d
    discr=u*u-4*K*b*u
    assert K>0 and discr>0
    z=decimal(discr).sqrt()
    return tuple(decimal(a+u)-(decimal(u)+j*z)/decimal(2*K) for j in (1,-1))
def limits(a,b,d,p,h,ed,ep,eh):
    # Large x gives the smaller exclusion. Monotonicity proved in the paper.
    v=[removed(a,b,d+i*ed,p-i*ep,h+i*eh)for i in (-1,1)]
    return [v[0][0],v[1][0],v[1][1],v[0][1]]
def bracket(f,lo,hi,steps=72):
    assert isinstance(lo,F) and isinstance(hi,F)
    assert f(lo)<0<f(hi)
    for _ in range(steps):
        m=(lo+hi)/2
        if f(m)>0:hi=m
        else:lo=m
    return lo,hi

class Jackson:
    def __init__(self,O,H):
        self.a,self.b,rivals=amounts(O['Jackson'],H['Jackson'])
        self.d,self.p,self.g,self.end=map(F,[O['Jackson'][i]for i in ('quoted_m','share_pct','change','post')])
        rivals['31266']/=2
        self.L=sum(rivals.values())
        self.Q=sum(q*q for q in rivals.values())
        self.v=F(386,2)
        T=self.L+self.a+self.b
        self.raw=(10000*(self.a**2+self.b**2+self.Q)/T**2,20000*self.a*self.b/T**2)
    def numbers(self,e,d,p,v):
        x=self.a+self.b-e-d
        s=p/100
        T=x/s
        w=T-x-d-self.L-v
        return (10000*(x*x+d*d+self.Q+v*v+w*w)/T**2,
                20000*(self.a-e-d)*(self.b-d)/T**2,w,T)
    def check_domain(self):
        # The same enclosing box works for both radii.
        d0=self.d-F(1,10)
        s0=(self.p-F(1,10))/100
        v0=self.v-F(1,2)
        mass=self.a+self.b-d0-s0*(self.L+d0+v0)/(1-s0)
        assert mass<210
        assert self.a+self.b-210-(self.d+F(1,10))>2*self.b
        assert self.numbers(177,d0,self.p+F(1,10),v0)[1]<self.g-2
        xmax=self.a+self.b-d0-177
        Lmax=self.L+self.d+F(1,10)+self.v+F(1,2)
        Rmin=self.Q+d0*d0+v0*v0
        hi=self.numbers(177,d0,self.p-F(1,10),v0)
        lo=self.numbers(210,self.d+F(1,10),self.p+F(1,10),self.v+F(1,2))
        assert lo[2]>-11 and hi[2]<90 and hi[3]<1120
        assert Lmax<733 and Rmin>152000 and xmax<300
        assert Rmin>Lmax*90 and (Rmin-Lmax*90)/xmax+d0>90
        assert Rmin>90*1120
        return mass
    def path(self,scale):
        # theta increases with d,p,v and decreases with final H.
        assert 1<=scale<=2
        self.check_domain()
        x=[]
        for j in range(-4,5):
            t=F(j,4)*scale
            d=self.d+t/20
            p=self.p+t/20
            v=self.v+t/4
            end=self.end-t
            l,u=bracket(lambda e:self.numbers(e,d,p,v)[0]-end,F(177),F(210))
            x.append((t,d,p,v,l,u))
        cert=[]
        for left,right in zip(x,x[1:]):
            t,d,p,v,l,u=left
            t1,d1,p1,v1,l1,u1=right
            assert u1<l
            # Every path point over [t,t1] is inside this box.
            gmin=self.numbers(l1,d1,p,v)[1]
            gmax=self.numbers(u,d,p1,v)[1]
            wmin=self.numbers(u,d1,p1,v1)[2]
            wmax=self.numbers(l1,d,p,v)[2]
            assert self.g-scale<gmin<=gmax<self.g+scale
            assert wmin>0
            cert.append(dict(radius=scale,start=fmt(t,2),stop=fmt(t1,2),z_min=fmt(l1,9),
                z_max=fmt(u,9),change_low=fmt(gmin,9),change_high=fmt(gmax,9),
                residual_min=fmt(wmin,9),residual_max=fmt(wmax,9)))
        # The brackets enclose the two sharp extrema.
        return x[-1][-2],x[0][-1],cert
    def moment_test(self):
        # Drop the reported amount for SECU, retain the count of two. At
        # baseline certify the entire large-x projection, using quarter-million strips.
        a,b=self.a,self.b
        l0,u0,l1,u1=limits(a,b,self.d,self.p,self.g,F('.05'),F('.05'),F(1))
        assert l0>187 and u0<215 and l1>253 and u1<270
        sums=[]
        # The extrema below enclose all H values, not just sampled points.
        for left,right in [(187,215),(253,270)]:
            cert=[]
            for k in range(4*left,4*right):
                e0,e1=F(k,4),F(k+1,4)
                s0,s1=(self.p-F('.05'))/100,(self.p+F('.05'))/100
                d0,d1=self.d-F('.05'),self.d+F('.05')
                T0=(a+b-d1-e1)/s1
                T1=(a+b-d0-e0)/s0
                w0=self.numbers(e1,d1,100*s1,F(0))[2]
                w1=self.numbers(e0,d0,100*s0,F(0))[2]
                assert w0>0
                lower=10000*(s0*s0+(d0*d0+self.Q+w0*w0/2)/T1**2)
                min_upper=10000*(s0*s0+(d0*d0+self.Q+w0*w0)/T1**2)
                max_lower=10000*(s1*s1+(d1*d1+self.Q+w1*w1/2)/T0**2)
                if left==187:
                    assert max_lower<self.end-1 and min_upper>self.end+1
                else:assert lower>self.end+1
                cert.append((lower,min_upper,max_lower))
            sums.append(dict(minimum=fmt(min(i[0]for i in cert)),min_top=fmt(min(i[1]for i in cert)),
                            max_bottom=fmt(max(i[2]for i in cert)),strips=len(cert),z_left=left,z_right=right))
        return sums
def adjusted():
    O,H=group()
    linkset=link(O,H)
    ex=[]
    def row(place,scenario,L,R,kind):
        ex.append(dict(market=place,case=scenario,quantity=kind,lower=fmt(L,9),upper=fmt(R,9)))
    for k in ['Akron','Canton','Jackson']:
        r=O[k]
        a,b,z=amounts(r,H[k])
        assert z.get(linkset[k][0],0)==0
        if k=='Akron':a,b=b,a
        d,p,h=map(F,(r['quoted_m'],r['share_pct'],r['change']))
        if k=='Canton':
            # d is a floor. The change at z=0 strictly decreases up to d=b.
            for scale in (1,2):
                ep=F(scale,20)
                ub=bracket(lambda x:h-scale-delta(a,b,x,0,p+ep),d,b-F(1))
                assert a+b-d<2*b
                row(k,'floor x'+str(scale),d,ub[1],'amount')
                T=limits(a,b,d,p,h,F(0),ep,F(scale))
                assert T[1]<0<T[2]
                row(k,'floor x'+str(scale),0,T[3],'exclusion')
            total=F('737.8')
            part=total-F(O['Akron']['quoted_m'])-F(O['Ash']['quoted_m'])
            ts=limits(a,b,part,p,h,F('.15'),F('.05'),F(1))
            row(k,'common aggregate',part-F('.15'),part+F('.15'),'amount')
            row(k,'common aggregate',ts[2],ts[3],'exclusion')
        else:
            if k=='Akron':
                ceiling=sum(deposit(x)for x in H[k]if x['CERT']==r['selling_cert'] and x['BRNUM']=='0')
                assert ceiling==F('1741.543')
            for scale in ([1,2] if k=='Akron' else [1]):
                ts=limits(a,b,d,p,h,F(scale,20),F(scale,20),F(scale))
                row(k,'large balance x'+str(scale),ts[0],ts[1],'exclusion')
                row(k,'small balance x'+str(scale),ts[2],ts[3],'exclusion')
                if k=='Akron':assert ts[1]<ceiling<ts[2]
    j=Jackson(O,H)
    cert=[]
    for scale in [1,2]:
        l,u,detail=j.path(scale)
        row('Jackson','joint x'+str(scale),l,u,'exclusion')
        cert.extend(detail)
    moment=j.moment_test()
    a,b,comp=amounts(O['Belfast'],H['Belfast'])
    assert comp.get(linkset['Belfast'][0],0)==0
    Q=sum(u*u for u in comp.values())
    T=a+b+sum(comp.values())
    raw=10000*(a*a+b*b+Q)/T**2
    assert F(3894)<raw<F(3896)
    for label in ('residual booked outside','residual retained'):
        d=F(O['Belfast']['quoted_m'])
        def end(t):
            u=b-t if label=='residual booked outside' else F(0)
            x=a+b-t-u
            return 100*x/(T-u),10000*(Q+x*x+t*t)/(T-u)**2
        vals=[end(t) for t in [d-F('.05'),d,d+F('.05')]]
        assert all(vals[0][j]>vals[1][j]>vals[2][j]for j in (0,1))
        for i,kind in [(0,'share'),(1,'HHI')]:row('Belfast',label,vals[2][i],vals[0][i],kind)
    return {'exclusions.csv':ex,'continuation.csv':cert,'anonymous.csv':moment}
if __name__=='__main__':
    for k,rows in adjusted().items():(ROOT/'results'/k).write_bytes(export(k,rows))
