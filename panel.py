"""Construct the benchmark and its falsification checks before formatting the paper."""
from model import *
from itertools import product

BOXES=[
 ('display',F('.05'),F(1),F(1),False),
 ('half HHI',F('.05'),F('.5'),F(1),False),
 ('fixed amount',F('.05'),F(1),F(0),False),
 ('double',F('.1'),F(2),F(2),False),
 ('narrow share',F('.025'),F(1),F(1),False),
 ('wide share',F('.1'),F(1),F(1),False),
 ('seller cap',F('.05'),F(1),F(1),True)]
def strs(x):return ' '.join(map(str,sorted(x)))
def preaudit(O,H,K):
    # No follow-up file or identities supplied to this stage.
    csets={}
    stock_rows=[]
    joint=[]
    for variant,ep,eh,mult,cap in BOXES:
        if cap:continue
        pre={k:candidates(O[k],H[k],mult,ep,eh)for k in K}
        for k in K:
            r=O[k]
            a,b,z=amounts(r,H[k])
            d1,d2=box(r,mult)
            p,h=map(F,(r['share_pct'],r['change']))
            l,u=stock(a,b,d1,d2,p,h,ep,eh)
            kept,entry=pre[k]
            assert entry==(l<=0<=u)
            csets[variant,k]=kept,entry
            stock_rows.append(dict(variant=variant,market=k,stock_low=fmt(l),stock_high=fmt(u),
                                   zero=int(entry),n_local=len(kept),candidate_certs=strs(kept)))
        for no in dict.fromkeys(O[k]['order'] for k in K):
            groupkeys=[k for k in K if O[k]['order']==no]
            found,zero=common(groupkeys,O,H,pre)
            joint.append(dict(variant=variant,order=no,markets='|'.join(groupkeys),
                              possible_elsewhere=int(zero),joint_certs=strs(found)))
    return stock_rows,joint,csets
def summarize(O,H,K,L):
    rows=[]
    for k,r in O.items():
        a,b,z=amounts(r,H[k])
        cert,site,lines,name=L[k]
        rows.append(dict(market=k,design=r['design'],a=fmt(a,3),b=fmt(b,3),office_sum=fmt(site,3),
                         historical_stock=fmt(z.get(cert,F(0)),3),next_cert=cert,next_name=name,
                         positive_links=len(lines),linked_ids=strs([x['UNINUMBR']for x in lines])))
    return rows
def sensitivity(O,H,K,L):
    out=[]
    for variant,ep,eh,mult,cap in BOXES:
        v={k:fit(k,O[k],H[k],L[k],ep,eh,mult,cap)for k in K}
        count=lambda j:sum(t[j]for t in v.values())
        out.append(dict(variant=variant,share_error=float(ep),change_error=float(eh),
                       amount_width_factor=float(mult),cap=int(cap),n=len(K),
                       amount=count(0),office=count(1),office_fixed_total=count(2),
                       order_only='|'.join(k for k,w in v.items() if w[0] and not w[1]),
                       office_only='|'.join(k for k,w in v.items() if w[1] and not w[0]),
                       neither='|'.join(k for k,w in v.items()if not w[0]and not w[1])))
    return out
def base_table(O,H,K,L,csets):
    out=[]
    for k in K:
        r=O[k]
        a,b,z=amounts(r,H[k])
        d,p,h=map(F,(r['quoted_m'],r['share_pct'],r['change']))
        cert,site,lines,name=L[k]
        c=z.get(cert,F(0))
        if c>0:assert all(i['BKCLASS'] in ('SM','N','NM') for i in H[k] if i['CERT']==cert)
        l,u=box(r)
        lo,hi=stock(a,b,l,u,p,h)
        v,w,f=fit(k,r,H[k],L[k])
        prior,entry=csets['display',k]
        assert (cert in prior if c else entry)==bool(v)
        assert ((lo<=decimal(c)<=hi)==bool(v))
        nominal=delta(a,b,d,c,p)
        new=delta(a,b,d,0,p)
        bysite=delta(a,b,site,c,p)
        fix=2*p*p*((a-site)*(b-site)+c*site)/(a+b-d)**2
        out.append(dict(market=k,order=r['order'],a=fmt(a,3),b=fmt(b,3),
                 quoted=fmt(d,1),site=fmt(site,3),stock=fmt(c,3),
                 stock_low=fmt(lo),stock_high=fmt(hi),p=str(r['share_pct']),change=str(h),
                 at_quote=fmt(nominal),at_zero_stock=fmt(new),at_site=fmt(bysite),
                 site_fixed_total=fmt(fix),quoted_fit=v,site_fit=w,fixed_total_fit=f,
                 quoted_above_seller=int(l>b),zero_possible=int(entry),num_local=len(prior)))
    return out
def inverse(O,H,L):
    out=[]
    for k,r in O.items():
        if r['design'] not in ('inverse','appendix'):continue
        a,b,z=amounts(r,H[k])
        cert,site,_,_=L[k]
        c=z.get(cert,F(0))
        p,h=F(r['share_pct']),F(r['change'])
        for w in ((0,F(1,2),1)if k=='Buffalo'else (1,)):
            v=c*w
            roots2=transfers(a,b,v,p,h)
            for num,(lo,hi) in enumerate(roots2,1):
                smin=max(D(0),lo)
                smax=min(decimal(b),hi)
                tmin=decimal(a+b)
                # A positive denominator includes both participants and the buyer.
                tmax=(decimal(a+b)-smin)*100/decimal(p-F('.05'))
                out.append(dict(market=k,weight=fmt(w,1),site=fmt(site,3),credit=fmt(v,3),
                           root=num,d_low=fmt(lo),d_high=fmt(hi),
                           min_physical_test=int(smin<=smax and tmax>=tmin+decimal(v)),
                           site_in_interval=int(lo<=decimal(site)<=hi),
                           site_fit=int(possible(a,b,site,site,v,p,h)),at_site=fmt(delta(a,b,site,v,p))))
    return out
def stress(O,H,K,L):
    # Minimal common multiplicative increase in all three half-widths.
    # Report the closure for zero recipient stock and for each of the two transfer measures.
    out=[]
    for k in K:
        r=O[k]
        a,b,z=amounts(r,H[k])
        cert,site,_,_=L[k]
        p,h=F(r['share_pct']),F(r['change'])
        c=z.get(cert,F(0))
        row={'market':k}
        for label,dd,cc in [('quoted',None,c),('site',site,c),('zero',None,F(0))]:
            def ok(t):
                l,u=box(r,t,dd)
                return possible(a,b,l,u,cc,p,h,t/20,t)
            x=F(0)
            y=F(8)
            if not ok(y):
                row[label]='>8'
                continue
            for _ in range(28):
                mid=(x+y)/2
                if ok(mid): y=mid
                else:x=mid
            row[label]=fmt(y)
        out.append(row)
    return out
def panel():
    O,H=group()
    K=[k for k,r in O.items()if r['design']=='base']
    assert len(K)==22
    stocks,joint,csets=preaudit(O,H,K)
    L=link(O,H)
    rows=summarize(O,H,K,L)
    base=base_table(O,H,K,L,csets)
    sens=sensitivity(O,H,K,L)
    inverse_rows=inverse(O,H,L)
    tol=stress(O,H,K,L)
    return {'ledger.csv':rows,'candidates.csv':stocks,'common.csv':joint,
            'comparison.csv':base,'sensitivity.csv':sens,'inverse.csv':inverse_rows,'stress.csv':tol}
if __name__=='__main__':
    for k,r in panel().items():(ROOT/'results'/k).write_bytes(export(k,r))
