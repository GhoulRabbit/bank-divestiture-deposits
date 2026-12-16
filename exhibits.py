"""Construct the numeric tables from the regenerated rows."""
from model import *
from io import StringIO

def make(data):
    O,H=group()
    out=StringIO()
    def table(name,lines):
        print(r'\newcommand{'+chr(92)+name+'}{%',file=out)
        for row in lines:
            line=' & '.join(str(i)for i in row)
            print(line+r'\\',file=out)
        print('}',file=out)
    def signed(s,n=0):
        v=fmt(F(s),n)
        return r'\('+v+r'\)' if v.startswith('-') else v
    titles=['KeyCorp','Huntington','First Horizon','First Financial','Arvest',r'BB\&T',
            'First Citizens','Bangor','Huntington','Columbia']
    rows=[]
    for title,no in zip(titles,dict.fromkeys(r['order']for r in O.values()),strict=True):
        v=[r for r in O.values() if r['order']==no]
        r=v[0]
        lines=sum(1 for t in data['locations.csv']if t['order']==no)
        rows.append([no,title,r['market_year'],r['link_year'],len(v),
              sum(1 for i in v if i['design']=='base'),sum(int(i['offices'])for i in v),lines or '--'])
    table('CoverageRows',rows)
    rows=[]
    side={(t['market'],t['source']):t['level_fit']for t in data['levels.csv'] if t['radius']=='1'}
    for r in data['comparison.csv']:
        k=r['market']
        def tag(z):return 'B' if all(z)else 'Q' if z[0]else 'S' if z[1]else '--'
        rows.append([O[k]['label'],r['p'],signed(r['change']),r['quoted'],r['site'],r['stock'],
            tag([r['quoted_fit'],r['site_fit']]),tag([side[k,'quote'],side[k,'office']])])
    table('MarketRows',rows)
    rows=[]
    for t in data['sensitivity.csv']:
        nm={'display':'Baseline','half HHI':'Half change tolerance','double':'All widths doubled',
            'fixed amount':'Exact quoted amount','narrow share':'Narrow share','wide share':'Wide share',
            'seller cap':r'Cap quote at \(b\)'}[t['variant']]
        rows.append([nm,t['share_error'],t['change_error'],fmt(F(t['amount_width_factor']),0),
                   t['amount'],t['office'],t['office_fixed_total']])
    table('SensitivityRows',rows)
    rows=[]
    for no in ['2018-07','2019-16','NC pair','2021-07']:
        v=[t for t in data['robustness.csv'] if t['scope']==no]
        def ranked(kind,j):
            z=sorted((F(t[kind+'_max']),t['certificate'])for t in v if t[kind+'_max'])
            if j>=len(z):return r'\(>8\)' if kind=='display' else r'\(>5\)'
            val,cert=z[j]
            return fmt(val,4)+' ('+cert+')'
        rows.append([no,ranked('display',0),ranked('display',1),ranked('balances',0),ranked('balances',1)])
    table('RadiusRows',rows)
    rows=[]
    for t in data['inverse.csv']:
        if t['root']!=1:continue
        k=t['market']
        g=next(i for i in data['inverse.csv'] if i['market']==k and i['root']==2 and i['weight']==t['weight'])
        rows.append([O[k]['label'],t['site'],fmt(F(t['credit']),3),signed(t['d_low'],2),signed(t['d_high'],2),
                     signed(g['d_low'],2),signed(g['d_high'],2)])
    table('InverseRows',rows)
    rows=[]
    for t in data['exclusions.csv']:
        if t['market']=='Belfast' or 'x2' in t['case']:continue
        key={'large balance x1':r'Large \(x\)','small balance x1':r'Small \(x\)',
             'floor x1':r'Floor','common aggregate':'Common aggregate','joint x1':'With final level and SECU'}[t['case']]
        rows.append([t['market'],key,t['quantity'],fmt(F(t['lower']),3),fmt(F(t['upper']),3)])
    table('AdjustmentRows',rows)
    return out.getvalue().encode()
