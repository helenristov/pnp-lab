from inputs import *
import ast,tempfile,shutil
def snippet(file,key):
    mod=ast.parse((ROOT/'legacy'/file).read_text())
    return next(ast.literal_eval(x.value) for x in mod.body if isinstance(x,ast.Assign) and x.targets[0].id==key)
def build(m):
    base=ROOT/'solver'
    src=(base/'locklab.cpp').read_text()
    if m in ('bridge_single','pairs'):
        marker='// Two forbidden opposite pairs'
        src=src.replace(marker,snippet('bridge.py','RULE').replace('m&=m-1','clear_first(m)')+marker)
    if m in ('pairs','matched'):
        code=snippet('pairpass.py','PASS').replace('p&=p-1','clear_first(p)').replace('h&=h-1','clear_first(h)').replace('(p&(p-1))','(p^x)')
        marker='return search(initial,0);'
        src=src.replace(marker,code+marker)
    src=src.replace('weighted=IMPROVED','weighted='+str(int(m in ('signed','improved','matched'))))
    src=src.replace('#include <algorithm>','#include <algorithm>\n#include <ctime>').replace('PROBE_REPAIRS, STAT_COUNT','PROBE_REPAIRS, PRE, SEARCH, DEAD, STAT_COUNT')
    src=src.replace('bool sat=e.solve();','auto start=std::clock(); bool sat=e.solve(); auto end=std::clock(); auto mid=e.stats[PRE]?e.stats[PRE]:end; e.stats[PRE]=(mid-start)*1000000/CLOCKS_PER_SEC; e.stats[SEARCH]=(end-mid)*1000000/CLOCKS_PER_SEC;')
    src=src.replace('return search(initial,0);','stats[PRE]=std::clock(); return search(initial,0);')
    src=src.replace('bool search(State s,int depth) {','bool search(State s,int depth) { bool result=body(s,depth); if(!result)++stats[DEAD]; return result; } bool body(State s,int depth) {')
    with tempfile.TemporaryDirectory() as d:
        locklab.HOME=Path(d)
        shutil.copy(base/'bits.hpp',d)
        (Path(d)/'locklab.cpp').write_text(src)
        return locklab.Solver('improved' if m in ('improved','matched','single','bridge_single','pairs') else 'baseline')
