"""Exact alternative transactions and bounds using higher power sums.

The comparator is the single historical certificate, inferred by office
linkage for this exercise. Initial stocks, denominators, merging balances
and total credited sale stay fixed in the comparison.
"""
from fractions import Fraction as F
from screens import blocks,names,ORDERS,SCALE
from remedy import grid
from packages import sites,partitions

REFERENCE={'2018-07':'17393','2019-16':'4977','2021-07':'4360'}
BASE=10**12

def effective(c,r,d,t):
    return c+(r-c)*t-d*t*(1-t)

def twin(c,r,lo,hi,goal,e,uniform):
    # For each d the image of the fraction interval is connected.
    # Both extreme values are nonincreasing functions of d.
    a,b=(lo,hi) if uniform else (hi,lo)
    t=max(0,min(e,(a+c-r)/(2*a)))
    return effective(c,r,a,t)<=goal<=max(c,effective(c,r,b,e))

def roster(block):
    assert all(len(v)==1 for v in block.values())
    return [v[0]for v in block.values()]

def replace_all(block,ref):
    group=roster(block)
    scope=names(block)
    for who in scope:
        if who==ref:continue
        # An independent outside bank is available when the lead itself is outside.
        other=[i for i in scope if i!=who]+(['outside2'] if who=='outside' else [])
        def matches(m,i,e,all_d):
            return twin(m.where(who),m.where(i),m.d0,m.d1,m.where(ref),e,all_d)
        def any_local(m,e,all_d):
            top=max(other,key=m.where)
            bottom=min(other,key=m.where)
            return matches(m,top,e,all_d) or matches(m,bottom,e,all_d)
        for uniform in (False,True):
            local=grid(lambda e:all(any_local(m,e,uniform)for m in group),SCALE)
            pairs=[]
            if local is not None:
                for i in other:
                    z=grid(lambda e:all(matches(m,i,e,uniform)for m in group),SCALE)
                    if z is not None:pairs.append((z,i))
            same,j=min(pairs) if pairs else (None,'')
            assert same is None or local<=same
            yield dict(reference=ref,lead=who,quantifier='every' if uniform else 'some',
                       local_tick=local,fixed_tick=same,fixed_second=j,denominator=SCALE)

def possible_many(m,who,ref,e,tolerance):
    # Necessary condition even for infinitely divisible remainders.
    c=m.where(who)
    r=max([w for j,w in m.stock if j!=who]+[F(0)])
    a=m.p0/(m.B-m.d0)
    slack=tolerance/(2*m.d0*a*a)
    lo=c-(c+m.d1)*e+m.d1*e*e/2
    hi=max(c,effective(c,r,m.d0,e))
    return lo-slack<=m.where(ref)<=hi+slack

def moments(block):
    ms=roster(block)
    e=F(1,20)
    out=[]
    for who in names(block):
        fails=[m.name for m in ms if not possible_many(m,who,'4977',e,F(1,4))]
        out.append(dict(lead=who,failed_at_quarter='|'.join(fails)))
    assert [i['lead']for i in out if not i['failed_at_quarter']]==['4977','7888']
    m=block['Winston'][0]
    a=m.p0/(m.B-m.d0)
    gap=m.where('4977')-m.where('7888')
    mu=m.where('4977')+m.d1/2
    bounds=[]
    for tol in [0,F(1,10),F(1,4)]:
        z=tol/(2*m.d0*a*a)
        s=gap-z
        assert s>0
        floor=(1-e)*s*s/e+(1-e)*s*m.d0-e**3*m.d1**2/12-2*mu*z
        bound=3*m.d0*a**3*floor
        assert bound>F('2.11')
        bounds.append(dict(share_limit=e,hhi_error=tol,minimum_scale=a,
                           mean_error_ceiling=z,gap_floor=s,cubic_lower=bound))
    # The unadjusted, pre-remedy calculation uses its own denominator.
    U=100*m.a/F('80.25')
    cap=10000*m.Q/U**2
    assert cap<6520
    return dict(moment_exclusions=out,cubic_bounds=bounds,
                raw_roster=[dict(market=k,bank_count=sum(v>0 for _,v in b[0].stock),
                            unions=b[0].n,pre=10000*b[0].Q/b[0].L**2,
                            gain=20000*b[0].a*b[0].b/b[0].L**2,
                            total_floor=U if k=='Winston' else '',
                            initial_ceiling=cap if k=='Winston' else '')
                            for k,b in block.items()])

def bracket(c,r,d,target):
    if c==target:return F(0),F(0)
    # The first crossing on [0,.05] is unique for these certificates.
    assert r<c or r-c>d
    def crossed(t):
        return (effective(c,r,d,t)-target)*(target-c)>=0
    j=grid(crossed,BASE,BASE//20)
    assert j
    return F(j-1,BASE),F(j,BASE)

def direct(c,r,d,t):
    x=d*(1-t)
    y=d*t
    u=effective(c,r,d,t)
    def excess(n):return (c+x)**n-c**n+(r+y)**n-r**n-((u+d)**n-u**n)
    assert excess(2)==0
    assert excess(3)==3*x*y*(c-r+x)*(c-r-y)/d

def office_check(block,owners):
    # CresCom always works at the sharp share cap. Carter works at 5%.
    # Two further rows allow the secondary to depend on the amount.
    ws=block['Winston'][0]
    du=block['Durham'][0]
    cases=[(ws,'3511','190731',ws.d0,ws.d1),
           (du,'57135','190706',du.d0,du.d1),
           (du,'58596','190706',du.d0,du.d1),
           (du,'23220','190706',du.d0,F(1100)),
           (du,'15019','190706',F(1100),du.d1)]
    result=[]
    for m,j,i,l,h in cases:
        c,r,s=m.where('7888'),m.where(j),m.where('4977')
        z=sites(owners[m.name][2])
        w=F(dict(z)[i],sum(v for k,v in z))
        for d in (l,h):
            a,b=bracket(c,r,d,s)
            direct(c,r,d,a)
            direct(c,r,d,b)
            assert w>b and w-a<F('0.007')
            result.append(dict(market=m.name,secondary=j,site=i,weight=w,amount=d,
                               t_floor=a,t_ceiling=b,tv_floor=w-b,tv_ceiling=w-a))
    assert result[0]['t_ceiling']<result[1]['t_floor']
    for k in [2,3,6,7,8,9]:assert result[k]['t_ceiling']<result[1]['t_floor']
    for k in [1,4,5,6,7,8,9]:assert result[k]['tv_ceiling']<result[0]['tv_floor']
    e=F(1,20)
    top=ws.where('3511')
    c=ws.where('7888')
    target=ws.where('4977')
    # No alternative single secondary reaches the target at the low endpoint.
    assert [i for i,r in ws.stock if i!='7888' and
            twin(c,r,ws.d0,ws.d0,target,e,True)]==['3511']
    assert effective(c,top,ws.d1,result[1]['t_floor'])<target
    # A second distinct secondary requires two or more offices, even
    # allowing the office masses to change within a TV budget.
    for w,ids in partitions(sites(owners['Winston'][2])):
        if len(ids)>=2:assert w-e>result[0]['tv_ceiling']
        if ids!=('190731',):
            assert max(w-result[0]['t_ceiling'],result[0]['t_floor']-w)>result[0]['tv_ceiling']
    for k in block:
        if k not in ('Durham','Winston'):
            m=block[k][0]
            assert m.where('4977')==m.where('7888')==0
    return result

def generate(grouped,owners):
    out=[]
    for key in ORDERS:
        ref=REFERENCE[key]
        block=grouped[key]
        assert all(owners[k][0]==ref for k in block)
        for row in replace_all(block,ref):out.append(dict(order=key,**row))
    block=grouped['2019-16']
    return dict(twins=out,assignments=office_check(block,owners),**moments(block))

if __name__=='__main__':
    from model import group,link
    rs,h=group()
    out=generate(blocks(rs,h,True),link(rs,h))
    for order in ORDERS:
        for metric in ('local_tick','fixed_tick'):
            print(order,metric,sorted((i[metric],i['lead'],i['fixed_second'])
                  for i in out['twins'] if i['order']==order and
                  i['quantifier']=='every' and i[metric] is not None)[:2])
