"""Exhaustive screens for common leads. No linked identity enters the ranking."""
from collections import defaultdict
from fractions import Fraction as F
from remedy import markets,grid,flexible,named,fit,project,quick
from packages import local,sites,options
from levels import COUNTS
from model import link,group

SCALE=10**9
ORDERS=('2018-07','2019-16','2021-07')

def blocks(rs,hist,level):
    out=defaultdict(dict)
    for k,n in COUNTS.items():
        r=rs[k]
        out[r['order']][k]=list(markets(k,r,hist[k],n,level))
    return dict(sorted(out.items()))

def names(block):
    # One representative for a bank absent from every market.
    return sorted({i for variants in block.values() for i,c in variants[0].stock if c}|{'outside'})

def screens(rs,hist):
    panel=[]
    by_site=[]
    details=[]
    for level in (False,True):
        mode='level' if level else 'reduced'
        for order,block in blocks(rs,hist,level).items():
            for who in names(block):
                for n in (1,2):
                    def run(k,e):
                        return any(fit(m,flexible(m,who,e,n),level) for m in block[k])
                    # Failed markets can only rule out more leads as e falls.
                    def common(e):
                        return all(run(k,e) for k in block)
                    val=grid(common,SCALE)
                    bnd=F(SCALE//2 if val is None else max(0,val-1),SCALE)
                    fail='|'.join(k for k in block if not run(k,bnd))
                    panel.append(dict(order=order,test=mode,lead=who,others=n,
                                      upper_tick=val,denominator=SCALE,failed_below_or_at_half=fail))
                    if n==1 and val is not None:
                        for k in block:
                            m=next(m for m in block[k] if fit(m,flexible(m,who,F(val,SCALE)),level))
                            e=F(val,SCALE)
                            good=[i for i,c in options(m,who) if fit(m,named(m,who,i,0,e),level)]
                            assert good
                            if fit(m,flexible(m,who,0),level):good=['none needed']
                            details.append(dict(order=order,test=mode,lead=who,market=k,
                                                upper_tick=val,full_thrift=m.full,partners='|'.join(good)))
    # Historical office lists enter only the separate sensitivity analysis.
    owners=link(rs,hist)
    for level in (False,True):
        for order,block in blocks(rs,hist,level).items():
            if order not in ORDERS:continue
            for who in names(block):
                found={k:local(ms,who,sites(owners[k][2]),level) for k,ms in block.items()}
                top=max(t[0] for t in found.values()) if all(found.values()) else None
                for k,t in found.items():
                    q,partner,ids,lo,hi,f=t if t else (None,'',(),None,None,'')
                    by_site.append(dict(order=order,test='level' if level else 'reduced',
                        lead=who,market=k,common_fraction=top,local_fraction=q,
                        second=partner,offices='|'.join(ids),full_thrift=f))
    return dict(lead=panel,partners=details,offices=by_site)

def frictions(rs,hist,owners):
    out=[]
    for level in (False,True):
        for k,who in [('Cadillac','4360'),('Columbus','14561'),('Durham','7888'),('Winston','7888')]:
            mode='level' if level else 'reduced'
            ms=list(markets(k,rs[k],hist[k],COUNTS[k],level))
            z=sites(owners[k][2])
            tv=grid(lambda t:local(ms,who,z,level,tv=t) is not None,SCALE)
            q,partner,ids,lo,hi,f=local(ms,who,z,level,tv=F(tv,SCALE))
            for regime in ('unrestricted','incumbent'):
                def test(e):
                    if regime=='unrestricted':
                        return any(fit(m,flexible(m,who,e),level) for m in ms)
                    return any(fit(m,named(m,who,i,0,e),level)
                          for m in ms for i,v in options(m,who) if v>0)
                u=grid(test,SCALE)
                good=[i for m in ms for i,v in options(m,who)
                      if (v or regime=='unrestricted') and u is not None
                      and fit(m,named(m,who,i,0,F(u,SCALE)),level)]
                out.append(dict(test=mode,market=k,lead=who,policy=regime,share_tick=u,
                    partners='|'.join(sorted(set(good))),denominator=SCALE,
                    unrestricted_tv_tick=tv,pro_rata=q,office_partner=partner,ids='|'.join(ids)))
    return out

if __name__=='__main__':
    rs,hist=group()
    d=screens(rs,hist)
    print({k:len(v)for k,v in d.items()})
    for row in frictions(rs,hist,link(rs,hist)):print(row)
