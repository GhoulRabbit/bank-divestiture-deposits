"""Audit the office links against independently published location lists."""
import re
from model import *

def address(row,item):
    def words(s):
        return re.findall(r'[a-z0-9]+',s.casefold())
    def ok(key):
        z=words(item[key+'_address'])
        if not z or row['number'].lower()!=z[0]:return False
        token=row['token'].lower()
        return (token in z[1:]or token=='10th' and 'tenth'in z or
            token=='21' and item[key+'_town'].lower()=='owosso' and 'main' in z)
    return ('both' if ok('old') else 'later')if ok('new')else ('early'if ok('old')else '')

def rosters():
    O,H=group()
    links=link(O,H)
    scored={t['UNINUMBR']:k for k,(_,_,rows,_)in links.items()for t in rows}
    assert len(scored)==94
    moves=read('state_links.csv')
    assert len(moves)==len({t['UNINUMBR'] for t in moves})==97
    assert {t['UNINUMBR']for t in moves}-set(scored)=={'6642','249897','531155'}
    assert not set(scored)-{t['UNINUMBR']for t in moves}
    listed=set()
    found=[]
    for u in read('rosters.csv'):
        q=[t for t in moves if t['order']==u['order'] and t['state']==u['state'] and address(u,t)]
        assert len(q)==1,(u,q)
        t=q[0]
        i=t['UNINUMBR']
        assert i not in listed
        listed.add(i)
        if i in scored:
            k=scored[i]
            assert u['order']==O[k]['order']
            assert t['buyer']==links[k][0]
            assert t['DEPSUMBR']==next(v['DEPSUMBR']for v in links[k][2] if v['UNINUMBR']==i)
        found.append(dict(source=u['source'],position=u['position'],order=u['order'],office=i,
                 coverage=scored.get(i,'zero' if i=='531155' else 'outside'),
                 address_match=address(u,t),buyer=t['buyer'],thousands=t['DEPSUMBR'],
                 doj_list=u['doj_list']))
    assert len(listed)==96 and set(scored)-listed=={'2532'}
    assert sum(t['doj_list']=='1'for t in found)==28
    assert sum(t['doj_list']=='1' and t['office']in scored for t in found)==26
    return {'locations.csv':found}
if __name__=='__main__':
    for k,rows in rosters().items():(ROOT/'results'/k).write_bytes(export(k,rows))
