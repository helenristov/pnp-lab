"""Audit the saved counts. Uses only the data folder, Python 3.12 and assertions."""
from collections import Counter
import csv
import json
from pathlib import Path

DATA=Path(__file__).resolve().parent/'data'


def rows(name):
    with (DATA/name).open(newline='') as f:
        return list(csv.DictReader(f))


def audit():
    raw=rows('archive.csv')
    first={t['case']:t for t in raw if t['family'] in ('SATLIB','Mixed','Parity')}
    assert len(first)==2160 and len(raw)==2294
    later=rows('followup.csv')
    assert len(later)==58
    second={t['case']:t for t in later}
    assert second.keys()=={c for c,t in first.items() if t['family']!='SATLIB' and t['status']=='OUTSIDE'}
    for c,t in second.items():
        assert all(first[c][k]==t[k] for k in ('family','expected','n','m','cap','N','eq','nullity'))
    final=first | second
    for t in final.values():
        assert t['status'] in ('OUTSIDE',t['expected'])
        assert int(t['cap'])==int(t['N']).bit_length()-1
        if t['path']=='linear contradiction':
            assert t['status']=='UNSAT' and not t['rank']
        elif t['status']=='OUTSIDE':
            assert int(t['rank'])>int(t['cap']) and int(t['attempts'])==0
        else:
            assert int(t['rank'])<=int(t['cap']) and 1<=int(t['attempts'])<=2**int(t['rank'])
            if t['status']=='UNSAT':
                assert int(t['attempts'])==2**int(t['rank'])
            else:
                assert len(t['key'])==int(t['n']) and set(t['key'])<={'0','1'}
    print('family,inputs,first_pass,additional,outside')
    for s in ['Parity','Mixed','SATLIB',None]:
        names=[c for c in first if s is None or first[c]['family']==s]
        early=sum(first[c]['status']!='OUTSIDE' for c in names)
        limited=sum(final[c]['status']=='OUTSIDE' for c in names)
        print(s or 'Total',len(names),early,len(names)-early-limited,limited,sep=',')
    paths=Counter((t['path'],t['status']) for t in final.values())
    assert paths=={('rank cap','OUTSIDE'):2030,('linear contradiction','UNSAT'):40,
                   ('binary residual','SAT'):73,('binary residual','UNSAT'):17}
    print('Outcome counts',dict(paths))
    print('Exact cover states',sum(int(t['nodes']) for t in later))
    assert sum(int(t['nodes']) for t in later)==142654431
    packs=rows('packings.csv')
    assert {p['case'] for p in packs}=={c for c,t in first.items() if t['family']=='SATLIB'}
    assert len(packs)==2000
    for p in packs:
        triples=[a.split(',') for a in p['triples'].split()]
        assert first[p['case']]['eq']=='0' and p['cap']==first[p['case']]['cap']=='14'
        assert len(triples)==15 and all(len(a)==3 for a in triples)
        assert len({int(x) for a in triples for x in a})==45
    for s in ('Bridge','Stress'):
        these=[t for t in raw if t['family']==s]
        print(s,'controls decided',sum(t['status']!='OUTSIDE' for t in these),'of',len(these))
    growth=rows('growing.csv')
    assert len(growth)==50 and all(t['rank']==t['k'] and int(t['pinned'])==2**int(t['k'])-1 for t in growth)
    print('Growing family',dict(Counter(t['status'] for t in growth)))
    tiny=json.loads((DATA/'small.json').read_text())
    print('Truth tables',tiny['SAT']+tiny['UNSAT'],'exact optima',tiny['exact_optima'])
    faces=rows('faces.csv')
    pairs=sum(int(t['pairs']) for t in faces)
    checks=sum(int(t['keys_checked']) for t in faces)
    assert (len(faces),pairs,checks)==(256,307286,1229144)
    print('Solvable grids',len(faces),'pairs',pairs,'key checks',checks)
    print('Pinned Unified',dict(Counter(t['status'] for t in rows('unified.csv'))))
    print('Counts agree. Use replay.py to rerun the underlying experiments.')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    audit()
