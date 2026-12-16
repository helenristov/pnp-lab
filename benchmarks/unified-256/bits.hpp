// Four little-endian limbs. Word shifts below always lie in [0,63].
// low, high, first and clear_first require a nonempty set.
constexpr int WIDTH = 256;
struct B {
    Word d[4];
    constexpr B(Word a=0, Word b=0, Word c=0, Word e=0):d{a,b,c,e}{}
    explicit operator bool() const {return (d[0]|d[1]|d[2]|d[3])!=0;}
    B& operator&=(const B& b){for(int i=0;i<4;++i)d[i]&=b.d[i]; return *this;}
    B& operator|=(const B& b){for(int i=0;i<4;++i)d[i]|=b.d[i]; return *this;}
    B& operator^=(const B& b){for(int i=0;i<4;++i)d[i]^=b.d[i]; return *this;}
};
inline B operator&(B a,const B& b){return a&=b;}
inline B operator|(B a,const B& b){return a|=b;}
inline B operator^(B a,const B& b){return a^=b;}
inline B operator~(B a){for(auto& v:a.d)v=~v; return a;}
inline bool operator==(const B& a,const B& b){return !(a^b);}
inline bool operator<(const B& a,const B& b) {
    for(int i=3;i>=0;--i) if(a.d[i]!=b.d[i]) return a.d[i]<b.d[i];
    return false;
}
inline int pop(const B& m) {
    int count=0; for(Word a:m.d) count+=__builtin_popcountll(a); return count;
}
inline int limb(const B& m) { return m.d[0]?0:m.d[1]?1:m.d[2]?2:3; }
inline int low(const B& m) {int i=limb(m); return 64*i+__builtin_ctzll(m.d[i]);}
inline int high(const B& m) {
    int i=m.d[3]?3:m.d[2]?2:m.d[1]?1:0; return 64*i+63-__builtin_clzll(m.d[i]);
}
inline bool parity(const B& m) {return __builtin_parityll(m.d[0]^m.d[1]^m.d[2]^m.d[3]);}
inline B bit(int i){B v; v.d[i>>6]=Word(1)<<(i&63); return v;}
inline bool test(const B& v,int i){return (v.d[i>>6]>>(i&63))&1;}
inline void clear_first(B& m){Word& x=m.d[limb(m)]; x&=x-1;}
inline B first(const B& m){int i=limb(m); B v; v.d[i]=m.d[i]&-m.d[i]; return v;}
inline B load(const Word *p){return {p[0],p[1],p[2],p[3]};}
inline bool operator!=(const B& a,const B& b){return !(a==b);}
