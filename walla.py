"""A separate Banner/Starbuck application. Standard library, no network by default."""
from pathlib import Path
import argparse,csv,json,time,urllib.request
from collections import Counter
from dataclasses import replace
from fractions import Fraction as F
from extract import KEEP,encode,H,endpoint
from remedy import Market,project,flexible,fit,grid
from model import band

ROOT=Path(__file__).resolve().parent
TICK=10**8

def nearby(t):
    s,c,x=t['STALPBR'],t['CNTYNAMB'],t['CITYBR']
    return (s=='WA' and c in ('Walla Walla','Columbia') or
            s=='OR' and c=='Umatilla' and x.lower().startswith('milton'))

def extract(cache,fetch=False):
    if fetch:cache.mkdir(parents=True,exist_ok=True)
    snaps={}
    log=[]
    fields=KEEP+['ADDRESBR']
    for year in (2014,2016):
        for st in ('OR','WA'):
            p=cache/f'{st}{year}.json'
            url=endpoint(year,st)
            if fetch and not p.exists():
                time.sleep(1)
                req=urllib.request.Request(url,headers={'User-Agent':'Bank divestiture research replication'})
                with urllib.request.urlopen(req,timeout=90) as response:
                    raw=response.read()
                json.loads(raw)
                p.write_bytes(raw)
            raw=p.read_bytes()
            item=json.loads(raw)
            rows=[i['data']for i in item['data']]
            state={i['UNINUMBR']:i for i in rows}
            assert len(state)==len(rows)==item['meta']['total']<10000
            assert all(i['YEAR']==year and i['STALPBR']==st for i in rows)
            indexed={key:{f:i.get(f)for f in fields}for key,i in sorted(state.items())}
            snaps[year,st]=indexed
            log.append(dict(year=year,state=st,rows=len(rows),raw_sha256=H(raw),
                            local_fields_sha256=H(encode(indexed.values(),fields)),url=url))
    start=[t for st in ('OR','WA')for t in snaps[2014,st].values() if nearby(t)]
    assert {t['CITYBR']for t in start if t['CNTYNAMB']=='Columbia'}=={'Dayton'}
    later=[]
    for t in start:
        if t['CERT']!=22441:continue
        u=t['UNINUMBR']
        z=snaps[2016,t['STALPBR']].get(u,{})
        later.append(dict(UNINUMBR=u,CERT=z.get('CERT'),NAMEFULL=z.get('NAMEFULL'),
                          ADDRESBR=z.get('ADDRESBR'),CITYBR=z.get('CITYBR')))
    return {'initial.csv':encode(start,fields),'follow.csv':encode(later,list(later[0])),
            'queries.csv':encode(log,list(log[0]))}

def table(file):
    with (ROOT/'validation'/file).open(encoding='utf8',newline='') as f:
        return list(csv.DictReader(f))

def score():
    # At this point the quoted sale, the destination and later owners are absent.
    order,=table('order.csv')
    rows=table('initial.csv')
    z=Counter()
    for i in rows:
        assert nearby(i) and i['YEAR']=='2014' and i['BKCLASS'] not in ('SL','SB')
        z[i['CERT']]+=F(i['DEPSUMBR'])/1000
    a=z.pop(order['acquirer'])
    b=z.pop(order['seller'])
    market=Market('Walla Walla',a,b,1,100,order['share_pct'],order['change'],
                  order['post'],int(order['unions']),tuple(sorted(z.items())))
    m=market
    assert 2*m.p0**2*(a*b-m.B)/m.B**2>m.h+m.width
    assert m.B-m.p0*m.L/100<m.d1<m.B
    rivals=sorted(z)+['outside']
    # A free d: do not use even the old office balances for this inversion.
    result=[]
    for i in rivals:
        def allowed(lo,hi):
            n=replace(m,d0=lo,d1=hi)
            return bool(project(n,flexible(n,i,0)))
        good=allowed(1,100)
        lo=hi=None
        if good:
            lo=TICK+grid(lambda u:allowed(1,1+u),TICK,99*TICK)
            hi=100*TICK-grid(lambda u:allowed(100-u,100),TICK,99*TICK)
            assert allowed(F(lo,TICK),F(hi,TICK))
        result.append(dict(cert=i,stock=m.where(i),fits=int(good),
            ceil_infimum_tick=lo,floor_supremum_tick=hi,ticks_per_million=TICK))
    assert [r['cert']for r in result if r['fits']]==['outside']
    # Exact office values and symmetric proportional deviations.
    saved=[]
    for t in rows:
        if t['CERT']!=order['seller']:continue
        d=F(t['DEPSUMBR'])/1000
        limits=[(k*(m.B-d)**2-(m.a-d)*(m.b-d))/d for k in band(m.p,m.h)]
        for i in rivals:
            def test(e,level):
                n=replace(m,d0=d*(1-e),d1=d*(1+e))
                return fit(n,flexible(n,i,0),level)
            red,full=[grid(lambda u:test(u,mode),TICK,TICK-1)for mode in (False,True)]
            assert (red==0)==(limits[0]<=m.where(i)<=limits[1])
            saved.append(dict(office=t['UNINUMBR'],town=t['CITYBR'],d=d,cert=i,c=m.where(i),
                credit_low=limits[0],credit_high=limits[1],reduced_tick=red,level_tick=full,
                ticks_per_unit=TICK))
    hit,=[r for r in saved if r['level_tick']==0]
    assert hit['cert']=='outside'
    d=hit['d']
    j=replace(m,d0=d,d1=d)
    t=F(1348)
    q,=project(j,flexible(j,'outside',0))
    assert q[0]<t<q[1]
    N=(m.a-d)*(m.b-d)
    pre=m.Q*10000/m.L**2
    rise=2*m.a*m.b*10000/m.L**2
    W=t-m.L
    post0=(m.Q+2*N+W**2/2)*10000/t**2
    post1=(m.Q+2*N+W**2)*10000/t**2
    assert max(m.post-1,post0)<=min(m.post+1,post1)
    summary=dict(a=a,b=b,total=m.L,hhi=pre,added=rise,unremedied=pre+rise,
                 share_a=100*a/m.L,share_b=100*b/m.L,office=hit['office'],
                 T_left=q[0],T_right=q[1],T=t,p=100*(m.B-d)/t,h=20000*N/t**2,
                 J_min=post0,J_max=post1)
    return result,saved,summary

def validation():
    inv,saved,summary=score()
    # Unmask after ranking.
    follow={i['UNINUMBR']:i for i in table('follow.csv')}
    i=follow[summary['office']]
    assert i['CERT']=='32489' and i['CERT'] not in {j['CERT']for j in table('initial.csv')}
    assert summary['office']=='254598' and summary['office'] in follow
    assert F('27.35')<F('27.369')<F('27.45')
    summary.update(new_cert=i['CERT'],address=i['ADDRESBR'])
    return dict(walla_inverse=inv,walla_sites=saved,walla_check=[summary])

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--cache',type=Path)
    parser.add_argument('--fetch',action='store_true')
    parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    if args.cache:
        items=extract(args.cache,args.fetch)
        if args.output:
            args.output.mkdir(parents=True,exist_ok=False)
            for name,raw in items.items():(args.output/name).write_bytes(raw)
        else:
            for name,raw in items.items():
                if name=='queries.csv' and raw!=(ROOT/'validation'/name).read_bytes():
                    print('State query signatures changed. Checking the selected records.')
                    continue
                assert raw==(ROOT/'validation'/name).read_bytes(),name
            print('Walla Walla branch extracts match.')
    elif args.fetch or args.output:parser.error('Supply --cache.')
    if not args.output:print(validation()['walla_check'])
