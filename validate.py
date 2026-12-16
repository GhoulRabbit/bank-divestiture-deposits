"""Cross-check interval decisions via a different optimization problem.
At a fixed target k, optimize N-k*x*x itself over every face. Any singular
stationary flat continues to the boundary. All signs are rational.
"""
from itertools import product
from random import Random
from model import *
from robustness import edges,price
from levels import portfolios,COUNTS
from locations import address

def solve(A):
    A=[r[:]for r in A]
    for j in range(len(A)):
        k=next((i for i in range(j,len(A))if A[i][j]),None)
        if k is None:return None
        A[k],A[j]=A[j],A[k]
        A[j]=[q/A[j][j]for q in A[j]]
        for i in range(len(A)):
            if i!=j:A[i]=[q-A[i][j]*s for q,s in zip(A[i],A[j])]
    return [r[-1]for r in A]
def objective(bounds,c,k):
    # Variables a,b,d. The Hessian and constant gradient term are exact.
    L=[[0,1,-1],[1,0,-1],[-1,-1,2]]
    n=[1,1,-1]
    A=[[F(L[i][j])-2*k*n[i]*n[j]for j in range(3)]for i in range(3)]
    B=[0,0,c]
    values=[]
    for choices in product(*[(l,)if l==u else (l,u,None)for l,u in bounds]):
        x=list(choices)
        missing=[i for i,v in enumerate(x) if v is None]
        if missing:
            eq=[[A[i][j] for j in missing]+[-B[i]-sum(A[i][j]*w for j,w in enumerate(x)if w!=None)]for i in missing]
            y=solve(eq)
            if y is None:continue
            for i,r in zip(missing,y):x[i]=r
            if any(not lo<=v<=hi for v,(lo,hi)in zip(x,bounds)):continue
        a,b,d=x
        v=a+b-d
        values.append((v*v+(c+d)**2-a*a-b*b-c*c)/2-k*v*v)
    return min(values),max(values)
def quadratic(vals,r,rel):
    a,b,cs,d,w,p,h=vals
    B=[(z*(1-rel),z*(1+rel))for z in [a,b]]+[(d-w*r,d+w*r)]
    ks=[(h+i*r)/(2*(p+j*r/20)**2)for i,j in product((-1,1),repeat=2)]
    return any(objective(B,c*(1-rel),max(ks))[0]<=0 and
               objective(B,c*(1+rel),min(ks))[1]>=0 for c in cs)

def verify(outputs):
    O,H=group()
    J=link(O,H)
    C=outputs['comparison.csv']
    assert len(C)==22 and Counter((r['quoted_fit'],r['site_fit'])for r in C)=={(1,1):13,(1,0):8,(0,1):1}
    assert [(r['amount'],r['office'],r['office_fixed_total'])for r in outputs['sensitivity.csv']]==[
        (21,14,14),(19,12,11),(20,14,14),(22,15,15),(21,14,14),(21,14,14),(18,14,14)]
    assert len(read('orders.csv'))==10 and len(read('screen.csv'))==23
    assert len(read('snapshot.csv'))==2920 and len(read('follow.csv'))==362
    assert sum(int(r['rows'])for r in read('queries.csv'))==64582
    assert sum(not r['CERT']for r in read('follow.csv'))==72
    assert len({r['UNINUMBR']for r in read('snapshot.csv')})==2920
    assert len({r['source']for r in read('evidence.csv')})==28
    assert sum(x['coverage'] in O for x in outputs['locations.csv'])==93
    for k in COUNTS:
        seen=defaultdict(set)
        for i in H[k]:
            q=i['RSSDHCR']
            if q and int(q)>0:seen[q].add(i['CERT'])
        assert all(len(x)==1 for x in seen.values())
    acc=Counter()
    n=0
    for t in outputs['levels.csv']:
        if not t['level_fit']:continue
        n+=1
        k=t['market'];m=O[k];rad=F(t['radius'])
        acc[t['source'],t['radius']]+=1
        d,T,W,level,share,g=map(F,[t[v]for v in ('d','T','W','final_H','share','change')])
        a,b,c,L,Q=next(q[1:]for q in portfolios(k,m,H[k],J[k][0])if q[0]==t['full_thrift'])
        l,u=box(m,rad,J[k][1] if t['source']=='office'else None)
        assert l<=d<=u and W==T-L>=0
        assert share==100*(a+b-d)/T and abs(share-F(m['share_pct']))<=rad/20
        assert abs(g-F(m['change']))<=rad and abs(level-F(m['post']))<=rad
        q2=(level-g)*T*T/10000-a*a-b*b-Q
        assert W*W/max(1,t['unions'])<=q2<=W*W
        assert t['unions']or W==0
        assert level*T*T==10000*((a+b-d)**2+Q-c*c+(c+d)**2+q2)
    assert acc=={('quote','1'):19,('office','1'):12,('quote','2'):21,('office','2'):13}

    checks=0
    for t in outputs['robustness.csv']:
        k=t['scope']
        if k not in COUNTS:continue
        vals=price(O[k],H[k])[0](t['certificate'])
        for tag,rel in [('nominal',F(0)),('bp100',F('.01'))]:
            assert int(quadratic(vals,F(1),rel))==t[tag]
            checks+=1
    for k in ['2018-07','2019-16','2021-07']:
        rows=[t for t in outputs['robustness.csv']if t['scope']==k]
        for kind in ['balances','display']:
            for t in sorted([t for t in rows if t[kind+'_max']],key=lambda r:F(r[kind+'_max']))[:2]:
                values=[price(O[g],H[g])[0](t['certificate'])for g in COUNTS if O[g]['order']==k]
                scale=100 if kind=='balances' else 1
                lo=F(t[kind+'_min'])/scale-F('1e-8');hi=F(t[kind+'_max'])/scale+F('1e-8')
                def fit_at(t):
                    return all(quadratic(v,F(1),t)if kind=='balances'else quadratic(v,t,F(0))for v in values)
                assert fit_at(hi) and (lo<0 or not fit_at(lo))
                checks+=1
    rng=Random(140659)
    for _ in range(120):
        x,y=F(rng.randrange(4,100)),F(rng.randrange(4,100))
        d=F(rng.randrange(1,int(x+y)-1))
        A=(x,x+rng.randrange(1,50));B=(y,y+rng.randrange(1,50))
        D0=(d,min(x+y-F('0.1'),d+rng.randrange(1,7)))
        C0=(F(rng.randrange(12)),F(rng.randrange(12,50)))
        pair=edges(A,B,C0,D0)
        for j in (0,1):
            val,point=pair[j]
            assert objective([A,B,D0],C0[j],val)[j]==0
            checks+=1
    return f'{checks} independent quadratic checks. {n} level witnesses verified.'
