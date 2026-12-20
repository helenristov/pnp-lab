"""Reproduce existing builds on the frozen tiny suite, with and without observers.

Use only a trusted pnp-lab checkout. No new solver policy is implemented.
"""
import argparse
from collections import Counter
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ENGINES = ['Unified','Unified-256','Native','Native+']
KINDS = ['single','overwrite','flip','guarded']

# The observers run on copies in a temporary directory. Only the low 12 variable
# positions are serialized. Inputs above that size are explicitly disallowed.
OBSERVER = r"""
#include <fstream>
#include <cstdlib>
"""
LOGGER = r"""
static std::string show6(B mask, B v) {
    std::string text;
    for(int j=0;j<12;++j)
        text.push_back(!(mask&bit(j))?'*':(v&bit(j))?'1':'0');
    if(std::count(text.begin(), text.end(), '*') != 12-pop(mask)) std::abort();
    return text;
}
static std::string show6(State state){return show6(state.k,state.v);}
template<class... A> static void report6(const char *event,A... fields){
    std::ofstream os(std::getenv("LOCKLAB6_OBSERVE"),std::ios::app);
    os<<event; ((os<<' '<<fields),...); os<<std::endl;
    if(!os) std::abort();
}
"""

def observe(path):
    text=path.read_text()
    def one(old,new):
        nonlocal text
        if text.count(old)!=1:
            raise ValueError('Unexpected source marker '+old)
        text=text.replace(old,new)
    text=OBSERVER+text
    one('struct Engine {',LOGGER+'\nstruct Engine {')
    # Every return is observed, even one that found a model during a trial.
    sig='bool try_repair(State& s, const Ranking& r) {'
    one(sig, sig+'''
        report6("start",show6(s),fuel,stats[PROOFS]);
        bool ok6=try_body6(s,r);
        report6("end",ok6,found,show6(s),fuel,stats[PROOFS]);
        return ok6;
    }
    bool try_body6(State& s, const Ranking& r) {''')
    one('State src=s,dst=s;', '''report6("target",i+1,bool(val));
        State src=s,dst=s;''')
    one('int code=repair(src,dst,s.k,b,2);','''report6("enter",show6(src),show6(dst));
        int code=repair(src,dst,s.k,b,2);
        report6("result",code);''')
    one('for(B value:{B(0),g}) {','''report6("guard",show6(input),low(g)+1,readings);
            for(B value:{B(0),g}) {''')
    sig='bool safe(State input, B m, B value, bool flip, int depth) {'
    one(sig, sig+'''
        bool ok6=safe_body6(input,m,value,flip,depth);
        report6("map",ok6,show6(input),show6(m,value),flip,depth);
        return ok6;
    }
    bool safe_body6(State input, B m, B value, bool flip, int depth) {''')
    path.write_text(text)


def stage(repo, target, observing):
    lines=(HERE/'sources.sha256').read_text().splitlines()
    if len(lines)!=16:
        raise ValueError('Expected 16 pinned files')
    for row in lines:
        digest, name=row.split()
        rel=Path(name)
        if rel.is_absolute() or '..' in rel.parts:
            raise ValueError(name)
        b=(repo/rel).read_bytes().replace(b'\r\n',b'\n')
        if hashlib.sha256(b).hexdigest()!=digest:
            raise ValueError('Source revision mismatch for '+name)
        dest=target/rel
        dest.parent.mkdir(exist_ok=True,parents=True)
        dest.write_bytes(b)
        if observing and dest.name=='locklab.cpp':
            observe(dest)


def configurations(base):
    # Use the same public interfaces and modes as Paper 03.
    for i, (d, args) in enumerate([('unified',()),('unified-256',('improved',))]):
        spec=importlib.util.spec_from_file_location('paper6_'+str(i),base/'benchmarks'/d/'locklab.py')
        module=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        yield ENGINES[i],module.Solver(*args)
    sys.path.insert(0,str(base/'solvers'))
    from fast import Fast,Adapter
    from candidate import candidate
    yield ENGINES[2],Fast(Adapter())
    yield ENGINES[3],candidate()


def decode(log,n):
    def state(t):
        assert len(t)==12 and set(t)<=set('01*') and t[n:]=='*'*(12-n)
        return t[:n]
    a=None
    events=[]
    for row in log.splitlines():
        k,*f=row.split()
        if k=='start':
            assert a is None
            a=dict(before=state(f[0]),budget=int(f[1]),start_checks=int(f[2]),
                   guards=[],tests=[],leaves=[],code=None,source=None,destination=None)
        elif k=='target':
            a.update(target=int(f[0]),value=int(f[1]))
        elif k=='enter':
            a.update(source=state(f[0]),destination=state(f[1]))
        elif k=='result':
            a['code']=int(f[0])
        elif k=='guard':
            a['guards'].append(dict(domain=state(f[0]),index=int(f[1]),level=3-int(f[2])))
        elif k=='map':
            ok,domain,bits,flip,depth=f
            bits=state(bits)
            ix=[j+1 for j,b in enumerate(bits) if b!='*']
            kind='flip' if int(flip) else ('single' if ix==[a['target']] else 'overwrite')
            leaf=dict(domain=state(domain),kind=kind,change=ix,
                      values='' if int(flip) else bits.replace('*',''),proof_depth=int(depth))
            a['tests'].append(dict(**leaf,passed=bool(int(ok))))
        elif k=='end':
            commit,caught,post,fuel,checks=f
            assert not (int(commit) and int(caught))
            a['observed_end']=state(post)
            a['after']=state(post) if int(commit) else None
            a['proof_checks']=int(checks)-a.pop('start_checks')
            a['remaining']=int(fuel)
            a['outcome']='accepted' if int(commit) else ('witness' if int(caught) else 'declined')
            a['kind']=None
            if int(commit):
                assert 1<=a['code']<=4
                a['kind']=KINDS[a['code']-1]
                a['leaves']=[{k:v for k,v in test.items() if k!='passed'}
                             for test in a['tests'] if test['passed']]
            else:
                assert a['observed_end']==a['before']
            events.append(a)
            a=None
        else:
            raise ValueError(row)
    assert a is None
    return events


def child(repo,output,observing):
    assert __debug__
    with tempfile.TemporaryDirectory(prefix='paper06-') as tmp:
        root=Path(tmp)
        stage(repo,root,observing)
        sink=root/'trace.log'
        os.environ['LOCKLAB6_OBSERVE']=str(sink)
        cases=json.loads((HERE/'cases.json').read_text())
        results=[]
        for name,solver in configurations(root):
            for case in cases:
                n=case['n']
                assert 1<=n<=12
                if observing:
                    sink.write_text('')
                r=solver.solve(n,[tuple(c) for c in case['clauses']])
                fields=r.get('work',r)
                counters={k:v for k,v in fields.items()
                          if k not in ('status','key','pre_us','search_us')}
                record=dict(**case,engine=name,status=r['status'],key=r['key'],work=counters)
                if observing:
                    record['attempts']=decode(sink.read_text(),n)
                results.append(record)
        output.write_text(json.dumps(results,sort_keys=True,separators=(',',':'))+'\n')


def replay(repo,dest):
    if not __debug__:
        raise SystemExit("Use Python without -O or -OO")
    with tempfile.TemporaryDirectory(prefix='paper06-pair-') as td:
        jobs=[]
        paths=[]
        for mode in ['plain','observed']:
            path=Path(td)/(mode+'.json')
            args=[sys.executable,'-I','-B',str(Path(__file__).resolve()),'--repo',str(repo.resolve()),
                  '--mode',mode,'--output',str(path)]
            paths.append(path)
            jobs.append(subprocess.Popen(args,cwd=td))
        codes=[p.wait() for p in jobs]
        if any(codes):
            raise RuntimeError('Compiler or test run failed: '+str(codes))
        plain,logged=[json.loads(p.read_text()) for p in paths]
        for a,b in zip(plain,logged,strict=True):
            assert a=={k:v for k,v in b.items() if k!='attempts'},(a['engine'],a['id'])
        print(len(plain),'paired replays matched status, key and every non-time counter')
        dest.mkdir(exist_ok=True,parents=True)
        for name,items in [('plain.json',plain),('traces.json',logged)]:
            (dest/name).write_text('[\n'+',\n'.join(json.dumps(x,sort_keys=True,separators=(',',':'))
                                         for x in items)+'\n]\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo',required=True,type=Path)
    parser.add_argument('--output',required=True,type=Path)
    parser.add_argument('--mode',choices=['plain','observed'],help=argparse.SUPPRESS)
    a=parser.parse_args()
    if a.mode:
        child(a.repo,a.output,a.mode=='observed')
    else:
        replay(a.repo,a.output)
