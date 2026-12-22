"""Concentration with a lead buyer and overlooked recipients.

All units are millions, percentage points, or HHI points. The lead gets
at least (1-e)d. The remaining ed can go to at most m other banks,
including m institutions with zero local deposits. An alternative model
fixes the second identity and limits its fraction to a closed interval.
No later ownership data enter the market construction.
"""
from fractions import Fraction as F
from dataclasses import dataclass
from itertools import chain,combinations
from functools import lru_cache
from segments import above,merge,overlap,subtract,compose

@dataclass(frozen=True)
class Market:
    name:str
    a:F
    b:F
    d0:F
    d1:F
    p:F
    h:F
    post:F
    n:int
    stock:tuple
    full:str=''
    width:F=F(1)
    def __post_init__(self):
        for k in ['a','b','d0','d1','p','h','post','width']:
            object.__setattr__(self,k,F(getattr(self,k)))
        object.__setattr__(self,'stock',tuple((i,F(x))for i,x in self.stock))
        assert min(self.a,self.b)>0 and 0<self.d0<=self.d1<self.a+self.b
        assert 0<=self.width<20*self.p and self.n>=0
        assert all(x>=0 for i,x in self.stock)
        assert len(dict(self.stock))==len(self.stock)
    def where(self,bank):
        return dict(self.stock).get(bank,F(0))
    @property
    def B(self):return self.a+self.b
    @property
    def L(self):return self.B+sum(c for i,c in self.stock)
    @property
    def Q(self):return self.a**2+self.b**2+sum(c*c for i,c in self.stock)
    @property
    def p0(self):return self.p-self.width/20
    @property
    def p1(self):return self.p+self.width/20

def markets(k,r,rows,n,level=True,width=1,site=None):
    from model import amounts,box
    a,b,z=amounts(r,rows)
    l,u=box(r,F(width),site)
    savings={t['CERT']for t in rows if t['BKCLASS']in('SB','SL')}
    if level:
        choices=[{f}for f in sorted(savings)] if k in ('Ash','Durham')else[set()]
    else:
        # A reduced test only uses a recipient's weight. Both weights
        # of each eligible thrift are allowed, independently by market.
        choices=[{j for j in s}for s in chain.from_iterable(
            combinations(sorted(savings),m) for m in range(len(savings)+1))]
    for full in choices:
        weights=tuple(sorted((i,v/(2 if i in savings-full else 1))for i,v in z.items()))
        yield Market(k,a,b,l,u,r['share_pct'],r['change'],r['post'],n,weights,'+'.join(sorted(full)),width)

def quad(m,c,other,e):
    """N(d) if the other recipient takes fraction e."""
    return (1-e+e*e,(1-e)*c+e*other-m.B,m.a*m.b)

def flexible(m,lead,limit,count=1):
    e=F(limit);c=m.where(lead)
    assert 0<=e<=F(1,2) and count>=1
    top=max([F(0)]+[v for key,v in m.stock if key!=lead])
    n0=quad(m,c,0,F(0));ne=quad(m,c,top,e)
    small=(1-e+e*e*F(count+1,2*count),(1-e)*c-m.B,m.a*m.b)
    return [(small,m.d0,m.d1)],[(q,m.d0,m.d1) for q in dict.fromkeys([n0,ne])]

def named(m,lead,second,l,u):
    """Return lower and upper candidates (quadratic, d_min, d_max)."""
    l,u=F(l),F(u)
    assert lead!=second and 0<=l<=u<=F(1,2)
    c,r=m.where(lead),m.where(second)
    high=[(quad(m,c,r,e),m.d0,m.d1) for e in sorted({l,u})]
    low=list(high)
    # An interior minimum requires (1-2u)d <= r-c <= (1-2l)d.
    if l<u and r>=c:
        x,y=max(m.d0,(r-c)/(1-2*l)),m.d1
        if u<F(1,2):y=min(y,(r-c)/(1-2*u))
        if x<=y:
            p=(F(3,4),(c+r)/2-m.B,m.a*m.b-(c-r)**2/4)
            low.append((p,x,y))
    return low,high

@lru_cache(maxsize=8000)
def envelope(m,level):
    # Z = h T^2 / 20000. For each T, all controls on Z are
    # closed intervals with quadratic endpoints.
    a=100*(m.B-m.d1)/m.p1
    b=100*(m.B-m.d0)/m.p0
    low=[((m.h-m.width)/20000,F(0),F(0))]
    high=[((m.h+m.width)/20000,F(0),F(0))]
    if level:
        L=m.L;Q=m.Q
        a=max(a,L)
        if not m.n:b=min(b,L)
        for side,target,j in ((-1,low,1),(1,high,max(1,m.n))):
            target.append(((m.post+side*m.width)/20000-F(1,2*j),L/j,-(Q+L*L/j)/2))
    parts=[(a,b)] if a<=b else []
    for l in low:
        for u in high:parts=above(parts,subtract(u,l))
    return parts,low,high

@lru_cache(maxsize=32000)
def candidates(B,p0,p1,a,b,c,l,u,lower):
    assert a>0
    # In every T fibre the available d interval is [l,u] clipped
    # by B-p1*T/100 and B-p0*T/100. Its endpoints and the stationary
    # point of the convex quadratic suffice.
    ds=[(F(0),l),(F(0),u),(-p1/100,B),(-p0/100,B)]
    if lower and l<=-b/(2*a)<=u:ds.append((F(0),-b/(2*a)))
    rows=[]
    for r,s in dict.fromkeys(ds):
        if r==0:
            lo,hi=100*(B-s)/p1,100*(B-s)/p0
        else:lo,hi=(u-s)/r,(l-s)/r
        rows.append((lo,hi,compose((a,b,c),(r,s)),(r,s)))
    return tuple(rows)

def side(m,base,curves,tests,lower):
    parts=[]
    for poly,l,u in curves:
        for a,b,q,d in candidates(m.B,m.p0,m.p1,*poly,l,u,lower):
            cells=overlap(base,[(a,b)])
            for test in tests:
                cells=above(cells,subtract(test,q)if lower else subtract(q,test))
                if not cells:break
            parts.extend(cells)
    return merge(parts)

def project(m,curves,level=True):
    """Exact projection onto total deposits T for a connected policy."""
    base,low,high=envelope(m,level)
    if not base:return []
    left=side(m,base,curves[0],high,True)
    return side(m,left,curves[1],low,False) if left else []

def quick(m,curves):
    """Independent reduced calculation with the denominator removed."""
    k=[(m.h+s*m.width)/(2*p*p)for p in (m.p0,m.p1)for s in (-1,1)]
    def test(side,k0,sgn):
        for poly,l,u in side:
            # sgn*(N(d)-k0*(B-d)^2)>=0
            a,b,c=subtract(poly,(k0,-2*k0*m.B,k0*m.B**2))
            if above([(l,u)],(sgn*a,sgn*b,sgn*c)):return True
        return False
    return test(curves[0],max(k),-1) and test(curves[1],min(k),1)

def fit(m,curves,level=True):
    if not quick(m,curves):return False
    return not level or bool(project(m,curves,True))

def grid(check,scale=10**7,maximum=None):
    """First integer j with check(j/scale), for a monotone predicate."""
    stop=scale//2 if maximum is None else maximum
    if check(F(0)):return 0
    if not check(F(stop,scale)):return None
    l,h=0,stop
    while l+1<h:
        m=(l+h)//2
        if check(F(m,scale)):h=m
        else:l=m
    assert check(F(h,scale)) and not check(F(h-1,scale))
    return h
