"""Reduce the three pinned GCC solve bodies to labeled basic-block graphs."""
import re,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
PINS={64:'98ef8d42228c66aa94e4ec1d18b4ca8a515180870be27cc8ce565926fb9d31b8',
      128:'f6b5c656fff10aa8898da464fb6cfe89f8d3ec3979de7a5069bf8928ed557e1d',
      256:'adab75eb51c5a3eafa847dd61bd09b811ea92cf8eb00bd3fc24b90dad6c1d5ff'}
def need(t,m):
    if not t:raise ValueError(m)
def sha(x):return hashlib.sha256(x.encode()).hexdigest()
# For each monitored instruction in an already pinned dump, the ordered
# label pair names its true and false outgoing edges. The two unit tests
# with no event on one edge continue to the remaining tests for that row.
def tags(w):
    narrow={28:'Collect',146:'UnitZero _',155:'_ Multi',164:'Hit _',172:'Taken Assign',
            196:'_ ScanDone',210:'_ NoEq',222:'FailEq LiveEq',268:'Win _',
            382:'FailInit LiveInit',388:'Search'}
    wide={58:'Collect',183:'UnitZero _',192:'_ Multi',207:'Hit _',222:'Taken Assign',
          254:'_ ScanDone',267:'_ NoEq',289:'FailEq LiveEq',334:'Win _',
          452:'FailInit NativeInit',482:'Enter Skip',565:'FirstLost FirstOK',
          570:'ForceLost Forced',577:'Win _',628:'DoublyLost _',633:'ForceLost Forced',
          640:'Win _',662:'Learn',693:'_ Drop',773:'Leave',780:'Search'}
    return wide if w==256 else narrow
def graph(raw,w):
    rows={i:l.strip() for i,l in enumerate(raw.splitlines(),1)
          if l.strip() and not l.strip().startswith('//')}
    ret,={r.split()[1][:-1] for r in rows.values() if r.startswith('return ')}
    labels={r[1:-2]:i for i,r in rows.items() if re.fullmatch('<D[.][0-9]+>:',r)}
    marks=tags(w)
    arcs={};ends=set();start=min(rows)
    seq=list(rows)
    for i,nx in zip(seq,seq[1:]+[None]):
        r=rows[i]
        if r.startswith('if '):
            _,u,v=re.fullmatch(r'if \((.*)\) goto <(D\.\d+)>; else goto <(D\.\d+)>;',r).groups()
            nxt=[labels[u],labels[v]]
        elif r.startswith('goto '):
            nxt=[labels[re.fullmatch(r'goto <(D\.\d+)>;',r)[1]]]
        elif r=='return '+ret+';':
            ends.add(i); nxt=[]
        else:
            need(not re.search(r'\b(goto|throw|return|switch|asm|if)\b',r.replace('[return slot optimization]','')),r)
            nxt=[nx]
        if r==ret+' = 0;': marks[i]='Zero'
        elif r==ret+' = 1;': marks[i]='One'
        elif r.startswith(ret+' = '): need(marks.get(i)=='Search','return register')
        action=marks[i].split() if i in marks else ['_']*len(nxt)
        need(len(nxt)==len(action),'branch arity')
        arcs[i]=list(zip(action,nxt))
    need(len(ends)==(10 if w==256 else 6),'return count')
    # Keep jumps and returns, plus every labeled action. Compress only
    # straight-line silent nodes. Every target is renumbered from zero.
    seen=set();pending=[start]
    while pending:
        i=pending.pop()
        if i in seen: continue
        need(i in arcs,'fallthrough past body')
        seen.add(i);pending.extend(j for t,j in arcs[i])
    need((ends|set(marks))<=seen,'dead return or action')
    keep=sorted(i for i in seen if i==start or i in marks or len(arcs[i])!=1 or rows[i].startswith('goto '))
    ids={i:j for j,i in enumerate(keep)}
    def skip(i):
        while i not in ids:
            (t,j),=arcs[i]
            need(t=='_' and j>i,'silent contraction')
            i=j
        return ids[i]
    edges=[(ids[i],t if t!='_' else 'Silent',skip(k)) for i in keep for t,k in arcs[i]]
    transfer={'Collect':('Inlet','Units'),'UnitZero':('Units','Fail'),'Multi':('Units','Units'),
              'Hit':('Units','Units'),'Assign':('Units','Units'),'Taken':('Units','Fail'),
              'ScanDone':('Units','Algebra'),'LiveEq':('Algebra','Prepare'),
              'NoEq':('Algebra','Prepare'),'FailEq':('Algebra','Fail'),
              'FailInit':('Prepare','Fail'),'LiveInit':('Prepare','Tail'),
              'NativeInit':('Prepare','Gate'),'Enter':('Gate','Pairs'),'Skip':('Gate','Tail'),
              'Leave':('Pairs','Tail'),'ForceLost':('Pairs','Fail'),
              'Search':('Tail','Done'),'Zero':('Fail','Done'),'One':('Success','Done')}
    kinds={0:'Inlet'}
    for _ in keep:
        for a,op,b in edges:
            if a not in kinds:continue
            if op=='Silent':t=kinds[a]
            elif op=='Win':
                need(kinds[a] in ('Prepare','Pairs'),op)
                t='Success'
            else:
                k,t=transfer.get(op,('Pairs','Pairs'))
                need(k==kinds[a],(a,kinds[a],op))
            need(kinds.setdefault(b,t)==t,(b,op,t))
    need(len(kinds)==len(keep),'missing node')
    returns=sorted(ids[i] for i in ends)
    need(all(kinds[i]=='Done' for i in returns),'terminal')
    return dict(original_lines=len(rows),reachable_lines=len(seen),sites=keep,arcs=edges,
                returns=returns,stages=[kinds[i] for i in range(len(keep))],
                events={str(i):[rows[i],v] for i,v in sorted(marks.items())})
def emit(g,w):
    return ('Definition graph'+str(w)+' := CFG\n  ['+'; '.join(g['stages'])+']\n  ['+
        ';\n   '.join('Arc %d %s %d'%tuple(e) for e in g['arcs'])+']\n  ['+
        '; '.join(map(str,g['returns']))+'].')
def translate(raw,w):
    need(sha(raw)==PINS[w],'unexpected Engine::solve dump '+str(w))
    return graph(raw,w)
def run(root,out):
    records={};program=[]
    for w in PINS:
        src=(out.parent/'api'/('solve_'+str(w)+'.gimple')).read_text()
        g=translate(src,w)
        (out/('flow'+str(w)+'.json')).write_text(json.dumps(g,indent=1,sort_keys=True)+'\n')
        program.append(emit(g,w))
        records[w]=dict(dump_sha256=sha(src),nodes=len(g["sites"]),edges=len(g["arcs"]),
             back_edges=sum(a>=b for a,_,b in g['arcs']),returns=len(g['returns']))
    code=(HERE/'Solve.template').read_text().replace('@GRAPHS@','\n'.join(program))
    need(code==(HERE/'Solve.v').read_text(),'graph mismatch')
    return records
