"""Closed sets on the real line cut out by rational quadratics.

Only exact rational arithmetic and comparisons of real quadratic roots
are used. In particular a single common endpoint counts as a solution.
"""
from fractions import Fraction as F
from math import gcd,lcm,isqrt
from functools import total_ordering,lru_cache

@total_ordering
class Irrational:
    __slots__=('a','b','c','s','disc','key','high','low')
    def __init__(self,a,b,c,s):
        # A positive leading coefficient and a primitive irreducible
        # quadratic make equality of roots a purely integer test.
        assert a>0 and gcd(a,b,c)==1 and s in (-1,1)
        self.a,self.b,self.c,self.s=a,b,c,s
        self.disc=b*b-4*a*c
        assert self.disc>0 and isqrt(self.disc)**2!=self.disc
        self.key=(a,b,c,s)
        self.low,self.high=self.enclose(40)
    def __hash__(self):return hash(self.key)
    def __eq__(self,x):
        return isinstance(x,Irrational) and x.key==self.key
    def __lt__(self,x):
        if self==x:return False
        if isinstance(x,Irrational):
            if self.high<=x.low:return True
            if self.low>=x.high:return False
            # Refinement terminates because equality was checked first.
            k=80
            while True:
                a,b=self.enclose(k);c,d=x.enclose(k)
                if b<=c:return True
                if d<=a:return False
                k*=2
        if isinstance(x,(F,int)):
            if self.high<=x:return True
            if self.low>=x:return False
            y=2*self.a*x+self.b
            return (y>0 and y*y>self.disc) if self.s>0 else (y>=0 or y*y<self.disc)
        return NotImplemented
    def enclose(self,bits):
        n=1<<bits;k=isqrt(self.disc*n*n)
        j=-self.b*n+self.s*k-(self.s<0)
        return F(j,2*self.a*n),F(j+1,2*self.a*n)
    def __str__(self):
        return 'root('+','.join(map(str,self.key))+')'
    __repr__=__str__

@lru_cache(maxsize=60000)
def roots(a,b,c):
    assert a>0
    m=gcd(a,b,c)
    a,b,c=a//m,b//m,c//m
    d=b*b-4*a*c
    if d<0:return ()
    k=isqrt(d)
    if k*k==d:return (F(-b-k,2*a),F(-b+k,2*a))
    return (Irrational(a,b,c,-1),Irrational(a,b,c,1))

def subtract(p,q):
    return tuple(a-b for a,b in zip(p,q,strict=True))

def evalp(p,x):
    a,b,c=p
    return (a*x+b)*x+c

def compose(p,d):
    # p(d_1 T + d_0)
    a,b,c=p;e,f=d
    return (a*e*e,(2*a*f+b)*e,(a*f+b)*f+c)

def above(pieces,coeff):
    """Intersect a finite union of closed intervals with q(T)>=0."""
    if not pieces:return []
    a,b,c=coeff
    if a==0:
        if b==0:return pieces if c>=0 else []
        y=F(-c,b)
        if b>0:return [(max(x,y),v)for x,v in pieces if v>=y]
        return [(x,min(y,v))for x,v in pieces if x<=y]
    scale=lcm(a.denominator,b.denominator,c.denominator)
    if a<0:scale=-scale
    z=roots(int(scale*a),int(scale*b),int(scale*c))
    if not z:return pieces if a>0 else []
    l,r=z
    if a<0:return [(max(x,l),min(v,r))for x,v in pieces if v>=l and x<=r]
    if l==r:return pieces
    out=[]
    for x,v in pieces:
        if x<=l:out.append((x,min(v,l)))
        if v>=r:out.append((max(x,r),v))
    return out

def merge(parts):
    z=[]
    for l,h in sorted(parts):
        assert l<=h
        if z and l<=z[-1][1]:z[-1]=(z[-1][0],max(h,z[-1][1]))
        else:z.append((l,h))
    return z

def overlap(left,right):
    return merge((max(a,c),min(b,d)) for a,b in left for c,d in right if a<=d and c<=b)

def interior(lo,hi):
    if lo==hi:return lo
    assert lo<hi
    k=32
    while True:
        a=lo.enclose(k)[1] if isinstance(lo,Irrational) else F(lo)
        b=hi.enclose(k)[0] if isinstance(hi,Irrational) else F(hi)
        if a<b:return (a+b)/2
        k*=2

def tests():
    r,s=roots(1,0,-2)
    assert r<-1<s and F(141421,100000)<s<F(141422,100000)
    assert above(above([(0,2)],(1,0,-2)),(-1,0,2))==[(s,s)]
    assert above([(0,2)],(-4,4,-1))==[(F(1,2),F(1,2))]
    assert above([(0,2)],(-1,0,-1))==[]
    assert above([(0,2)],(1,0,1))==[(0,2)]
    assert above([(0,2)],(0,0,-1))==[]
    k=10**95
    u=roots(k,0,-2*k-1)[1]
    assert u>s and s<interior(s,u)<u and -2<r<-1
    assert s==roots(5,0,-10)[1] and u!=s
    a,b=roots(9,-12,3)
    assert a==F(1,3) and b==1
    assert merge([(0,a),(a,b),(r,s)])==[(r,s)]
if __name__=='__main__':tests()
