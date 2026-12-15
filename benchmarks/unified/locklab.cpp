// LockLab unified experiment. C++17. One search tree, no external SAT engine.
// A clause is false exactly on the pattern "bad" over mask m.
// x1 is bit zero. A partial assignment has known bits k and true bits v.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstring>
#include <sstream>
#include <string>
#include <vector>

namespace {
using Word = std::uint64_t;
#ifdef WIDE
using B = __uint128_t;
constexpr int WIDTH=128;
int pop(B m) {return __builtin_popcountll(Word(m))+__builtin_popcountll(Word(m>>64));}
int low(B m) {return Word(m)?__builtin_ctzll(Word(m)):64+__builtin_ctzll(Word(m>>64));}
int high(B m){return (m>>64)?127-__builtin_clzll(Word(m>>64)):63-__builtin_clzll(Word(m));}
bool parity(B m){return __builtin_parityll(Word(m)^Word(m>>64));}
#else
using B = Word;
constexpr int WIDTH=64;
int pop(B m){return __builtin_popcountll(m);}
int low(B m){return __builtin_ctzll(m);}
int high(B m){return 63-__builtin_clzll(m);}
bool parity(B m){return __builtin_parityll(m);}
#endif
B bit(int i) { return B(1) << i; }
B first(B m) { return m & -m; }

struct State { B k=0, v=0; };
struct Clause { B m, bad; };
struct Eq { B m; bool rhs; };
enum Stat { NODES, SPLITS, PROBES, FAILED, COMMON, PAIRS, LINKS, ROWS, INITIAL_RANK,
    ALGEBRA_CALLS, ALGEBRA_UNITS, ALGEBRA_DEAD, SINGLE, BLOCK, GUARDED, PROOFS,
    CAPTURES, SEPARATORS, MAXDEPTH, FIRST_ALGEBRA, PROOF_SPLITS, MASK_REPAIRS,
    PROBE_REPAIRS, STAT_COUNT };
enum Mode { RESTART, RETAIN, LOCAL, LINKS_ONLY, COMBINED };
struct Ranking {
    int vote[2][WIDTH]{};
    int order[WIDTH]{}, count=0;
    B active=0;
    long long score(int i) const { return (1LL+vote[0][i])*(1LL+vote[1][i]); }
    B preferred(int i) const { return vote[1][i]>=vote[0][i] ? bit(i) : 0; }
};
struct Engine {
    int mode;
    B used=0, answer=0;
    Word stats[STAT_COUNT]{};
    bool found=false, tracing=false;
    int fuel=32; // per problem, for speculative repair proofs only
    std::vector<Clause> f;
    std::array<std::vector<Clause>,2*WIDTH> watch;
    std::vector<Eq> eq;
    std::ostringstream out;

    void log(const std::string& text) {
        if(tracing && out.tellp()<30000) out<<text<<'\n';
    }
    void add(Clause c) {
        f.push_back(c);
        used |= c.m;
        for(B m=c.m;m;m&=m-1) {
            int i=low(m);
            watch[2*i+bool(c.bad&bit(i))].push_back(c);
        }
    }
    // Recover all complete four-word parity groups. Complementary pairs of
    // forbidden words one bit apart also certify a binary clause by resolution.
    void extract() {
        std::vector<Clause> triples;
        for(auto c:f) if(pop(c.m)==3) triples.push_back(c);
        std::sort(triples.begin(),triples.end(),[](Clause a,Clause b){return a.m<b.m;});
        for(std::size_t i=0;i<triples.size();) {
            B support=triples[i].m, a=first(support), b=first(support^a), d=support^a^b;
            unsigned pattern=0;
            while(i<triples.size() && triples[i].m==support) {
                B w=triples[i++].bad;
                unsigned idx=bool(w&a)+2*bool(w&b)+4*bool(w&d);
                pattern |= 1u<<idx;
            }
            if((pattern & 0x69)==0x69) eq.push_back({support,true}); // even words forbidden
            if((pattern & 0x96)==0x96) eq.push_back({support,false});
            if(mode<LOCAL || __builtin_popcount(pattern)<2) continue;
            for(unsigned w=0;w<8;w++) if(pattern&(1u<<w)) {
                for(unsigned j=1;j<=4;j*=2) if(!(w&j) && (pattern&(1u<<(w|j)))) {
                    B remove=j==1?a:j==2?b:d;
                    B bad=(w&1?a:0)|(w&2?b:0)|(w&4?d:0);
                    add({support^remove,bad});
                    ++stats[PAIRS];
                }
            }
        }
        stats[ROWS]=eq.size();
        if(mode<LINKS_ONLY) return;
        // Two forbidden opposite pairs on a support prove a signed link.
        // Feed it to the SAME algebraic system as the triple equations.
        std::vector<Clause> pairs;
        for(auto c:f) if(pop(c.m)==2) pairs.push_back(c);
        std::sort(pairs.begin(),pairs.end(),[](Clause a,Clause b){return a.m<b.m;});
        for(std::size_t i=0;i<pairs.size();) {
            B m=pairs[i].m,a=first(m),b=m^a;
            unsigned words=0;
            while(i<pairs.size() && pairs[i].m==m) {
                B w=pairs[i++].bad;
                words|=1u<<(bool(w&a)+2*bool(w&b));
            }
            for(unsigned pattern:{6u,9u}) if((words&pattern)==pattern) {
                eq.push_back({m,pattern==9u}); ++stats[LINKS];
                if(tracing) log("Joined x"+std::to_string(low(a)+1)+" XOR x"+
                      std::to_string(low(b)+1)+" = "+std::to_string(pattern==9u)+" from binary clauses.");
            }
        }
    }
    bool valid(B x) const {
        for(auto c:f) if(!((x^c.bad)&c.m)) return false;
        return true;
    }
    bool accept(B x,bool from_probe=false) {
        if(!valid(x)) return false;
        answer=x; found=true;
        if(from_probe) ++stats[CAPTURES];
        if(tracing && stats[NODES]) log(from_probe?"A trial produced a verified key.":"Verified a key in direct search.");
        return true;
    }
    // Gaussian reduction conditional on this assignment. Compute a particular
    // completion and every variable whose expression has no free coefficient.
    bool reduce(State s, State& units, B& candidate) {
        ++stats[ALGEBRA_CALLS];
        B rows[WIDTH]{}, rhs=0, pivots=0;
        for(auto e:eq) {
            B m=e.m & ~s.k;
            bool b=e.rhs ^ parity(e.m&s.v);
            while(m) {
                int i=high(m);
                if(!rows[i]) { rows[i]=m; pivots|=bit(i); if(b)rhs|=bit(i); break; }
                m^=rows[i]; b^=bool(rhs&bit(i));
            }
            if(!m && b) { ++stats[ALGEBRA_DEAD]; return false; }
        }
        if(stats[ALGEBRA_CALLS]==1) stats[INITIAL_RANK]=pop(pivots);
        candidate=s.v;
        B coeff[WIDTH]{};
        for(B left=pivots;left;left&=left-1) {
            int i=low(left);
            B rest=rows[i]^bit(i), dep=rest & ~pivots;
            for(B p=rest&pivots;p;p&=p-1) dep^=coeff[low(p)];
            coeff[i]=dep;
            if(bool(rhs&bit(i))^parity(rest&candidate)) candidate|=bit(i);
            if(!dep) units.k|=bit(i);
        }
        units.v=units.k&candidate;
        return true;
    }
    // Newly forced parity bits wake the very same clause queue as decisions.
    // Any clause forces its last literal if all other literals are false.
    bool extend(State& s,B assign,B values, bool capture=false) {
        while(true) {
            if((s.v^values)&assign&s.k) return false;
            B pending=assign & ~s.k;
            s.k|=assign; s.v|=values&assign;
            while(pending) {
                int i=low(pending); pending&=pending-1;
                for(auto c:watch[2*i+bool(s.v&bit(i))]) {
                    if((s.v^c.bad)&c.m&s.k) continue;
                    B rem=c.m&~s.k;
                    if(!rem) return false;
                    if(!(rem&(rem-1))) {
                        s.k|=rem; pending|=rem; s.v|=rem&~c.bad;
                    }
                }
            }
            if(eq.empty()) break;
            State fixed; B key;
            if(!reduce(s,fixed,key)) return false;
            if(!fixed.k) {
                if(capture) accept(key,true);
                break;
            }
            stats[ALGEBRA_UNITS]+=pop(fixed.k);
            assign=fixed.k; values=fixed.v;
        }
        if(capture && !found) accept(s.v,true);
        return true;
    }
    // Prefer balanced splits on sparse residual graphs (Note 12).
    static int largest_piece(B left,const B adj[]) {
        int biggest=0;
        while(left) {
            B todo=first(left); left^=todo;
            int size=0;
            while(todo) {
                int v=low(todo); todo&=todo-1;
                B extra=adj[v]&left; todo|=extra; left^=extra;
                ++size;
            }
            biggest=std::max(biggest,size);
        }
        return biggest;
    }
    Ranking rank(State s, bool try_separator) {
        Ranking r; int unresolved=0;
        for(auto c:f) {
            if((s.v^c.bad)&c.m&s.k) continue;
            B u=c.m&~s.k;
            if(!u) continue; // conflicts already rejected by extend
            r.active|=u; ++unresolved;
            int weight=pop(u)==2 ? 4 : 1;
            for(B a=u;a;a&=a-1) {
                int j=low(a);
                r.vote[(bit(j)&c.bad)?0:1][j]+=weight;
            }
        }
        for(B a=r.active;a;a&=a-1)r.order[r.count++]=low(a);
        std::sort(r.order,r.order+r.count,[&](int i,int j) {
            auto x=r.score(i),y=r.score(j);
            return x!=y ? x>y : i<j;
        });
        if(try_separator && r.count>=6 && unresolved<=2*r.count) {
            B adj[WIDTH]{};
            for(auto c:f) if(!((s.v^c.bad)&c.m&s.k)) {
                B m=c.m&~s.k;
                for(B a=m;a;a&=a-1)adj[low(a)]|=m;
            }
            int best=r.count-1, where=0;
            for(int j=0;j<r.count;j++) {
                int x=largest_piece(r.active^bit(r.order[j]),adj);
                if(x<best) { best=x;where=j; }
            }
            if(where) { std::swap(r.order[where],r.order[0]); ++stats[SEPARATORS]; }
        }
        return r;
    }
    // All speculative proofs are one-sided. Returning false gives no pruning.
    bool refute(State s,B m,B bad,int depth) {
        if(!fuel || found) return false;
        --fuel; ++stats[PROOFS];
        if(!extend(s,m,bad,true)) return true;
        if(found || !depth) return false;
        Ranking r=rank(s,false);
        if(!r.count) return false;
        B b=bit(r.order[0]); ++stats[PROOF_SPLITS];
        return refute(s,b,0,depth-1) && refute(s,b,b,depth-1);
    }
    // Test the preimage of each possible output clause failure. The input is
    // on the opposite side of the target. A model found here is a real key.
    bool safe(State input, B m, B value, bool flip, int depth) {
        for(auto c:f) {
            if(!(c.m&m)) continue;
            if(!flip && ((value^c.bad)&m&c.m)) continue;
            B test=flip ? c.m : c.m&~m;
            B bad=flip ? c.bad^m : c.bad;
            if((input.v^bad)&input.k&test) continue;
            if(!refute(input,test,bad,depth)) return false;
        }
        return true;
    }
    // Both input and destination are closed under propagation and have
    // opposite target settings. Keep every previous commitment and guard.
    int repair(State input, State dest, B keep, B target, int readings) {
        if(!fuel || found) return 0;
        if(safe(input,target,dest.v,false,0)) return 1;
        B block=dest.k&~keep;
        if(block!=target && safe(input,block,dest.v,false,0)) return 2;
        B toggle=(input.v^dest.v)&~keep;
        if(toggle!=target && safe(input,toggle,0,true,0)) return 3;
        if(fuel>2 && safe(input,target,dest.v,false,1)) return 1;
        if(!readings || !fuel || found) return 0;
        Ranking r=rank(input,false);
        for(int j=0;j<r.count;j++) {
            B g=bit(r.order[j]);
            if(g&(dest.k|input.k|keep)) continue;
            // An adaptive guard may differ on the two subtrees.
            for(B value:{B(0),g}) {
                State a=input, b=dest;
                if(!extend(a,g,value,true)) continue; // no source key here
                if(found || !extend(b,g,value,true) || found) return 0;
                if(!repair(a,b,keep|g,target,readings-1)) return 0;
            }
            return 4;
        }
        return 0;
    }
    // Check only a few inexpensive target proposals. On success commit just
    // the target. Inconclusive certificates never rule out either branch.
    bool try_repair(State& s, const Ranking& r) {
        int best=100000000, i=-1;
        for(int j=0;j<r.count;j++) {
            int v=r.order[j];
            int cost=std::min(r.vote[0][v],r.vote[1][v]);
            if(i<0 || cost<best || (cost==best && r.score(v)>r.score(i))) {best=cost;i=v;}
        }
        if(i<0) return false;
        B b=bit(i), val=r.preferred(i);
        State src=s,dst=s;
        if(!extend(src,b,b^val,true)) return false; // handled by regular search
        if(found || !extend(dst,b,val,true) || found) return false;
        int code=repair(src,dst,s.k,b,2);
        if(!code || found) return false;
        ++stats[code==1?SINGLE:code==4?GUARDED:BLOCK];
        if(code==3) ++stats[MASK_REPAIRS];
        if(code==2) ++stats[PROBE_REPAIRS];
        if(tracing) log(std::string(code==1?"Single repair":code==4?"Guarded repair":code==3?"Group flip":"Block overwrite")+
                        " permits dial "+std::to_string(i+1)+" = "+std::to_string(bool(val)));
        s=dst;
        return true;
    }
    bool search(State s,int depth) {
        ++stats[NODES]; stats[MAXDEPTH]=std::max(stats[MAXDEPTH],Word(depth));
        bool root=depth==0;
        for(;;) {
            if(found || accept(s.v)) return true;
            if(s.k==used) return false;
            Ranking r=rank(s,mode>=LOCAL);
            if(!r.count) return false;
            bool again=false;
            State zero,one;
            // Probe two values on each of the best few dials. A conflict
            // on both sides proves impossibility. Keep useful probe keys.
            for(int j=0;j<std::min(r.count,root?10:4);j++) {
                B t=bit(r.order[j]);
                State a=s,b=s;
                ++stats[PROBES];
                bool left=extend(a,t,0,true);
                if(found) return true;
                ++stats[PROBES]; bool right=extend(b,t,t,true);
                if(found) return true;
                if(!left && !right) {
                    if(tracing && depth<3) log("Both settings of dial "+std::to_string(low(t)+1)+" contradict the rules.");
                    return false;
                }
                if(!left || !right) {
                    ++stats[FAILED]; s=left?a:b;
                    if(tracing && depth<3) log("Only dial "+std::to_string(low(t)+1)+" = "+std::to_string(right)+" survives this trial.");
                    again=true; break;
                }
                if(!j) {zero=a;one=b;}
                if(mode<LOCAL) continue;
                B both=a.k&b.k&~(s.k|t);
                B same=both&~(a.v^b.v);
                if(same) {
                    stats[COMMON]+=pop(same);
                    if(!extend(s,same,a.v,true)) return false;
                    again=true; break;
                }
                // Conditional facts at internal nodes must not reach siblings.
                // Root facts remain valid after any later root commitments.
                if(mode>=LINKS_ONLY && root && both && eq.size()<256) {
                    bool changed=false;
                    for(B todo=both;todo;todo&=todo-1) {
                        B x=first(todo);
                        Eq row{t|x,bool(a.v&x)};
                        if(std::none_of(eq.begin(),eq.end(),[&](Eq e){return e.m==row.m;})) {
                            eq.push_back(row); changed=true; ++stats[LINKS];
                            if(tracing) log("Learned x"+std::to_string(low(t)+1)+" XOR x"+
                                 std::to_string(low(x)+1)+" = "+std::to_string(row.rhs));
                        }
                    }
                    if(changed) {
                        if(!extend(s,0,0,true)) return false;
                        again=true;break;
                    }
                }
            }
            if(again) continue;
            if(mode==COMBINED && root && fuel && try_repair(s,r)) continue;
            if(found) return true;
            ++stats[SPLITS];
            int v=r.order[0];
            if(tracing && depth<5) log("Split on dial "+std::to_string(v+1)+" at depth "+std::to_string(depth));
            bool yes=bool(r.preferred(v));
            return search(yes?one:zero,depth+1) || search(yes?zero:one,depth+1);
        }
    }
    bool solve() {
        extract();
        if(tracing) log("Extracted "+std::to_string(stats[ROWS])+" triple parity equations and "+
                        std::to_string(stats[PAIRS])+" binary consequences.");
        State s;
        for(auto c:f) {
            if(!c.m) return false;
            if(pop(c.m)==1) {
                if(((s.v^c.bad)&s.k&c.m)) continue;
                if(s.k&c.m) return false;
                s.k|=c.m; s.v|=c.m&~c.bad;
            }
        }
        if(!eq.empty()) {
            State forced; B key;
            if(!reduce(s,forced,key)) {
                if(tracing) log("Elimination derived 0 = 1. No key exists.");
                stats[FIRST_ALGEBRA]=1;return false;
            }
            if(accept(key)) {
                if(tracing) log("Algebra produced a complete key. All original clauses passed.");
                stats[FIRST_ALGEBRA]=1;return true;
            }
            if(mode==RESTART) eq.clear();
            if(tracing) log(mode==RESTART?"Parity candidate failed. Discard equations.":
                           "Parity candidate failed. Keep equations active through search.");
        }
        State initial;
        if(!extend(initial,s.k,s.v)) return false;
        return search(initial,0);
    }
};
} // namespace

// Packed clauses (support, falsifying pattern). -1 indicates invalid input
// or an internal error. The caller must not treat errors as UNSAT.
extern "C" int locklab(int n,int mode,int size,const std::uint64_t *packed,
                       std::uint64_t *result, char* trace, int capacity) {
    if(n<1 || n>WIDTH || size<0 || size>100000 || mode<0 || mode>COMBINED) return -1;
    try {
        Engine e;
        e.mode=mode; e.tracing=trace && capacity>0;
        for(int i=0;i<size;i++) {
#ifdef WIDE
            B m=packed[4*i]|(B(packed[4*i+1])<<64);
            B bad=packed[4*i+2]|(B(packed[4*i+3])<<64);
#else
            B m=packed[2*i], bad=packed[2*i+1];
#endif
            if(pop(m)>3 || (bad&~m) || (n<WIDTH && (m>>n)))return -1;
            e.add({m,bad});
        }
        bool sat=e.solve();
        if(sat && (!e.found || !e.valid(e.answer))) return -1;
        result[0]=Word(e.answer);
#ifdef WIDE
        result[1]=Word(e.answer>>64);
#else
        result[1]=0;
#endif
        std::copy_n(e.stats,STAT_COUNT,result+2);
        if(e.tracing) {
            std::string text=e.out.str();
            size_t len=std::min(text.size(),size_t(capacity-1));
            std::memcpy(trace,text.data(),len);
            trace[len]=0;
        }
        return sat ? 1 : 0;
    } catch(...) {return -1;}
}
