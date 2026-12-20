"""Negative controls. Only in-memory copies of test records are changed."""
import copy
import json
from pathlib import Path
import sys

import audit
import second


def corrupt(label,r):
    a=r['attempts'][0]
    if label=='wrong SAT answer':
        r['status']='UNSAT'
        r['key']=None
    elif label=='invalid returned word':
        r['key']='0'*r['n']
    elif label=='missing guard leaf':
        a['leaves'].pop()
    elif label=='duplicate guard leaf':
        a['leaves'].append(copy.deepcopy(a['leaves'][0]))
    elif label=='incorrect block value':
        a['leaves'][0]['values']='10'
    elif label=='incorrect flip mask':
        a['leaves'][1]['change']=[1]
    elif label=='extra commitment':
        a['after']=a['destination']=a['observed_end']='1111****'
    elif label=='declined step commits':
        a['after']=a['observed_end']='********1'
    elif label=='missing first commitment':
        r['attempts'][1]['before']='******'
    elif label=='lost event counter':
        r['work']['block_repairs']=0
    else:
        raise ValueError(label)
    # Keep serialized map copies consistent so that semantic faults reach the image test.
    if 'leaf' in label or 'mask' in label or 'block value' in label:
        a['tests']=[t for t in a['tests'] if not t['passed']]+[
            dict(**leaf,passed=True) for leaf in a['leaves']]


def controls(path):
    records=json.loads(path.read_text())
    native={r['id']:r for r in records if r['engine']=='Native'}
    tests=[('N-six','wrong SAT answer'),('N-six','invalid returned word'),
           ('N-six','missing guard leaf'),('N-six','duplicate guard leaf'),
           ('U-block','incorrect block value'),('N-six','incorrect flip mask'),
           ('U-block','extra commitment'),('N-decline','declined step commits'),
           ('N-chain','missing first commitment'),('U-block','lost event counter')]
    for case,label in tests:
        clean=native[case]
        audit.check_run(clean)
        second.audit(clean)
        r=copy.deepcopy(clean)
        corrupt(label,r)
        errors=[]
        for worker in (audit.check_run,second.audit):
            try:
                worker(r)
            except ValueError as ex:
                errors.append(str(ex))
            else:
                errors.append('unchanged semantics')
        if errors[0]=='unchanged semantics' or (errors[1]=='unchanged semantics')!=(label=='lost event counter'):
            raise RuntimeError((case,label,errors))
        print(label, *errors,sep=' | ')
    print('PASS: 9 semantic corruptions rejected by both, 1 counter-only corruption rejected by primary')


if __name__=='__main__':
    controls(Path(sys.argv[1]))
