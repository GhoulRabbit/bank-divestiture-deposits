"""Cross-check the new code against the older solver and direct balance books."""
from fractions import Fraction as F
from dataclasses import replace
from levels import COUNTS,levels
from remedy import markets,flexible,named,quick,project
from segments import tests,interior
from twins import bracket
from screens import blocks,names
from model import possible

def direct(m,lead,other,d,y):
    # Positions in the balance ledger, without using an effective credit.
    x=d-y
    c,r=m.where(lead),m.where(other)
    return ((m.a+m.b-d)**2+(c+x)**2+(r+y)**2-m.a**2-m.b**2-c*c-r*r)/2

def fibre(m,lead,other,l,u,T):
    """Enumerate the edges and the free stationary point in (d,y)."""
    if T<m.L or (m.n==0 and T!=m.L):return False
    left=max(m.d0,m.B-m.p1*T/100)
    right=min(m.d1,m.B-m.p0*T/100)
    if left>right:return False
    c,r=m.where(lead),m.where(other)
    candidates=[]
    def add(d,y):
        if left<=d<=right and l*d<=y<=u*d:
            candidates.append(direct(m,lead,other,d,y))
    for d in (left,right):
        add(d,l*d)
        add(d,u*d)
        add(d,(d+c-r)/2)
    for s in (l,u):
        def f(x):return direct(m,lead,other,x,s*x)
        # Interpolate along each sloping edge independently.
        a=(f(1)+f(-1)-2*f(0))/2
        b=(f(1)-f(-1))/2
        assert a>0
        d=-b/(2*a)
        add(d,s*d)
    # 2d-y=B-c, 2y-d=c-r.
    d=(2*m.B-c-r)/3
    add(d,(d+c-r)/2)
    W=T-m.L
    low=max(min(candidates), (m.h-m.width)*T**2/20000,
          ((m.post-m.width)*T**2/10000-m.Q-W**2)/2)
    high=min(max(candidates),(m.h+m.width)*T**2/20000,
          ((m.post+m.width)*T**2/10000-m.Q-W**2/max(m.n,1))/2)
    return low<=high

def cells(m,lead,other,l,u):
    curves=named(m,lead,other,l,u)
    assert bool(project(m,curves,False))==quick(m,curves)
    sol=project(m,curves)
    edges=sorted([m.L,100*(m.B-m.d0)/m.p0,100*(m.B-m.d1)/m.p1]
                 +[z for pair in sol for z in pair])
    probes={v for v in edges if isinstance(v,F)}
    for x,y in zip(edges,edges[1:]):
        if x<y:probes.add(interior(x,y))
    for T in probes:
        assert any(a<=T<=b for a,b in sol)==fibre(m,lead,other,l,u,T)
    return len(probes)

def regression(rs,hist,owners):
    tests()
    before=(1,39,41,1599)
    a=(0,42,1638,0)
    b=(1638,0,0,42)
    assert sum(a)==sum(b)==1680 and max(a)==max(b)==F('0.975')*sum(a)
    def moment(x,k):return sum((i+j)**k for i,j in zip(before,x))
    assert [moment(a,k)==moment(b,k) for k in range(1,5)]==[True,True,True,False]
    old=levels()['levels.csv']
    assert len(old)==88
    examples=[]
    for row in old:
        k=row['market']
        who,site=owners[k][:2]
        v=site if row['source']=='office' else None
        variants=list(markets(k,rs[k],hist[k],COUNTS[k],True,F(row['radius']),v))
        checks=[flexible(m,who,0)for m in variants]
        full=any(project(m,q) for m,q in zip(variants,checks))
        short=any(project(m,q,False) for m,q in zip(variants,checks))
        assert (int(full),int(short))==(row['level_fit'],row['reduced'])
        if row['radius']!='1' or row['source']!='quote' or rs[k]['order']!='2019-16':continue
        # Validate seven original witnesses. At the adjacent bracketing
        # fractions, the new concentration differences have opposite signs.
        m=next(m for m in variants if m.full==row['full_thrift'])
        d,T,W,J,g,p=map(F,[row[j]for j in ('d','T','W','final_H','change','share')])
        assert W==T-m.L and m.d0<=d<=m.d1 and p==100*(m.B-d)/T and m.p0<=p<=m.p1
        assert abs(g-m.h)<=1 and abs(J-m.post)<=1
        remaining=(J-g)*T**2/10000-m.Q
        assert W*W/max(1,m.n)<=remaining<=W*W
        second={'Winston':'3511','Durham':'57135'}.get(k,'outside')
        c,r,target=m.where('7888'),m.where(second),m.where(who)
        l,u=bracket(c,r,d,target)
        def discrepancy(t):
            return 20000*direct(m,'7888',second,d,t*d)/T**2-g
        assert discrepancy(l)*discrepancy(u)<=0
        if u:
            # Nearest thousand-dollar allocation. Upper bound over the
            # entire amount band since 0 <= 2y <= d.
            size=F(1,2000)
            cap=2*(m.p1/(m.B-m.d1))**2*(max(abs(r-c),abs(r-c-m.d1))*size+size**2)
            assert cap<F('0.00006') and abs(g-m.h)+cap<=1 and abs(J-m.post)+cap<=1
        assert 20000*direct(m,who,'outside',d,F(0))/T**2==g
        examples.append(dict(market=k,reference=who,lead='7888',second=second if u else '',
             d=d,T=T,W=W,union_sum_squares=remaining,p=p,h=g,J=J,
             t_low=l,t_high=u,error_left=discrepancy(l),error_right=discrepancy(u)))
    assert len(examples)==7
    probes=comparisons=0
    for block in blocks(rs,hist,True).values():
        for k,variants in block.items():
            for m in variants:
                for lead in names(block):
                    one=possible(m.a,m.b,m.d0,m.d1,m.where(lead),m.p,m.h)
                    assert one==bool(project(m,flexible(m,lead,0),False))
                    for limit in (F('0.05'),F('0.5')):
                        for n in (1,2):
                            curves=flexible(m,lead,limit,n)
                            assert bool(project(m,curves,False))==quick(m,curves)
                            comparisons+=1
                    comparisons+=1
                lead=owners[k][0]
                largest=max((j for j,w in m.stock if j!=lead),key=m.where,default='outside')
                for other in sorted({'outside',largest}):
                    for l,u in [(F(0),F(1,2)),(F(1,80),F(1,20)),(F(1,30),F(1,30))]:
                        probes+=cells(m,lead,other,l,u)
                # Exact zero-width recovery of a synthetic ledger cell.
                c=lead
                sec='outside'
                d=(m.d0+m.d1)/2
                t=F(1,26)
                T=m.L
                z=direct(m,c,sec,d,t*d)
                pin=replace(m,d0=d,d1=d,width=0,p=100*(m.B-d)/T,
                            h=20000*z/T**2,post=(m.Q+2*z)*10000/T**2)
                assert project(pin,named(pin,c,sec,t,t))==[(T,T)]
                assert not project(replace(pin,post=pin.post+F(1,10**45)),named(pin,c,sec,t,t))
    print(f'Checked 88 prior decisions, {comparisons} reduced projections and {probes} denominator probes.')
    return examples
