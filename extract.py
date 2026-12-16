"""Rebuild the local panel from the archived FDIC query specifications.
Default is an offline audit of the bundled CSVs. --fetch uses a separate cache.
"""
from pathlib import Path
import argparse, csv, io, time, hashlib, json, urllib.request, urllib.parse
ROOT=Path(__file__).resolve().parent
DATA=ROOT/'data'
def read(name):
    with (DATA/name).open(encoding='utf8', newline='') as f:
        return list(csv.DictReader(f))
def encode(rows,columns):
    s=io.StringIO()
    w=csv.DictWriter(s,fieldnames=columns,lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return s.getvalue().encode()
def H(b): return hashlib.sha256(b).hexdigest()
def short(m,st,c,t):
    # City exceptions operate only on existing records, without interpolation.
    if m=='Buffalo':
        return c in ('Cattaraugus','Niagara','Erie') or (
          c=='Allegany' and t in ('Angelica','Belfast','Belmont','Bolivar','Cuba','Fillmore','Houghton','Rushford')
          or c=='Genesee' and t in ('Batavia','Corfu','Oakfield') or (c,t)==('Orleans','Medina')
          or c=='Wyoming' and t in ('Arcade','Attica','Strykersville'))
    if m=='Akron':
        return (c=='Summit' and t not in ('Hudson','Macedonia','Northfield','Twinsburg')
                or c in ('Medina','Wayne','Portage','Stark') and t in
                ('Wadsworth','Seville','Rittman','Kent','Ravenna','Canal Fulton','Hartville','Uniontown'))
    if m=='Canton':
        return not short('Akron',st,c,t) and (c in ('Carroll','Stark') or (c,t)==('Mahoning','Sebring'))
    if m=='Grand':
        return (c in ('Allegan','Barry','Ionia','Kent','Mecosta','Montcalm','Muskegon','Newaygo','Oceana','Ottawa')
                or c=='Osceola' and t in ('Reed City','Evart'))
    if m=='Detroit':
        return (c in ('Oakland','Macomb','Wayne','Lapeer','Genesee','Washtenaw','St. Clair','Livingston',
                      'Lenawee','Shiawassee','Sanilac','Monroe') and t not in ('Lambertville','Temperance'))
    if m in ('Hood','Dalles'):
        if st=='WA': return c=='Klickitat' and (t=='Goldendale')==(m=='Dalles')
        return c=='Hood River' if m=='Hood' else c in ('Wasco','Sherman')
    if m=='Ontario':
        return (st=='ID' and c in ('Washington','Payette') or st=='OR' and c=='Malheur'
                and t not in ('Juntura','Jordan Valley'))
    if m=='Belfast':
        return (c=='Waldo' and t in ('Belfast','Belmont','Brooks','Frankfort','Freedom','Islesboro','Jackson',
               'Knox','Liberty','Monroe','Montville','Morrill','Northport','Searsmont','Searsport',
               'Stockton Springs','Swanville','Thorndike','Unity','Waldo')) or (c=='Kennebec' and t=='Unity')
    loc={
        'Petoskey':('Charlevoix','Emmet','Cheboygan'),
        'Greene':('Greene',), 'Macon':('Macon',),'Jackson':('Jackson','Graham','Swain'),
        'Bay City':('Bay','Saginaw','Tuscola','Arenac'),
        'Cadillac':('Missaukee','Wexford','Osceola'),
        'Gaylord':('Otsego','Oscoda','Montmorency'), 'Gladwin':('Gladwin','Midland'),
        'Roscommon':('Crawford','Roscommon'), 'Shore':('Accomack','Northampton'),
        'Martinsville':('Martinsville (City)','Henry','Patrick'), 'Boston':('Halifax',),
        'Lumpkin':('Lumpkin',), 'Wayne':('Wayne',),
        'Winston':('Davie','Forsyth','Stokes','Yadkin'),
        'Durham':('Chatham','Durham','Orange','Person'), 'Ash':('Ashtabula',),
        'Columbus':('Bartholomew','Jennings','Jackson','Brown'), 'Greensburg':('Decatur',),
        'Mena':('Polk',),'Colusa':('Colusa',),'Glenn':('Glenn',),
        'Lincoln':('Lincoln',),'Tillamook':('Tillamook',)
    }
    omit={'Bay City':('Cass City','Elkland Township'),'Cadillac':('Reed City','Evart'),
          'Gaylord':('Hillman',)}
    return c in loc[m] and t not in omit.get(m,())
def region(d,i):
    return i['STALPBR'] in d['states'].split() and short(d['market'],i['STALPBR'],i['CNTYNAMB'],i['CITYBR'])
def sources():
    return sorted({(int(d[q]),s)for d in read('markets.csv') for s in d['states'].split() for q in ('market_year','link_year')})
FIELDS='YEAR,UNINUMBR,CERT,STCNTYBR,CNTYNAMB,STALPBR,CITYBR,CITY2BR,NAMEBR,ADDRESBR,ZIPBR,DEPSUMBR,NAMEFULL,NAMEHCR,RSSDHCR,RSSDID,BKCLASS,BRSERTYP,BRNUM,ID'
KEEP='YEAR UNINUMBR CERT STCNTYBR CNTYNAMB STALPBR CITYBR DEPSUMBR NAMEFULL RSSDHCR BKCLASS BRSERTYP BRNUM'.split()
def endpoint(y,s):
    param=f'YEAR:{y} AND STALPBR:{s}' if s!='OR' else f'YEAR:{y} AND STALPBR:"OR"'
    return 'https://api.fdic.gov/banks/sod?'+urllib.parse.urlencode(dict(filters=param,fields=FIELDS,limit=10000,sort_by='UNINUMBR',sort_order='ASC'))
def statewide(db,first,later):
    # For validation only. Select certificate pairs from the observed
    # movements and check the entire state, including unmatched towns.
    cases={d['market']:d for d in read('markets.csv')}
    old={(d['market'],d['UNINUMBR']):d for d in first}
    moves=set()
    for j in later:
        m=cases[j['market']]
        owner=j['CERT']
        if owner is None or str(owner) in (m['other_cert'],m['selling_cert']):continue
        if old[j['market'],j['UNINUMBR']]['DEPSUMBR']<=0:continue
        for state in m['states'].split():
            moves.add((m['order'],state,int(m['market_year']),int(m['link_year']),
                       int(m['selling_cert']),owner))
    out=[]
    for order,state,y,t,seller,owner in sorted(moves):
        follow=db[t,state]
        for uid,office in sorted(db[y,state].items()):
            nxt=follow.get(uid,{})
            if office['CERT']!=seller or nxt.get('CERT')!=owner:continue
            out.append(dict(order=order,state=state,start=y,stop=t,seller=seller,buyer=owner,
              UNINUMBR=uid,DEPSUMBR=office['DEPSUMBR'],old_town=office['CITYBR'],
              old_address=office['ADDRESBR'],new_town=nxt['CITYBR'],new_address=nxt['ADDRESBR']))
    return encode(out,list(out[0]))

def build(cache,fetch=False):
    db={}
    log=[]
    for y,s in sources():
        url=endpoint(y,s)
        p=cache/f'{s}{y}.json'
        if fetch and not p.exists():
            time.sleep(1)
            msg=urllib.request.Request(url,headers={'User-Agent':'Bank merger research replication'})
            with urllib.request.urlopen(msg,timeout=90)as f:
                raw=f.read()
            json.loads(raw)
            p.write_bytes(raw)
        raw=p.read_bytes()
        item=json.loads(raw)
        rows=[r['data']for r in item['data']]
        db[y,s]={i['UNINUMBR']:i for i in rows}
        assert all(i['YEAR']==y and i['STALPBR']==s for i in rows)
        assert len(rows)==item['meta']['total']==len(db[y,s]) and len(rows)<10000
        canonical=encode([{k:r.get(k)for k in KEEP}for _,r in sorted(db[y,s].items())],KEEP)
        log.append(dict(year=y,state=s,rows=len(rows),raw_sha256=H(raw),fields_sha256=H(canonical),url=url))
    first=[]
    later=[]
    for m in read('markets.csv'):
        for st in m['states'].split():
            initial=db[int(m['market_year']),st]
            follow=db[int(m['link_year']),st]
            for k,i in sorted(initial.items()):
                if not region(m,i): continue
                first.append(dict(market=m['market'],**{f:i.get(f)for f in KEEP}))
                if str(i['CERT'])==m['selling_cert']:
                    j=follow.get(k,{})
                    later.append(dict(market=m['market'],STALPBR=st,YEAR=m['link_year'],UNINUMBR=k,
                                      CERT=j.get('CERT'),NAMEFULL=j.get('NAMEFULL')))
    return {'state_links.csv':statewide(db,first,later),'snapshot.csv':encode(first,['market']+KEEP),
            'follow.csv':encode(later,list(later[0])),'queries.csv':encode(log,list(log[0]))}
def check():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cache',type=Path,default=ROOT/'fresh')
    p.add_argument('--fetch',action='store_true')
    args=p.parse_args()
    if args.fetch:args.cache.mkdir(exist_ok=True,parents=True)
    if not args.fetch and not args.cache.is_dir():
        print('Offline mode. Use replicate.py for the bundled observations.')
        return
    result=build(args.cache,args.fetch)
    for nm in ('snapshot.csv','follow.csv','state_links.csv'):
        if result[nm]!=(DATA/nm).read_bytes():
            raise ValueError(nm+': source version differs. Bundled observations are intact.')
    audit=list(csv.DictReader(io.StringIO(result['queries.csv'].decode())))
    for old,fresh in zip(read('queries.csv'),audit,strict=True):
        if old['fields_sha256']!=fresh['fields_sha256']:print('State file changed outside panel or selected fields:',old['year'],old['state'])
    print('Three branch extracts match.')
if __name__=='__main__':check()
