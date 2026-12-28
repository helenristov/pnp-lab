"""Proof-logging test build of the Native engine (first version).

Builds a patched copy of solvers/engine/solver/locklab.cpp (the released
source is not changed) that writes a DPR proof of every UNSAT answer. Each
step of the engine becomes one proof line, as mapped in README.md:

  * failed probes, common units, extracted binary clauses and closed search
    nodes: RUP lines;
  * single repairs: PR lines with witness {l} (RAT);
  * block overwrites: PR lines with witness "l plus what dst newly forces";
  * guarded repairs: one PR line per guard case, then a RUP line.

This first version changes the engine in four ways so that every step is
RUP or PR:

  1. Gaussian elimination is off: extracted equations are dropped and no
     links are learned. Native's parity reasoning is not unit propagation,
     and logging it needs another proof format (see README.md).
  2. Group flips are off (they are SR steps, not PR).
  3. Depth-1 repair checks are off by default. ProofSolver(depth1=True)
     runs them and logs each one as two RUP lemmas (the two sides of the
     split) before the PR line.
  4. It is built from the plain engine source with IMPROVED=1, without the
     pair pass that Native-SCC's 'matched' build adds.

By default repairs run only at the root, as in the released engine;
ProofSolver(everywhere=True, deep=True, fuel=32768) logs the "everywhere +
deep" variant of solvers/frontier/pigeonhole_repairs.py, where a repair at
an internal node adds its clause under the current path's decisions and the
line is deleted when that node closes. Linux or WSL
with g++.

    from logging_build import ProofSolver
    s = ProofSolver(); a = s.solve(n, rows)   # a["proof"] is DPR text; a refutation when UNSAT
"""
import ctypes as ct
import importlib.util
import shutil
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "solvers" / "engine" / "solver"

GLOBALS = r"""
// ---- proof logging (test build) ----
std::string PROOF;
long DEEP_OK=0, DEEP_LEMMAS=0, FUEL_LEFT=0;           // FUEL_LEFT: repair budget left after solving                    // depth-1 checks that passed, and lemmas they wrote
std::vector<int> DEC;                                  // decision literals on the current path
std::vector<std::vector<std::vector<int>>> NODE;       // lemmas to delete when each node closes
std::vector<std::vector<int>> REP;                     // lines written by the current repair attempt
int plit(int i,bool v){return v? i+1 : -(i+1);}
void put(const std::vector<int>& c,const std::vector<int>* w=nullptr,bool del=false){
    if(del) PROOF+="d ";
    for(int x:c){PROOF+=std::to_string(x);PROOF+=' ';}
    if(w) for(int x:*w){PROOF+=std::to_string(x);PROOF+=' ';}
    PROOF+="0\n";
}
std::vector<int> prefix(){std::vector<int> c; for(int d:DEC) c.push_back(-d); return c;}
void lemma(const std::vector<int>& c){put(c); if(!NODE.empty()) NODE.back().push_back(c);}
void fact(int i,bool v){auto c=prefix(); c.push_back(plit(i,v)); lemma(c);}
// A repair at an internal node adds its clause under the current path:
// C = tl | -guards | -decisions. tl comes first, as the DPR witness format needs.
std::vector<int> rclause(int tl,const std::vector<int>& guards){
    std::vector<int> c{tl}; for(int g:guards) c.push_back(-g);
    for(int x:prefix()) c.push_back(x);
    return c;
}
void pr_line(int tl,const std::vector<int>& guards,const std::vector<int>& w){
    std::vector<int> c=rclause(tl,guards);
    std::vector<int> wit{tl}; wit.insert(wit.end(),w.begin(),w.end()); wit.insert(wit.end(),guards.begin(),guards.end());
    put(c,&wit); REP.push_back(c);
}
void rup_line(int tl,const std::vector<int>& guards){
    std::vector<int> c=rclause(tl,guards); put(c); REP.push_back(c);
}
"""

DEEP = r"""        if(fuel>2) {
            std::vector<int> C=rclause(tl,guards);
            std::vector<std::vector<int>> lem;
            if(safek_l(input,target,dest.v,C,lem,@DEPTH@)) { ++DEEP_OK; DEEP_LEMMAS+=lem.size();
                for(auto& c:lem) { put(c); REP.push_back(c); } pr_line(tl,guards,{}); return 1; }
        }
"""

SAFEK = r"""    // Logged copy of refute(): same tests, same fuel use. Every closed branch
    // below the top adds the lemma base | (negated branch path); children
    // come before their parent, so each lemma is RUP when it is written.
    bool refute_l(State s,B m,B bad,int depth,std::vector<int>& path,const std::vector<int>& base,
                  std::vector<std::vector<int>>& lem) {
        if(!fuel || found) return false;
        --fuel; ++stats[PROOFS];
        auto emit=[&]{ if(!path.empty()) { auto e=base; e.insert(e.end(),path.begin(),path.end()); lem.push_back(e); } };
        if(!extend(s,m,bad,true)) { emit(); return true; }
        if(found || !depth) return false;
        Ranking r=rank(s,false);
        if(!r.count) return false;
        B b=bit(r.order[0]); ++stats[PROOF_SPLITS];
        int v=low(b);
        path.push_back(plit(v,true));
        bool ok=refute_l(s,b,0,depth-1,path,base,lem);
        path.pop_back();
        if(!ok) return false;
        path.push_back(plit(v,false));
        ok=refute_l(s,b,b,depth-1,path,base,lem);
        path.pop_back();
        if(!ok) return false;
        emit();
        return true;
    }
    // Logged copy of safe(input,m,value,false,depth).
    bool safek_l(State input, B m, B value, const std::vector<int>& C, std::vector<std::vector<int>>& lem, int depth) {
        for(const auto& c:f) {
            if(!(c.m&m)) continue;
            if((value^c.bad)&m&c.m) continue;
            B test=c.m&~m, bad=c.bad;
            if((input.v^bad)&input.k&test) continue;
            std::vector<int> base=C;
            for(B a=test;a;a^=first(a)) { int i=low(a), x=plit(i,!bool(bad&bit(i)));
                if(std::find(base.begin(),base.end(),x)==base.end()) base.push_back(x); }
            std::vector<int> path;
            if(!refute_l(input,test,bad,depth,path,base,lem)) return false;
        }
        return true;
    }
"""

REPAIR = r"""    int repair(State input, State dest, B keep, B target, int readings) {
        std::vector<int> guards; return repair_l(input,dest,keep,target,readings,guards);
    }
    // Logged repair: depth-0 checks only, no group flip.
    int repair_l(State input, State dest, B keep, B target, int readings, std::vector<int>& guards) {
        if(!fuel || found) return 0;
        int t=low(target), tl=plit(t,bool(dest.v&target));
        if(safe(input,target,dest.v,false,0)) { pr_line(tl,guards,{}); return 1; }
        B block=dest.k&~keep;
        if(block!=target && safe(input,block,dest.v,false,0)) {
            std::vector<int> w;
            for(B a=block;a;a^=first(a)) { int i=low(a); if(i!=t) w.push_back(plit(i,bool(dest.v&bit(i)))); }
            pr_line(tl,guards,w); return 2;
        }
@DEPTH1@        if(!readings || !fuel || found) return 0;
        Ranking r=rank(input,false);
        for(int j=0;j<r.count;j++) {
            B g=bit(r.order[j]);
            if(g&(dest.k|input.k|keep)) continue;
            for(B value:{B(0),g}) {
                State a=input, b=dest;
                guards.push_back(plit(low(g),bool(value)));
                if(!extend(a,g,value,true)) { rup_line(tl,guards); guards.pop_back(); continue; }
                if(found || !extend(b,g,value,true) || found) { guards.pop_back(); return 0; }
                int ok=repair_l(a,b,keep|g,target,readings-1,guards);
                guards.pop_back();
                if(!ok) return 0;
            }
            rup_line(tl,guards);
            return 4;
        }
        return 0;
    }
"""

EXPORTS = r"""
extern "C" long locklab_proof_size(){return (long)PROOF.size();}
extern "C" long locklab_depth1_ok(){return DEEP_OK;}
extern "C" long locklab_fuel_left(){return FUEL_LEFT;}
extern "C" long locklab_depth1_lemmas(){return DEEP_LEMMAS;}
extern "C" void locklab_proof_copy(char* out){std::memcpy(out,PROOF.data(),PROOF.size());}
"""


def patched_source(depth1=False, everywhere=False, deep=False, fuel=32):
    """depth1: also run and log the engine's depth-1 repair checks (as released).
    everywhere: try repairs at every search node, not only the root.
    deep: guard readings 4 instead of 2, and the deeper check at depth 3
    instead of 1 (the "everywhere + deep" variant of solvers/frontier).
    fuel: the repair budget per attempt (released: 32)."""
    src = (ENGINE / "locklab.cpp").read_text()

    def sub(old, new, count=1):
        nonlocal src
        assert src.count(old) == count, (old, src.count(old))
        src = src.replace(old, new)

    sub("struct Engine {", GLOBALS + "struct Engine {")
    # 1. no Gaussian elimination: drop equations, learn no links; log extracted binaries.
    sub("    bool solve() {\n        extract();", "    bool solve() {\n        extract(); eq.clear();")
    sub("if(mode>=LINKS_ONLY && root && both && eq.size()<256) {", "if(false) {")
    sub("                    add({support^remove,bad});",
        "                    { Clause c{support^remove,bad}; add(c); std::vector<int> cl;\n"
        "                      for(B a=c.m;a;a^=first(a)) { int i=low(a); cl.push_back(plit(i,!bool(c.bad&bit(i)))); }\n"
        "                      put(cl); }")
    # root contradictions
    sub("            if(!c.m) return false;", "            if(!c.m) { put({}); return false; }")
    sub("                if(s.k&c.m) return false;", "                if(s.k&c.m) { put({}); return false; }")
    sub("        if(!extend(initial,s.k,s.v)) return false;", "        if(!extend(initial,s.k,s.v)) { put({}); return false; }")
    # 2, 3. replace repair() with the logged version
    a = src.index("    int repair(State input, State dest, B keep, B target, int readings) {")
    b = src.index("    // Check only a few inexpensive target proposals.")
    checks = depth1 or deep
    deep_code = DEEP.replace("@DEPTH@", "3" if deep else "1")
    src = src[:a] + REPAIR.replace("@DEPTH1@", deep_code if checks else "") + (SAFEK if checks else "") + src[b:]
    sub("int fuel=32;", f"int fuel={fuel};")
    if everywhere:
        sub("mode==COMBINED && root && fuel && try_repair(s,r)", "mode==COMBINED && fuel && try_repair(s,r)")
    sub("        int code=repair(src,dst,s.k,b,2);\n        if(!code || found) return false;",
        "        REP.clear();\n        int code=repair(src,dst,s.k,b," + ("4" if deep else "2") + ");\n"
        "        if(!code || found) { for(auto& c:REP) put(c,nullptr,true); REP.clear(); return false; }\n"
        "        for(size_t q=0;q+1<REP.size();++q) put(REP[q],nullptr,true);\n"
        "        if(!REP.empty() && !NODE.empty()) NODE.back().push_back(REP.back());\n        REP.clear();")
    # search: wrapper that logs the refutation clause of each closed node
    sub("    bool search(State s,int depth) {",
        "    bool search(State s,int depth) {\n"
        "        NODE.emplace_back(); bool r=search_body(s,depth);\n"
        "        auto mine=std::move(NODE.back()); NODE.pop_back();\n"
        "        if(!r && !found) { auto c=prefix(); put(c); if(!NODE.empty()) NODE.back().push_back(c); }\n"
        "        for(auto& c:mine) put(c,nullptr,true);\n"
        "        return r;\n"
        "    }\n"
        "    bool search_body(State s,int depth) {")
    sub("                if(!left && !right) {", "                if(!left && !right) { fact(low(t),true);")
    sub("++stats[FAILED]; s=left?a:b;", "++stats[FAILED]; fact(low(t),!left); s=left?a:b;")
    sub("                    stats[COMMON]+=pop(same);\n",
        "                    stats[COMMON]+=pop(same);\n"
        "                    for(B q=same;q;q^=first(q)) { int u=low(q), ul=plit(u,bool(a.v&bit(u)));\n"
        "                        auto c=prefix(); c.push_back(plit(low(t),true)); c.push_back(ul); put(c);\n"
        "                        auto f=prefix(); f.push_back(ul); lemma(f); put(c,nullptr,true); }\n")
    sub("            return search(yes?one:zero,depth+1) || search(yes?zero:one,depth+1);",
        "            { int lv=plit(v,yes); DEC.push_back(lv); bool r1=search(yes?one:zero,depth+1); DEC.pop_back();\n"
        "              if(r1) return true; DEC.push_back(-lv); bool r2=search(yes?zero:one,depth+1); DEC.pop_back(); return r2; }")
    sub("        bool sat=e.solve();", "        bool sat=e.solve(); FUEL_LEFT=e.fuel;")
    sub("        Engine e;", "        PROOF.clear(); DEC.clear(); NODE.clear(); REP.clear(); DEEP_OK=DEEP_LEMMAS=0;\n        Engine e;")
    return src + EXPORTS


class ProofSolver:
    def __init__(self, depth1=False, everywhere=False, deep=False, fuel=32):
        self.tmp = tempfile.mkdtemp()
        (Path(self.tmp) / "locklab.cpp").write_text(patched_source(depth1, everywhere, deep, fuel))
        shutil.copy(ENGINE / "bits.hpp", self.tmp)
        spec = importlib.util.spec_from_file_location("locklab_proof", ENGINE / "locklab.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        mod.HOME = Path(self.tmp)
        self.engine = mod.Solver("improved")
        for f in ("locklab_proof_size", "locklab_depth1_ok", "locklab_depth1_lemmas", "locklab_fuel_left"):
            getattr(self.engine.lib, f).restype = ct.c_long

    def solve(self, n, rows):
        a = self.engine.solve(n, rows)
        size = self.engine.lib.locklab_proof_size()
        buf = ct.create_string_buffer(size + 1)
        self.engine.lib.locklab_proof_copy(buf)
        a["depth1_ok"] = self.engine.lib.locklab_depth1_ok()
        a["fuel_left"] = self.engine.lib.locklab_fuel_left()
        a["depth1_lemmas"] = self.engine.lib.locklab_depth1_lemmas()
        a["proof"] = buf.raw[:size].decode()   # for SAT answers: the lines written before the key was found
        return a
