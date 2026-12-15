"""Exact post hoc audit on the 50 certified working keys. No SAT oracle in rewrite.cpp."""
from engine import ROOT,save
import csv
from collections import Counter


def audit(out, verbose=True):
    with (out/'settings.csv').open() as f:
        keys={r['full_key'] for r in csv.DictReader(f) if r['opens']=='1'}
    assert len(keys)==50
    rows=[]
    types=Counter()
    for x in range(128):
        for j in [128]+[v for v in range(128) if v!=x]:
            for reverse in [0,1]:
                expr=str(reverse) if j==128 else ('-' if reverse else '')+'x'+str(j+1)
                success=change=0
                for k in keys:
                    bit=str(reverse ^ (int(k[j]) if j<128 else 0))
                    dest=k[:x]+bit+k[x+1:]
                    success+=dest in keys
                    change+=dest!=k
                if success==50:
                    types['constant' if j==128 else 'signed',bool(change)]+=1
                rows.append(dict(target=x+1,source=expr,preserved=success,changed=change))
    save(out/'moves.csv',rows)
    assert len(rows)==32768 and sum(types.values())==15637
    if verbose:
        print('All first replacements tested against the complete key set',types,flush=True)
    return rows


if __name__=='__main__':audit(ROOT/'data')
