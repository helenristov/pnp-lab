"""Annotate the previously extracted wrapper graphs with the observed loader events."""
from pathlib import Path
import re,hashlib,json,collections
HERE=Path(__file__).resolve().parent
RULES={'Reset':('Before','TestI'),'Enter':('TestI','Body'),'Leave':('TestI','Full'),
       'Fetch':('Body','Holding'),'Append':('Holding','Pushed'),
       'Increment':('Pushed','TestI'),'Invoke':('Full','After')}
def require(ok,reason):
    if not ok: raise ValueError(reason)
def addresses(lines,w):
    """Symbolically recover affine byte offsets, ordering and shifts of limbs."""
    k=int(w)//64
    first=next(i for i,s in enumerate(lines) if re.fullmatch(r'_\d+ = i \* \d+;',s))
    last=next(i for i,s in enumerate(lines) if s.startswith('bad = '))
    state={}
    for line in lines[first:last+1]:
        eq=re.fullmatch(r'(_\d+|m|bad) = (.*);',line)
        require(eq is not None,'unrecognized load '+line)
        name,rhs=eq.groups()
        require(name not in state,'multiple writes')
        if m:=re.fullmatch(r'i \* (\d+)',rhs):
            value=('offset',int(m[1]),0)
        elif m:=re.fullmatch(r'\((long unsigned int|sizetype|__int128 unsigned)\) (_\d+)',rhs):
            value=state[m[2]]
            require(value[0]==('limbs' if m[1]=='__int128 unsigned' else 'offset'),'cast kind')
        elif m:=re.fullmatch(r'(_\d+) ([+*]) (\d+)',rhs):
            typ,a,b=state[m[1]]; n=int(m[3])
            require(typ=='offset','offset arithmetic')
            value=(typ,a,b+n) if m[2]=='+' else (typ,a*n,b*n)
        elif m:=re.fullmatch(r'packed \+ (_\d+)',rhs):
            typ,a,b=state[m[1]]
            require(typ=='offset' and a==16*k and b%8==0,'byte stride')
            value=('pointer',b//8)
        elif m:=re.fullmatch(r'\*(_\d+)|\{anonymous\}::load \((_\d+)\)',rhs):
            typ,b=state[m[1] or m[2]]
            require(typ=='pointer' and bool(m[2])==(k==4),'dereference')
            value=('limbs',[(b+j,j*64) for j in range(4 if m[2] else 1)])
        elif m:=re.fullmatch(r'(_\d+) << (\d+)',rhs):
            typ,a=state[m[1]]
            require(typ=='limbs' and k==2,'shift')
            value=('limbs',[(idx,shift+int(m[2])) for idx,shift in a])
        elif m:=re.fullmatch(r'(_\d+) \| (_\d+)',rhs):
            left,a=state[m[1]];right,b=state[m[2]]
            require(left==right=='limbs','composition')
            value=('limbs',a+b)
        else:raise ValueError('unexpected RHS '+rhs)
        state[name]=value
    for p,key in enumerate(['m','bad']):
        require(state[key]==('limbs',[(p*k+j,64*j) for j in range(k)]),'limb identity '+key)
    return dict(bytes_per_row=16*k,mask=state['m'][1],sign=state['bad'][1],steps=last-first+1)


def projection(g,lines):
    a=g['arcs']
    def one(pat):
        indexes=[i for i,x in enumerate(lines) if re.fullmatch(pat,x)]
        require(len(indexes)==1,pat)
        return indexes[0]
    reset=one(r'i = 0;')
    plus=one(r'i = i \+ 1;')
    test=one(r'if \(i < size\) goto <D\.\d+>; else goto <D\.\d+>;')
    taken,exit=re.findall('<(D\\.\\d+)>',lines[test])
    entry=one(re.escape('<'+taken+'>:'))
    leave=one(re.escape('<'+exit+'>:'))
    loadm=one(r'm = (?!\{CLOBBER).+;')
    fetch=one(r'bad = (?!\{CLOBBER).+;')
    push=one(r'\{anonymous\}::Engine::add \(&e, D\.\d+\);')
    obj=lines[push].split('&e, ')[1].split(')')[0]
    require(lines[push-2:push]==[obj+'.m = m;',obj+'.bad = bad;'],'add argument')
    solve=one(r'sat = \{anonymous\}::Engine::solve \(&e\);')
    require(reset<entry<loadm<fetch<push<plus<test<leave<solve,'loader order')
    acts={reset:'Reset',plus:'Increment',test:'Enter',fetch:'Fetch',push:'Append',solve:'Invoke'}
    labels=[]
    for i,(src,op,dst) in enumerate(a):
        event=acts.get(src,'Idle')
        if src==test:
            require(dst in [entry,leave],'counter target')
            if dst==leave: event='Leave'
        require((op=='Invoke')==(event=='Invoke'),'invoke site')
        if event!='Idle':labels.append((src,dst,event))
    require(collections.Counter(x[-1] for x in labels)==collections.Counter(RULES.keys()),'instructions')
    for j,line in enumerate(lines):
        if re.search(r'\bi\s*(?:[+\-*/%=]|\+\+|\-\-)',line) and j not in (reset,plus):
            require(re.fullmatch(r'_\d+ = i \* [248];',line),'counter effect '+line)
    edges=collections.defaultdict(list)
    ev={(s,t):op for s,t,op in labels}
    for s,op,t in a:edges[s].append(t)
    phases={0:'Before',g['handler']:'Before'}
    queue=list(phases)
    while queue:
        s=queue.pop()
        for t in edges[s]:
            act=ev.get((s,t),'Idle')
            expected,out=RULES.get(act,(phases[s],phases[s]))
            require(phases[s]==expected,('bad stage',act,s,phases[s]))
            if t not in phases:queue.append(t)
            require(phases.setdefault(t,out)==out,'stage merge')
    return labels,phases,test
def emit(data,template):
    tags=['Definition instruction (w:A.Build) (s t:PC) := match w with']
    phases=['Definition stage (w:A.Build) (p:PC) := match w with']
    test_pc=['Definition guard_pc (w:A.Build) := match w with']
    heads=['Definition pre_size (w:A.Build) := match w with']
    loops=['Definition loop_size (w:A.Build) := match w with']
    for k,pat in zip(['64','128','256'],['A.Unified64','A.Unified128','A.NativeFast | A.NativeAdapter']):
        labels,stage,test,sz,lp=data[k]
        case='| '+pat+' => '
        tags.append(case+'match s,t with')
        for i,j,e in labels: tags.append('  | L%d,L%d => %s'%(i,j,e))
        tags.append('  | _,_ => Idle end')
        phases.append(case+'match p with')
        for name in ['TestI','Body','Holding','Pushed','Full','After']:
            pts=sorted(i for i,v in stage.items() if v==name)
            for j in range(0,len(pts),12):
                phases.append('  | '+' | '.join('L'+str(i) for i in pts[j:j+12])+' => '+name)
        phases.append('  | _ => Before end')
        test_pc.append(case+'L'+str(test))
        heads.append(case+str(sz)); loops.append(case+str(lp))
    code='\n'.join('\n'.join(xs+['end.']) for xs in (tags,phases,test_pc,heads,loops))
    return template.replace('@MAP@',code)
def translate(d):
    gs=json.loads((d/'graphs.json').read_text())
    data={}; info={}
    for w in ['64','128','256']:
        g=gs[w]
        lines=[l.strip().removesuffix(' [return slot optimization]') for l in
               (d/('wrapper_'+w+'.gimple')).read_text().splitlines()
               if l.strip() and not l.strip().startswith('//')]
        require(lines==[r['instruction'] for r in g['table']],'dump addresses')
        labs,stages,test=projection(g,lines)
        # Reuse the independently checked one-iteration witness from the prior file.
        text=(HERE/'paths.json').read_text()
        indices=json.loads(text)[w]
        positions=[n for n,e in enumerate(indices) if g['arcs'][e][0]==test]
        require(len(positions)==2,'expected one iteration')
        first,last=positions
        data[w]=(labs,stages,test,first,last-first)
        controls=0
        for src,dst,e in labs:
            bad=lines[:]
            bad[src]='altered();'
            try:projection(g,bad)
            except (ValueError,IndexError): controls+=1
        require(controls==len(labs),'mutation detection')
        info[w]=dict(addresses=addresses(lines,w),arcs=len(g['arcs']),events=labs,guard_pc=test,prologue=first,
                    iteration=last-first,epilogue=len(indices)-last,controls=controls)
    return emit(data,(HERE/'Loader.template').read_text()),info
def run(root,out):
    bits=(root/'solvers/engine/solver/bits.hpp').read_text()
    require('inline B load(const Word *p){return {p[0],p[1],p[2],p[3]};}' in bits,'Native limb load')
    code,stats=translate(out.parent/'api')
    require((HERE/'Loader.v').read_text()==code,'generated loader mismatch')
    (out/'instructions.json').write_text(json.dumps(stats,indent=2,sort_keys=True)+'\n')
    return dict(builds=stats,sha256=hashlib.sha256(code.encode()).hexdigest())

