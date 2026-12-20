"""Cross-check the early exits and regenerate their scalar formulas."""
from pathlib import Path
import hashlib, json, re, runpy

BASE=Path(__file__).resolve().parent

def need(p,why):
    if not p: raise ValueError(why)

def project(e):
    """Lower the previously decoded mask term to its bit at coordinate i."""
    names={x:f'({x} i)' for x in ('x','v','k','old','u')}
    names.update(m='(fst c i)',bad='(snd c i)')
    ops={'bvnot':('negb',1),'bvand':('andb',2),'bvor':('orb',2),'bvxor':('xorb',2)}
    tokens=iter(re.findall(r'[^()\s]+|[()]',e))
    def expr():
        t=next(tokens)
        if t!='(':return names[t]
        fn,n=ops[next(tokens)]
        args=[expr() for _ in range(n)]
        need(next(tokens)==')','malformed mask expression')
        return '('+fn+' '+' '.join(args)+')'
    term=expr()
    need(next(tokens,None) is None,'tail')
    return term[1:-1]

def generate(p):
    terms=[('pass (x:mask) (c:R.Clause)',p['valid']),
           ('hit (k v:mask) (c:R.Clause)',p['hit']),
           ('remain (k:mask) (c:R.Clause)',p['rest']),
           ('mark (old:mask) (c:R.Clause)','(bvor old '+p['used']+')'),
           ('add_bits (old u:mask)','(bvor old '+p['append']+')')]
    return ''.join('Definition '+name+' : mask :=\n  fun i => '+project(exp)+'.\n'
                   for name,exp in terms)

def decode(raw,native,helper):
    clean=helper['clean'](raw)
    accept=clean.split('boolaccept(Bx,boolfrom_probe=false){')[1].split('boolreduce(')[0]
    need(re.findall(r'return([^;]+);',accept)==['false','true'],'accept exits')
    need(accept.startswith('if(!valid(x))returnfalse;answer=x;found=true;'),'accept prefix')
    need(accept.endswith('returntrue;}'),'accept finish')
    p=helper['project'](raw,native)
    return generate(p)

def run(root,out):
    ref=runpy.run_path(str(BASE/'previous.py'))
    # The older checker audits the primitive methods and performs 12 SMT checks.
    results=ref['run'](root,out)
    unified,native,bits,variants,pairs=[(root/f).read_text() for f in ref['PINS']]
    matched=ref['project_native'](native,variants,pairs)
    proof=(BASE/'Rank.v').read_text()
    text=proof.split('(* BEGIN projected mask expressions *)\n')[1].split('(* END projected mask expressions *)')[0]
    mutants=[('s.v^c.bad','s.k^c.bad'),('B u=c.m&~s.k','B u=c.m&s.k'),
             ('used |= c.m','used |= c.bad'),('r.active|=u','r.active|=s.k'),
             ('x^c.bad','x&c.bad'),('if(s.k==used)','if(s.k!=used)'),
             ('if(found || accept(s.v))','if(found && accept(s.v))'),
             ('if(!valid(x)) return false','if(!valid(x)) return true'),
             ('r.order[r.count++]=low(a)','r.order[r.count]=low(a)')]
    controls={}
    for name,src,n in [('unified',unified,False),('matched',matched,True)]:
        need(decode(src,n,ref)==text,'projected formulas '+name)
        (out/(name+'.txt')).write_text(text)
        controls[name]=[]
        for field,repl in mutants:
            changed=src.replace(field,repl)
            need(changed!=src,field)
            try: projected=decode(changed,n,ref)
            except (ValueError,IndexError,KeyError): state='rejected'
            else:
                need(projected!=text,'unchanged projection '+field)
                state='changed'
            controls[name].append(dict(field=field,control=state))
    (out/'controls.json').write_text(json.dumps(controls,indent=2)+'\n')
    results['projected_definitions']=text.count('Definition ')
    results['mutations']=sum(map(len,controls.values()))
    results['expressions_sha256']=hashlib.sha256(text.encode()).hexdigest()
    return results
