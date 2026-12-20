"""Rebuild the three watch-loop word obligations using the Paper 06 snapshot."""
from pathlib import Path
from zipfile import ZipFile
import argparse, ast, ctypes as c, hashlib, json, re

SHA = 'd3c34562b0e00f7309e036b250a384f2bc5bbdc177446845a2276565016e25b0'
MATCHED = 'b7fae9d7d189f62185d297da02c849f9f06a7886d0fc80ad8d9c1428af828bce'
U = 'benchmarks/unified/locklab.cpp'
N = 'solvers/engine/solver/locklab.cpp'
H = 'solvers/engine/solver/bits.hpp'
V = 'solvers/engine/variants.py'
P = 'solvers/engine/legacy/pairpass.py'

def sha(data):
    return hashlib.sha256(data).hexdigest()

def need(ok, msg):
    if not ok:
        raise ValueError(msg)

def sources(archive):
    need(sha(archive.read_bytes()) == SHA, 'Expected the unmodified Paper 06 solver ZIP')
    with ZipFile(archive) as z:
        data = {name: z.read(name) for name in (U, N, H, V, P)}
    # Reproduce the matched source without importing or executing any archive code.
    pairpass = next(ast.literal_eval(x.value) for x in ast.parse(data[P]).body
                    if isinstance(x, ast.Assign) and x.targets[0].id == 'PASS')
    pairpass = pairpass.replace('p&=p-1','clear_first(p)').replace(
        'h&=h-1','clear_first(h)').replace('(p&(p-1))','(p^x)')
    marker = 'return search(initial,0);'
    src = data[N].decode().replace(marker, pairpass + marker)
    src = src.replace('weighted=IMPROVED','weighted=1')
    build = next(x for x in ast.parse(data[V]).body if isinstance(x, ast.FunctionDef)
                 and x.name == 'build')
    def substitute(call):
        if isinstance(call, ast.Name) and call.id == 'src':
            return src
        need(call.func.attr == 'replace', 'matched substitutions')
        return substitute(call.func.value).replace(*(ast.literal_eval(a) for a in call.args))
    for stmt in build.body[-5:-1]:
        src = substitute(stmt.value)
    need(sha(src.encode()) == MATCHED, 'matched source differs from Paper 07')
    u, bits = data[U].decode(), data[H].decode()
    for code, expected in (
        (u, ['using B = __uint128_t;', 'using B = Word;',
             'int low(B m){return __builtin_ctzll(m);}',
             'int low(B m) {return Word(m)?__builtin_ctzll(Word(m)):64+__builtin_ctzll(Word(m>>64));}',
             'B bit(int i) { return B(1) << i; }']),
        (bits, ['Word d[4];', 'return m.d[0]?0:m.d[1]?1:m.d[2]?2:3;',
                'return 64*i+__builtin_ctzll(m.d[i]);', 'return (v.d[i>>6]>>(i&63))&1;',
                'Word& x=m.d[limb(m)]; x&=x-1;'])):
        for text in expected:
            need(code.count(text) == 1, text)
    loops = {}
    for name, code, step, tag in (
        ('unified',u,'m&=m-1','bool(c.bad&bit(i))'),
        ('native',src,'clear_first(m)','test(c.bad,i)')):
        method, = re.findall(r'void add\(Clause c\) \{.*?\n    \}', code, re.S)
        compact = ''.join(method.split())
        need('for(Bm=c.m;m;'+step+'){inti=low(m);watch[2*i+'+tag+'].push_back(c);' in compact, name)
        need(code.count('std::array<std::vector<Clause>,2*WIDTH> watch;') == 1, name)
        loops[name] = method
    return {'files': {k: sha(v) for k,v in data.items()}, 'matched': MATCHED, 'methods': loops}

def solve(text):
    z = c.CDLL('libz3.so.4')
    ptr, string = c.c_void_p, c.c_char_p
    for name, result, args in [('mk_config',ptr,[]), ('del_config',None,[ptr]),
                               ('mk_context',ptr,[ptr]), ('del_context',None,[ptr]),
                               ('get_full_version',string,[]),
                               ('eval_smtlib2_string',string,[ptr,string])]:
        f = getattr(z, 'Z3_'+name)
        f.restype, f.argtypes = result, args
    config = z.Z3_mk_config()
    ctx = z.Z3_mk_context(config)
    try:
        return z.Z3_get_full_version().decode(), z.Z3_eval_smtlib2_string(ctx, text.encode()).decode().split()
    finally:
        z.Z3_del_context(ctx)
        z.Z3_del_config(config)

def script(w):
    def bv(x,n=32): return f'(_ bv{x} {n})'
    def ext(a,n): return f'((_ zero_extend {n-32}) {a})'
    def ite(c,a,b): return f'(ite {c} {a} {b})'
    def cat(xs):
        return xs[0] if len(xs)==1 else f'(concat {xs[0]} {cat(xs[1:])})'
    def dec(x,n): return f'(bvand {x} (bvsub {x} {bv(1,n)}))'
    I, L, B = '(_ BitVec 32)', '(_ BitVec 64)', f'(_ BitVec {w})'
    lines = ['; Engine::add, one watch registration. Arbitrary support and sign words.',
             '(set-logic QF_BV)', f'(declare-const m {B})', f'(declare-const bad {B})']
    def define(name,sort,expr):
        lines.append(f'(define-fun {name} () {sort} {expr})')
    limbs = list(range(w//64))
    for j in limbs:
        for a in ['m','bad']:
            define(a+str(j),L,f'((_ extract {64*j+63} {64*j}) {a})')
    def select(choices,cond):
        x = choices[-1]
        for j in reversed(limbs[:-1]):
            x = ite(cond(j),choices[j],x)
        return x
    nonzero = lambda j:f'(distinct m{j} {bv(0,64)})'
    define('lane',I,select([bv(j) for j in limbs],nonzero))
    define('part',L,select([f'm{j}' for j in limbs],lambda j:f'(= lane {bv(j)})'))
    # Trailing zeros means the first 1 when read from bit 0. The fallback
    # value is a sentinel. The proof explicitly excludes part == 0.
    lines.append('; Semantics of __builtin_ctzll on its selected operand.')
    offset = bv(64)
    for k in reversed(range(64)):
        offset = ite(f'(= ((_ extract {k} {k}) part) #b1)',bv(k),offset)
    define('ctz',I,offset.replace(' (ite ','\n    (ite '))
    define('i',I,f'(bvadd (bvmul {bv(64)} lane) ctz)')
    define('pick',B,f'(bvshl {bv(1,w)} {ext("i",w)})')
    if w != 256:
        define('tag',I,ite(f'(distinct (bvand bad pick) {bv(0,w)})',bv(1),bv(0)))
        define('after',B,dec('m',w))
    else:
        define('readLane',I,f'(bvlshr i {bv(6)})')
        define('readBit',I,f'(bvand i {bv(63)})')
        define('badPart',L,select([f'bad{j}' for j in limbs],lambda j:f'(= readLane {bv(j)})'))
        define('tag',I,f'((_ zero_extend 31) ((_ extract 0 0) (bvlshr badPart {ext("readBit",64)})))')
        chunks = [ite(f'(= lane {bv(j)})',dec('m'+str(j),64),'m'+str(j)) for j in reversed(limbs)]
        define('after',B,cat(chunks))
    define('addr',I,f'(bvadd (bvmul {bv(2)} i) tag)')
    define('signSpec',I,f'((_ zero_extend 31) ((_ extract 0 0) (bvlshr bad {ext("i",w)})))')
    lines += ['; Independent characterization via one-hot bit, lower prefix, XOR and address decoding.',
              '(define-fun correct () Bool (and',
              f'  (bvult lane {bv(len(limbs))}) (distinct part {bv(0,64)})',
              f'  (bvult ctz {bv(64)}) (bvult i {bv(w)})']
    if w == 256:
        lines += [f'  (= lane readLane) (bvult readBit {bv(64)})']
    lines += [f'  (distinct pick {bv(0,w)}) (= (bvand m pick) pick)',
              f'  (= (bvand m (bvsub pick {bv(1,w)})) {bv(0,w)})',
              '  (= after (bvxor m pick)) (bvult after m)',
              f'  (= tag signSpec) (bvult addr {bv(2*w)})',
              f'  (= (bvlshr addr {bv(1)}) i) (= (bvand addr {bv(1)}) signSpec)))',
              f'(assert (distinct m {bv(0,w)}))',
              '; 1. Domain is inhabited. 2. No violation. 3. Reversing the sign fails at the high bit.',
              '(check-sat)', '(push 1)', '(assert (not correct))', '(check-sat)', '(pop 1)',
              f'(assert (= m {bv(1 << (w-1),w)}))',
              f'(assert (distinct (bvand (bvxor addr {bv(1)}) {bv(1)}) signSpec))',
              '(check-sat)']
    return '\n'.join(lines)+'\n'

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('archive',type=Path)
    p.add_argument('out',type=Path)
    arg = p.parse_args()
    meta = {'input_sha256':SHA, 'source':sources(arg.archive), 'widths':{}}
    arg.out.mkdir(parents=True,exist_ok=False)
    for w in (64,128,256):
        text=script(w)
        (arg.out/f'watch-{w}.smt2').write_bytes(text.encode())
        version, answers = solve(text)
        need(answers == ['sat','unsat','sat'], (w,answers))
        meta['z3'] = version
        meta['widths'][w] = dict(sha256=sha(text.encode()), domain=answers[0],
                                 violation=answers[1], reversed_sign_violation=answers[2])
        print(w, answers, flush=True)
    (arg.out/'word.json').write_bytes((json.dumps(meta,indent=2,sort_keys=True)+'\n').encode())

if __name__=='__main__':
    main()
